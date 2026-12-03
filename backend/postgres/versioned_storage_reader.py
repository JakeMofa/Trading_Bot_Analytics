"""OFF/default candidate: authenticated version-pinned reads, never retention authority.

The caller's private-bucket/policy receipt is an external, unqualified input.
This module does not establish policy immutability or enable any live profile.
"""
import asyncio
import base64
import binascii
from dataclasses import dataclass
import hashlib
import json
import re
import time
from uuid import UUID
from urllib.parse import quote

import httpx

PROJECT = 'xttdqeimdujweijxcuro'
BUCKET = 'market-raw-benchmark-cycle-01'
ORIGIN = 'pp-live-pp-benchmark-cycle-01'
BASE = f'https://{PROJECT}.supabase.co/storage/v1'
MAX_OBJECT_BYTES = 2 * 1024 * 1024
MAX_INFO_BYTES = 8192
REQUEST_SECONDS = 4.0
CYCLE_SECONDS = 20.0
HEX = re.compile('[0-9a-f]{64}')


class VersionedReadError(RuntimeError):
    """Fixed codes only; never retain HTTP exceptions, credentials or bodies."""


def require(condition, code):
    if not condition:
        raise VersionedReadError(code)


def uuid(value):
    try:
        require(isinstance(value, str) and str(UUID(value)) == value, 'invalid_identity')
    except (ValueError, AttributeError):
        raise VersionedReadError('invalid_identity') from None
    return value


@dataclass(frozen=True)
class PolicyReceipt:
    project: str
    bucket: str
    origin: str
    generation: str
    policy_sha256: str
    private: bool
    reader_uid: str

    def validate(self):
        require((self.project, self.bucket, self.origin) == (PROJECT, BUCKET, ORIGIN), 'scope_mismatch')
        uuid(self.generation)
        uuid(self.reader_uid)
        require(self.private is True and isinstance(self.policy_sha256, str)
                and HEX.fullmatch(self.policy_sha256), 'unqualified_policy_input_invalid')


@dataclass(frozen=True)
class ObjectPin:
    key: str
    version: str
    sha256: str
    bytes: int

    def validate(self, receipt):
        uuid(self.version)
        require(isinstance(self.sha256, str) and HEX.fullmatch(self.sha256), 'invalid_digest')
        prefix = f'raw-v1/{hashlib.sha256(ORIGIN.encode()).hexdigest()}/{receipt.generation}/'
        require(self.key == prefix + self.sha256 + '.jsonl.gz', 'object_scope_mismatch')
        require(type(self.bytes) is int and 0 < self.bytes <= MAX_OBJECT_BYTES, 'object_size_limit')


def _json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'metadata_duplicate_field')
            result[key] = value
        return result
    try:
        value = json.loads(data, object_pairs_hook=pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, UnicodeError, RecursionError):
        value = None
    if value is None:
        raise VersionedReadError('metadata_invalid_json')
    require(isinstance(value, dict), 'metadata_invalid_shape')
    for raw, camel in (('bucket_id','bucketId'), ('is_versioned','isVersioned'),
                       ('is_delete_marker','isDeleteMarker'), ('archived_at','archivedAt')):
        require(camel not in value or (raw in value and type(value[camel]) is type(value[raw])
                and value[camel] == value[raw]), 'metadata_conflicting_field')
    return value


