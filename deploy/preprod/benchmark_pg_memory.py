"""Exact, read-only selection of the separately qualified Benchmark PG quota.

No receipt means the unchanged 512 MiB contract. This module never creates a
receipt, changes a quota, authorizes collection, or performs a rollback.
"""
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import stat

from controller import BENCHMARK_INSTANCE, DeploymentHold, HostBinding, require

PROFILE_PATH = Path('/etc/tradebot/benchmark-pg-memory.json')
_ROOT_UID = 0
DEFAULT_PROFILE = 'pg-512m-v1'
BENCHMARK_PROFILE = 'benchmark-pg-1g-v1'
DEFAULT_BYTES = 512 * 1024**2
BENCHMARK_BYTES = 1024 * 1024**2
LARGE_PROFILE = 'benchmark-pg-2p5g-v1'
LARGE_BYTES = 5 * 1024**3 // 2
NAMED_PROFILES = {BENCHMARK_PROFILE: BENCHMARK_BYTES, LARGE_PROFILE: LARGE_BYTES}
POSTGRES_VOLUME = 'tradebot_pp_pgdata'


def _read(path):
    try:
        before = path.lstat()
    except FileNotFoundError:
        return None
    require(stat.S_ISREG(before.st_mode), 'postgres_memory_receipt_unsafe')
    require(not path.parent.is_symlink(), 'postgres_memory_receipt_unsafe')
    parent = path.parent.stat()
    require(parent.st_uid == _ROOT_UID and not parent.st_mode & 0o022,
            'postgres_memory_receipt_unsafe')
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(descriptor)
        require((before.st_dev, before.st_ino) == (info.st_dev, info.st_ino)
                and stat.S_ISREG(info.st_mode) and info.st_uid == _ROOT_UID
                and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o600
                and 0 < info.st_size <= 4096, 'postgres_memory_receipt_unsafe')
        with os.fdopen(descriptor, 'rb', closefd=False) as stream:
            raw = stream.read(4097)
        after = os.fstat(descriptor)
        identity = lambda x: (x.st_dev, x.st_ino, x.st_uid, x.st_mode,
                              x.st_nlink, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
        require(len(raw) == info.st_size and identity(info) == identity(after),
                'postgres_memory_receipt_changed')
        return raw, identity(info)
    finally:
        os.close(descriptor)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'postgres_memory_receipt_invalid')
        result[key] = value
    return result


@dataclass(frozen=True)
class MemoryProfile:
    profile_id: str
    memory_bytes: int
    postgres_id: str | None
    postgres_volume: str
    receipt_sha256: str | None
    _path: Path = field(repr=False)
    _identity: tuple | None = field(repr=False)

    def assert_unchanged(self):
        current = _resolve(self._path)
        require(current == self, 'postgres_memory_profile_changed')


def _resolve(path):
    try:
        snapshot = _read(path)
        if snapshot is None:
            return MemoryProfile(DEFAULT_PROFILE, DEFAULT_BYTES, None,
                                 POSTGRES_VOLUME, None, path, None)
        raw, identity = snapshot
        binding = HostBinding.from_marker()
        binding.validate()
        require(binding.hostname == BENCHMARK_INSTANCE, 'postgres_memory_wrong_host')
        doc = json.loads(raw, object_pairs_hook=_unique_object)
        require(type(doc) is dict and set(doc) == {
            'version', 'profile_id', 'instance', 'postgres_id', 'postgres_volume',
            'memory_bytes', 'memory_swap_bytes'}, 'postgres_memory_receipt_invalid')
        require(type(doc['version']) is int and doc['version'] == 1
                and doc['profile_id'] in NAMED_PROFILES
                and doc['instance'] == BENCHMARK_INSTANCE
                and doc['postgres_volume'] == POSTGRES_VOLUME
                and type(doc['memory_bytes']) is int and doc['memory_bytes'] == NAMED_PROFILES[doc['profile_id']]
                and type(doc['memory_swap_bytes']) is int and doc['memory_swap_bytes'] == doc['memory_bytes']
                and type(doc['postgres_id']) is str
                and re.fullmatch('[0-9a-f]{64}', doc['postgres_id']) is not None,
                'postgres_memory_receipt_invalid')
        return MemoryProfile(doc['profile_id'], doc['memory_bytes'], doc['postgres_id'],
                             POSTGRES_VOLUME, hashlib.sha256(raw).hexdigest(), path, identity)
    except DeploymentHold:
        raise
    except (OSError, ValueError, TypeError, KeyError):
        raise DeploymentHold('postgres_memory_receipt_invalid') from None


def resolve_profile():
    """Resolve one exact fixed-path contract; malformed receipts never default."""
    return _resolve(PROFILE_PATH)


def validate_public_evidence(value, instance):
    """Validate evidence against the independently authenticated instance."""
    fields = {'profile_id', 'memory_bytes', 'memory_swap_bytes', 'postgres_id',
              'postgres_volume', 'receipt_sha256'}
    require(type(value) is dict and set(value) == fields,
            'postgres_memory_evidence_invalid')
    require(type(value['postgres_id']) is str
            and re.fullmatch('[0-9a-f]{64}', value['postgres_id']) is not None
            and value['postgres_volume'] == POSTGRES_VOLUME
            and type(value['memory_bytes']) is int
            and type(value['memory_swap_bytes']) is int,
            'postgres_memory_evidence_invalid')
    if value['profile_id'] == DEFAULT_PROFILE:
        require(value['memory_bytes'] == value['memory_swap_bytes'] == DEFAULT_BYTES
                and value['receipt_sha256'] is None,
                'postgres_memory_evidence_invalid')
    else:
        require(type(value['profile_id']) is str and value['profile_id'] in NAMED_PROFILES
                and instance == BENCHMARK_INSTANCE
                and value['memory_bytes'] == value['memory_swap_bytes'] == NAMED_PROFILES[value['profile_id']]
                and type(value['receipt_sha256']) is str
                and re.fullmatch('[0-9a-f]{64}', value['receipt_sha256']) is not None,
                'postgres_memory_evidence_invalid')
    return {key: value[key] for key in sorted(fields)}
