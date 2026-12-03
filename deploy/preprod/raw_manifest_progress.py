"""Offline qualification of resumable raw-v1 readback on disposable PostgreSQL.

The compiler streams a sealed catalog into a private, generated index. A chunk
check compares local rows with bytes supplied by an independent versioned
reader. The adapter must authenticate its reported identity, policy and immutable
version. No hosted adapter, retirement permit or partition operation exists here.
"""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import hmac
import os
import re
from uuid import UUID, uuid4

from long_window_shadow import INITIAL, limits as socket_limits
from postgres.archive_codec import (
    ArchiveIntegrityError,
    ArchiveLimits,
    CycleBudget,
    encoded,
    sha256,
    unpack_chunk,
)
from postgres.lifecycle import LifecycleHold


# Fixture schema only. No application migration or service grants.
JOURNAL = """
CREATE TABLE archive.generated_raw_read_inventory(
    scope text PRIMARY KEY, next_ordinal bigint NOT NULL, verified_rows bigint NOT NULL,
    verified_bytes bigint NOT NULL, chain text NOT NULL, proof text NOT NULL);
CREATE TABLE archive.generated_raw_read_chunks(
    scope text NOT NULL REFERENCES archive.generated_raw_read_inventory(scope),
    ordinal bigint NOT NULL, descriptor_proof text NOT NULL,
    PRIMARY KEY(scope,ordinal));
"""
LIMITS = ArchiveLimits()
SEAL_FIELDS = ("manifest_id", "sha256", "row_count", "byte_count", "coverage")


def limits(db, readonly):
    """Restrict journal I/O to a private local socket or the exact owned CI test endpoint."""
    supplied = os.getenv("TRADEBOT_TEST_LIFECYCLE_DSN")
    if not supplied:
        return socket_limits(db, readonly)
    from psycopg.conninfo import conninfo_to_dict

    expected = conninfo_to_dict(supplied)
    if (
        (
            os.getenv("TRADEBOT_DATA_MODE"),
            os.getenv("TRADEBOT_ORIGIN_ID"),
            os.getenv("TRADEBOT_COLLECTOR_ENABLED"),
        )
        != ("generated", "generated-pp", "false")
        or (db.info.host, str(db.info.port), db.info.dbname, db.info.user)
        != (expected.get("host"), expected.get("port", "5432"), "tradebot_pp", "tradebot_lifecycle")
        or (expected.get("dbname"), expected.get("user")) != ("tradebot_pp", "tradebot_lifecycle")
    ):
        raise LifecycleHold("owned generated CI journal endpoint required")
    if readonly:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
    db.execute("SET LOCAL statement_timeout='1200ms'")
    db.execute("SET LOCAL lock_timeout='75ms'")
    if not db.execute(
        "SELECT session_user=current_user AND current_user='tradebot_lifecycle' AS bound"
    ).fetchone()["bound"]:
        raise LifecycleHold("owned lifecycle journal login required")


@dataclass(frozen=True)
class ReaderIdentity:
    archive_id: str
    reader: str
    revision: str
    policy_sha256: str


@dataclass(frozen=True)
class SealedRawInventory:
    origin: str
    generation: str
    seal_sha256: str
    sealed_rows: int
    objects: int
    compressed_bytes: int
    source_revision: str
    destination: ReaderIdentity
    expires_at: datetime

    def check(self):
        if not self.origin.startswith("generated-shadow-"):
            raise LifecycleHold("generated raw inventory origin required")
        self._check_fields()

    def _check_fields(self):
        if (
            str(UUID(self.generation)) != self.generation
            or not re.fullmatch(r"[a-f0-9]{64}", self.seal_sha256)
            or not re.fullmatch(r"[a-f0-9]{64}", self.destination.policy_sha256)
            or any(
                not isinstance(v, str) or not 1 <= len(v) <= 256
                for v in (
                    self.source_revision,
                    self.destination.archive_id,
                    self.destination.reader,
                    self.destination.revision,
                )
            )
            or type(self.objects) is not int
            or self.objects < 1
            or type(self.sealed_rows) is not int
            or self.sealed_rows < 0
            or type(self.compressed_bytes) is not int
            or self.compressed_bytes < 1
            or self.expires_at.utcoffset() is None
            or self.expires_at <= datetime.now(timezone.utc)
        ):
            raise LifecycleHold("invalid or expired generated raw inventory")

    @property
    def scope(self):
        return sha256(encoded(["raw-read-scope-v1", asdict(self)]))