class VersionedStorageReader:
    """Internal fixed-host client; no user-supplied URL/client or network discovery.

    Credentials must be already resolved strings; no callbacks/refresh work run
    under the I/O timer. Unsigned JWT parsing is only a scope sanity check.
    MockTransport is allowed only for offline qualification. No writes, redirects,
    retries, transformations, decompression, S3 or current-version fallback.
    """
    def __init__(self, receipt, access_token, publishable_key, *, enabled=False, mock_transport=None, clock=time.monotonic):
        receipt.validate()
        require(type(enabled) is bool, 'invalid_enabled_flag')
        require(isinstance(access_token, str) and isinstance(publishable_key, str), 'resolved_credentials_required')
        require(mock_transport is None or isinstance(mock_transport, httpx.MockTransport), 'invalid_test_transport')
        self.receipt, self.access_token, self.enabled = receipt, access_token, enabled
        self.publishable_key = publishable_key
        self.clock = clock
        self.client = httpx.AsyncClient(transport=mock_transport, trust_env=False, follow_redirects=False,
                                   timeout=REQUEST_SECONDS)

    async def close(self):
        await self.client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self.close()

    def _validate_claims(self, token):
        # Sanity only: the provider, not this unsigned parse, authenticates JWT.
        try:
            parts = token.split('.')
            require(len(parts) == 3 and len(parts[1]) <= 4096, 'reader_claims_invalid')
            claims = _json(base64.urlsafe_b64decode(parts[1] + '=' * (-len(parts[1]) % 4)))
            metadata = claims.get('app_metadata')
            require(claims.get('iss') == f'https://{PROJECT}.supabase.co/auth/v1'
                    and claims.get('sub') == self.receipt.reader_uid
                    and claims.get('role') == 'authenticated'
                    and type(claims.get('exp')) is int and claims['exp'] > time.time() + CYCLE_SECONDS
                    and isinstance(metadata, dict) and metadata.get('tradebot_origin') == ORIGIN
                    and metadata.get('tradebot_role') == 'pp_storage_history_reader', 'reader_claims_invalid')
        except (ValueError, TypeError, UnicodeError, binascii.Error):
            invalid = True
        else:
            invalid = False
        if invalid:
            raise VersionedReadError('reader_claims_invalid')

    async def read(self, pin):
        try:
            async with asyncio.timeout(CYCLE_SECONDS):
                return await self._read(pin)
        except TimeoutError:
            pass
        raise VersionedReadError('cycle_deadline')

    async def _read(self, pin):
        require(self.enabled, 'candidate_disabled')
        self.receipt.validate()
        pin.validate(self.receipt)
        deadline = self.clock() + CYCLE_SECONDS
        token, api_key = self.access_token, self.publishable_key
        require(isinstance(token, str) and 0 < len(token) <= 8192
                and token.isascii() and not any(c.isspace() or ord(c) < 33 for c in token), 'invalid_authorization')
        self._validate_claims(token)
        require(isinstance(api_key, str) and re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]{1,512}', api_key),
                'publishable_key_required')
        headers = {'Authorization': 'Bearer ' + token, 'apikey': api_key, 'Accept-Encoding': 'identity',
                   'Cache-Control': 'no-store, no-cache', 'Pragma': 'no-cache'}

        async def fetch(route, limit):
            left = deadline - self.clock()
            require(left > 0, 'cycle_deadline')
            request_deadline = min(deadline, self.clock() + REQUEST_SECONDS)
            try:
                async with asyncio.timeout(min(REQUEST_SECONDS, left)), self.client.stream('GET', BASE + '/' + route + '/' + BUCKET + '/' + quote(pin.key, safe='/'),
                        params={'versionId': pin.version}, headers=headers,
                        timeout=min(REQUEST_SECONDS, left)) as response:
                    require(response.status_code == 200, 'version_read_unavailable')
                    require(response.headers.get('content-encoding', 'identity').lower() in ('identity', ''),
                            'unexpected_content_encoding')
                    chunks, size = bytearray(), 0
                    async for chunk in response.aiter_raw():
                        require(self.clock() < request_deadline, 'request_deadline')
                        size += len(chunk)
                        require(size <= limit, 'response_size_limit')
                        chunks.extend(chunk)
                    require(self.clock() < request_deadline, 'request_deadline')
                    return bytes(chunks)
            except TimeoutError:
                failure = 'request_deadline'
            except VersionedReadError:
                raise
            except Exception:
                failure = 'version_transport_unavailable'
            raise VersionedReadError(failure)

        info = _json(await fetch('object/info', MAX_INFO_BYTES))
        require(info.get('bucket_id') == BUCKET and info.get('name') == pin.key
                and info.get('version') == pin.version, 'metadata_identity_mismatch')
        require(info.get('is_versioned') is True and info.get('is_delete_marker') is False,
                'metadata_version_not_protected')
        require(type(info.get('size')) is int and info['size'] == pin.bytes, 'metadata_size_mismatch')
        body = await fetch('object', pin.bytes)
        require(len(body) == pin.bytes and hashlib.sha256(body).hexdigest() == pin.sha256,
                'object_integrity_mismatch')
        require(self.clock() < deadline, 'cycle_deadline')
        return {'body': body, 'version': pin.version, 'policy_sha256': self.receipt.policy_sha256,
                'provider': 'supabase-unqualified', 'retirement_authorized': False,
                'immutable_retention_proven': False}
