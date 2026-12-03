"""Offline bridge between the real raw-v1 verifier and the version-pinned HTTP GET candidate.

No production constructor or credentials. Only a supplied HTTP mock handles requests;
the generated test owns its socket, version inventory, principal and independent policy
observer. A challenge correlates a local invocation, not a provider-signed assertion.
"""

import asyncio
import base64
import json
import time
from dataclasses import InitVar, dataclass

import httpx
from postgres.archive_codec import ArchiveIntegrityError
from postgres.lifecycle import LifecycleHold
from postgres.versioned_storage_reader import (
    BUCKET,
    ORIGIN,
    PROJECT,
    ObjectPin,
    VersionedStorageReader,
)
from raw_manifest_progress import SealedRawInventory, VersionedRead


@dataclass(frozen=True)
class CycleFixtureInventory(SealedRawInventory):
    transport: InitVar[httpx.MockTransport]

    def __post_init__(self, transport):
        if type(transport) is not httpx.MockTransport:
            raise LifecycleHold("an owned HTTP fixture transport is required")
        object.__setattr__(self, "_fixture_transport", transport)
        self.check()

    def check(self):
        if self.origin != ORIGIN or self.destination.archive_id != f"{PROJECT}/{BUCKET}":
            raise LifecycleHold("exact generated cycle fixture required")
        self._check_fields()


def versioned_fixture_read(inventory, receipt, observe_identity):
    """Return a synchronous read callback for verify_chunk; policy/epoch come from the fixture.

    The stock HTTP candidate cannot attest policy immutability. A real provider would
    need an independently trusted policy/retention mechanism; this adapter is offline.
    """
    if type(inventory) is not CycleFixtureInventory:
        raise LifecycleHold("generated cycle fixture required")
    inventory.check()
    receipt.validate()
    if (receipt.origin, receipt.generation, receipt.reader_uid, receipt.policy_sha256) != (
        inventory.origin,
        inventory.generation,
        inventory.destination.reader,
        inventory.destination.policy_sha256,
    ):
        raise ArchiveIntegrityError("fixture source or authenticated reader scope differs")

    claims = {
        "iss": f"https://{PROJECT}.supabase.co/auth/v1",
        "sub": receipt.reader_uid,
        "role": "authenticated",
        "exp": int(time.time()) + 300,
        "app_metadata": {"tradebot_origin": ORIGIN, "tradebot_role": "pp_storage_history_reader"},
    }
    payload = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    fixture_token = "offline." + payload + ".unsigned_fixture"

    def read(key, version, challenge, *, max_bytes, timeout_seconds):
        inventory.check()
        if observe_identity() != inventory.destination:
            raise ArchiveIntegrityError("fixture access or archive revision changed")
        # The stock client validates the complete object key against its own receipt,
        # pinned SHA, generation, origin and fixed bucket before issuing either GET.
        digest = key.rsplit("/", 1)[-1].removesuffix(".jsonl.gz")
        pin = ObjectPin(key, version, digest, max_bytes)

        async def download():
            async with (
                asyncio.timeout(timeout_seconds),
                VersionedStorageReader(
                    receipt,
                    fixture_token,
                    "sb_publishable_generated_fixture",
                    enabled=True,
                    mock_transport=inventory._fixture_transport,
                ) as reader,
            ):
                return await reader.read(pin)

        result = asyncio.run(download())
        if (
            observe_identity() != inventory.destination
            or result["version"] != version
            or result["policy_sha256"] != receipt.policy_sha256
        ):
            raise ArchiveIntegrityError("fixture access, version or policy changed during read")
        return VersionedRead(inventory.destination, key, version, challenge, result["body"])

    return read