@dataclass(frozen=True)
class VersionedRead:
    identity: ReaderIdentity
    key: str
    version: str
    challenge: str
    body: bytes


def signature(key, *parts):
    if not isinstance(key, bytes) or len(key) < 32:
        raise LifecycleHold("fixture journal signing key required")
    return hmac.digest(key, encoded(parts), "sha256").hex()


def descriptor(pin, ordinal, manifest, version):
    coverage = manifest["coverage"]
    key = f"raw-v1/{sha256(pin.origin.encode())}/{pin.generation}/{manifest['sha256']}.jsonl.gz"
    if (
        not re.fullmatch(r"[a-f0-9]{64}", manifest["sha256"])
        or manifest.get("origin_id", pin.origin) != pin.origin
        or manifest.get("generation_id", pin.generation) != pin.generation
        or manifest["object_key"] != key
        or manifest["manifest_id"] != f"raw.events:{ordinal:012d}"
        or manifest["format_version"] != 1
        or coverage["format_version"] != 1
        or coverage["dataset"] != "raw.events"
        or coverage["origin_id"] != pin.origin
        or coverage["generation_id"] != pin.generation
        or type(manifest["byte_count"]) is not int
        or not 0 < manifest["byte_count"] <= LIMITS.max_object_bytes
        or type(manifest["row_count"]) is not int
        or not 0 <= manifest["row_count"] <= LIMITS.max_rows
        or not isinstance(version, str)
        or not 1 <= len(version) <= 256
    ):
        raise ArchiveIntegrityError("raw object scope, ordinal, version or bounds mismatch")
    return [manifest["object_key"], version, {k: manifest[k] for k in SEAL_FIELDS}]


def compile_inventory(journal, pin, manifest_versions, *, key):
    """One-time offline catalog compilation. A failed compile publishes no index.

    The source iterator must present one immutable source revision in canonical
    ordinal order. Its SHA-256 is exactly archive_codec.manifest_set_hash.
    The durable index and first checkpoint become visible in one transaction.
    """
    pin.check()
    scope = pin.scope
    digest = hashlib.sha256(b"[")
    after = None
    count = rows = size = 0
    with journal() as db, db.transaction():
        limits(db, False)
        db.execute(
            "INSERT INTO archive.generated_raw_read_inventory VALUES(%s,0,0,0,%s,%s)",
            (scope, INITIAL, signature(key, "cursor", scope, 0, 0, 0, INITIAL)),
        )
        for manifest, version in manifest_versions:
            current = descriptor(pin, count, manifest, version)
            coverage = manifest["coverage"]
            if (
                count >= pin.objects
                or coverage["after"] != after
                or (manifest["row_count"] == 0 and pin.objects != 1)
            ):
                raise ArchiveIntegrityError("raw manifest chain discontinuity")
            if count:
                digest.update(b",")
            digest.update(encoded(current[-1]))
            db.execute(
                "INSERT INTO archive.generated_raw_read_chunks VALUES(%s,%s,%s)",
                (scope, count, signature(key, "chunk", scope, count, current)),
            )
            after = coverage["last"]
            count += 1
            rows += manifest["row_count"]
            size += manifest["byte_count"]
        digest.update(b"]")
        if (digest.hexdigest(), count, rows, size) != (
            pin.seal_sha256,
            pin.objects,
            pin.sealed_rows,
            pin.compressed_bytes,
        ):
            raise ArchiveIntegrityError("raw inventory differs from sealed catalog")
        pin.check()


def read_progress(db, scope, key):
    row = db.execute(
        "SELECT * FROM archive.generated_raw_read_inventory WHERE scope=%s", (scope,)
    ).fetchone()
    if not row:
        raise LifecycleHold("compiled raw inventory missing")
    fields = [row[k] for k in ("next_ordinal", "verified_rows", "verified_bytes", "chain")]
    if not hmac.compare_digest(row["proof"], signature(key, "cursor", scope, *fields)):
        raise ArchiveIntegrityError("raw progress signature mismatch")
    return row


def resume_status(journal, pin, *, key):
    """Load the last committed cursor after a restart; it grants no retirement authority."""
    pin.check()
    with journal() as db, db.transaction():
        limits(db, True)
        row = read_progress(db, pin.scope, key)
    return dict(
        next_ordinal=row["next_ordinal"],
        rows=row["verified_rows"],
        compressed_bytes=row["verified_bytes"],
        chain=row["chain"],
        complete=row["next_ordinal"] == pin.objects,
        retirement_authorized=False,
    )


def verify_chunk(journal, pin, ordinal, manifest, version, local_rows, read_version, *, key):
    """One bounded independent read, followed by a short CAS journal transaction.

    The caller supplies rows from the exact sealed source revision; the trusted
    reader returns authenticated object key/version and policy evidence for
    this request. Reopening this journal requires the same certified scope.
    """
    pin.check()
    if type(ordinal) is not int or not 0 <= ordinal < pin.objects:
        raise ArchiveIntegrityError("chunk ordinal outside inventory")
    scope = pin.scope
    current = descriptor(pin, ordinal, manifest, version)
    with journal() as db, db.transaction():
        limits(db, True)
        old = read_progress(db, scope, key)
        cert = db.execute(
            "SELECT descriptor_proof FROM archive.generated_raw_read_chunks WHERE scope=%s AND ordinal=%s",
            (scope, ordinal),
        ).fetchone()
        if old["next_ordinal"] != ordinal:
            raise LifecycleHold("stale or out-of-order raw checkpoint")
        if not cert or not hmac.compare_digest(
            cert["descriptor_proof"], signature(key, "chunk", scope, ordinal, current)
        ):
            raise ArchiveIntegrityError("raw descriptor differs from compiled object/version")
    if len(local_rows) != manifest["row_count"]:
        raise ArchiveIntegrityError("local page count mismatch")
    with CycleBudget(LIMITS) as budget:
        challenge = str(uuid4())
        timeout = budget.request(manifest["byte_count"])
        result = read_version(
            manifest["object_key"],
            version,
            challenge,
            max_bytes=manifest["byte_count"],
            timeout_seconds=timeout,
        )
        budget.check()
        if (result.identity, result.key, result.version, result.challenge) != (
            pin.destination,
            manifest["object_key"],
            version,
            challenge,
        ):
            raise ArchiveIntegrityError("raw read identity, policy, version or challenge mismatch")
        if not isinstance(result.body, bytes):
            raise ArchiveIntegrityError("raw read must return bytes")
        archived_rows = unpack_chunk(result.body, manifest, LIMITS)
        if any(encoded(a) != encoded(b) for a, b in zip(archived_rows, local_rows, strict=True)):
            raise ArchiveIntegrityError("versioned raw read differs from local data")
        rows = old["verified_rows"] + manifest["row_count"]
        size = old["verified_bytes"] + manifest["byte_count"]
        chain = sha256(
            encoded([old["chain"], ordinal, cert["descriptor_proof"], sha256(result.body)])
        )
        done = ordinal + 1 == pin.objects
        if done and (rows, size) != (pin.sealed_rows, pin.compressed_bytes):
            raise ArchiveIntegrityError("terminal raw coverage mismatch")
        with journal() as db, db.transaction():
            limits(db, False)
            pin.check()
            budget.check()
            updated = db.execute(
                """UPDATE archive.generated_raw_read_inventory SET
                next_ordinal=%s,verified_rows=%s,verified_bytes=%s,chain=%s,proof=%s
                WHERE scope=%s AND proof=%s AND clock_timestamp()<%s RETURNING next_ordinal""",
                (
                    ordinal + 1,
                    rows,
                    size,
                    chain,
                    signature(key, "cursor", scope, ordinal + 1, rows, size, chain),
                    scope,
                    old["proof"],
                    pin.expires_at,
                ),
            ).fetchone()
            if not updated:
                raise LifecycleHold("concurrent or expired raw checkpoint")
            budget.check()
    return dict(
        next_ordinal=ordinal + 1,
        rows=rows,
        compressed_bytes=size,
        chain=chain,
        complete=done,
        retirement_authorized=False,
    )
