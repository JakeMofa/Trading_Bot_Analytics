"""Generated raw-v1 chunks and an independently authenticated disposable PG17 reader."""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import secrets
import os
import sys
import unittest
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "backend/tests"), str(ROOT / "deploy/preprod")]
from postgres.archive_codec import ArchiveIntegrityError, manifest_set_hash, pack_chunk, sha256
from postgres.lifecycle import LifecycleHold
from raw_manifest_progress import (
    JOURNAL,
    LIMITS,
    ReaderIdentity,
    SealedRawInventory,
    VersionedRead,
    compile_inventory,
    resume_status,
    verify_chunk,
)
import test_postgres_trial07_permit as fixture


class RawManifestProgressTest(unittest.TestCase):
    admin = fixture.Trial07Permit.__dict__["admin"]

    @classmethod
    def setUpClass(cls):
        fixture.Trial07Permit.setUpClass.__func__(cls)
        try:
            cls.archive_db = "tradebot_pp" if cls.external else "tradebot_shadow_archive"
            cls.archive_user = "tradebot_reader" if cls.external else "shadow_raw_reader"
            if cls.external:
                cls.archive_dsn = os.getenv("TRADEBOT_TEST_READER_DSN")
                if not cls.archive_dsn or os.getenv("TRADEBOT_COLLECTOR_ENABLED") != "false":
                    raise RuntimeError("generated foundation reader and collector OFF required")
            else:
                with cls.admin() as db:
                    db.execute("CREATE DATABASE tradebot_shadow_archive")
                    db.execute("CREATE ROLE shadow_raw_reader LOGIN")
                cls.archive_dsn = (
                    f"host={cls.socket} dbname={cls.archive_db} user={cls.archive_user}"
                )
            with cls.admin() as db, db.transaction():
                # A colliding run fails CREATE and rolls back. Never reuse or drop preexisting tables.
                db.execute(JOURNAL)
                db.execute(
                    "GRANT SELECT,INSERT,UPDATE ON archive.generated_raw_read_inventory TO tradebot_lifecycle"
                )
                db.execute(
                    "GRANT SELECT,INSERT ON archive.generated_raw_read_chunks TO tradebot_lifecycle"
                )
                if cls.external:
                    cls.create_versions(db)
            if not cls.external:
                with cls.admin(cls.archive_db) as db, db.transaction():
                    db.execute("CREATE SCHEMA archive")
                    db.execute("GRANT USAGE ON SCHEMA archive TO shadow_raw_reader")
                    cls.create_versions(db)
        except BaseException:
            fixture.Trial07Permit.tearDownClass.__func__(cls)
            raise

    @classmethod
    def create_versions(cls, db):
        from psycopg import sql

        db.execute(
            "CREATE TABLE archive.generated_raw_read_versions (object_key text,version text,body bytea, PRIMARY KEY(object_key,version))"
        )
        db.execute(
            sql.SQL("GRANT SELECT ON archive.generated_raw_read_versions TO {}").format(
                sql.Identifier(cls.archive_user)
            )
        )

    @classmethod
    def tearDownClass(cls):
        try:
            if cls.external:
                with cls.admin() as db, db.transaction():
                    db.execute("DROP TABLE archive.generated_raw_read_versions")
                    db.execute("DROP TABLE archive.generated_raw_read_chunks")
                    db.execute("DROP TABLE archive.generated_raw_read_inventory")
        finally:
            fixture.Trial07Permit.tearDownClass.__func__(cls)

    def setUp(self):
        self.key = secrets.token_bytes(32)
        self.origin = "generated-shadow-" + uuid4().hex
        self.generation = str(uuid4())
        self.reader = ReaderIdentity(
            self.archive_db,
            self.archive_user,
            "fixture-revision-1",
            sha256(b"fixture policy"),
        )
        self.reads = 0

    def journal(self):
        from postgres.connection import connect

        return connect(self.lifecycle_dsn)

    def prepare(self, sizes):
        self.manifests = []
        self.local = []
        self.versions = []
        after = None
        count = 0
        with self.admin(self.archive_db) as db:
            with db.transaction():
                for n, size in enumerate(sizes):
                    rows = [
                        dict(
                            origin_id=self.origin,
                            generation_id=self.generation,
                            source="fixture",
                            event_id=f"quote-{count + i:08d}",
                            payload={"bid": "0.5400", "count": 1},
                        )
                        for i in range(size)
                    ]
                    blob, m = pack_chunk(
                        rows,
                        origin_id=self.origin,
                        generation_id=self.generation,
                        after=after,
                        limits=LIMITS,
                    )
                    m["manifest_id"] = f"raw.events:{n:012d}"
                    m["object_key"] = (
                        f"raw-v1/{sha256(self.origin.encode())}/{self.generation}/{m['sha256']}.jsonl.gz"
                    )
                    v = f"version-{n}"
                    db.execute(
                        "INSERT INTO archive.generated_raw_read_versions VALUES(%s,%s,%s)",
                        (m["object_key"], v, blob),
                    )
                    self.manifests.append(m)
                    self.versions.append(v)
                    self.local.append(rows)
                    count += size
                    after = m["coverage"]["last"]
        self.pin = SealedRawInventory(
            self.origin,
            self.generation,
            manifest_set_hash(self.manifests),
            count,
            len(sizes),
            sum(m["byte_count"] for m in self.manifests),
            "immutable-generated-seal-v1",
            self.reader,
            datetime.now(timezone.utc) + timedelta(minutes=10),
        )

    def compile(self):
        compile_inventory(self.journal, self.pin, zip(self.manifests, self.versions), key=self.key)

    def read(self, key, version, challenge, *, max_bytes, timeout_seconds):
        import psycopg

        self.reads += 1
        self.assertLessEqual(timeout_seconds, 4.0)
        with psycopg.connect(self.archive_dsn) as db:
            db.read_only = True
            database, login, effective, mutable, body = db.execute(
                """
                SELECT current_database(),session_user,current_user,
                    has_table_privilege(current_user,'archive.generated_raw_read_versions','INSERT,UPDATE,DELETE,TRUNCATE'),
                    CASE WHEN octet_length(body)<= %s THEN body END
                FROM archive.generated_raw_read_versions WHERE object_key=%s AND version=%s""",
                (max_bytes, key, version),
            ).fetchone()
            self.assertEqual(
                (login, effective, mutable), (self.archive_user, self.archive_user, False)
            )
        # Revision and policy belong to the generated fixture; real Storage still needs a
        # qualified immutable revision and policy binding that survives local retirement.
        return VersionedRead(
            replace(self.reader, archive_id=database, reader=login),
            key,
            version,
            challenge,
            bytes(body),
        )

    def step(self, i, reader=None, **kwargs):
        return verify_chunk(
            self.journal,
            kwargs.pop("pin", self.pin),
            i,
            kwargs.pop("manifest", self.manifests[i]),
            kwargs.pop("version", self.versions[i]),
            kwargs.pop("rows", self.local[i]),
            reader or self.read,
            key=self.key,
            **kwargs,
        )

    def test_resumes_64500_rows_after_interruption_using_stock_seal_and_real_codec(self):
        self.prepare([500] * 129)
        self.compile()
        for i in range(58):
            self.step(i)

        def interrupted(*args, **kwargs):
            self.read(*args, **kwargs)
            raise ConnectionError("lost response after read")

        with self.assertRaises(ConnectionError):
            self.step(58, interrupted)
        checkpoint = resume_status(self.journal, self.pin, key=self.key)
        self.assertEqual((checkpoint["next_ordinal"], checkpoint["rows"]), (58, 29000))
        self.assertFalse(checkpoint["retirement_authorized"])
        for i in range(checkpoint["next_ordinal"], 129):
            result = self.step(i)
        self.assertEqual(
            (result["next_ordinal"], result["rows"], result["compressed_bytes"]),
            (129, 64500, self.pin.compressed_bytes),
        )
        self.assertTrue(result["complete"])
        self.assertFalse(result["retirement_authorized"])
        self.assertEqual(self.reads, 130)
        self.assertEqual(resume_status(self.journal, self.pin, key=self.key), result)

    def test_empty_generation_uses_one_checked_object(self):
        self.prepare([0])
        self.compile()
        result = self.step(0)
        self.assertTrue(result["complete"])
        self.assertEqual(result["rows"], 0)
        self.assertEqual(self.reads, 1)

    def test_expired_altered_misordered_and_replayed_response_are_rejected(self):
        self.prepare([2, 1])
        self.compile()
        with self.assertRaises(LifecycleHold):
            self.step(1)
        with self.assertRaises(ArchiveIntegrityError):
            self.step(0, version="substituted")
        with self.assertRaises(ArchiveIntegrityError):
            self.step(
                0, manifest=dict(self.manifests[0], byte_count=self.manifests[0]["byte_count"] + 1)
            )
        with self.assertRaises(LifecycleHold):
            self.step(
                0,
                pin=replace(self.pin, expires_at=datetime.now(timezone.utc) - timedelta(seconds=1)),
            )
        self.assertEqual(self.reads, 0)
        # Python compares True == 1, but the persisted JSON inputs differ.
        original = self.local[0][0]
        wrong = dict(original, payload=dict(original["payload"], count=True))
        with self.assertRaises(ArchiveIntegrityError):
            self.step(0, rows=[wrong, self.local[0][1]])
        prior = []

        def capture(*args, **kwargs):
            read = self.read(*args, **kwargs)
            prior.append(read)
            return read

        with self.assertRaises(ArchiveIntegrityError):
            self.step(0, capture, rows=[dict(self.local[0][0], payload={}), self.local[0][1]])
        with self.assertRaises(ArchiveIntegrityError):
            self.step(0, lambda *args, **kwargs: prior[0])
        for transform in (
            lambda r: replace(r, body=r.body[:-1]),
            lambda r: replace(r, version="changed"),
            lambda r: replace(r, identity=replace(r.identity, policy_sha256="0" * 64)),
            lambda r: replace(r, identity=replace(r.identity, reader="other_reader")),
        ):
            with self.assertRaises(ArchiveIntegrityError):
                self.step(0, lambda *args, **kwargs: transform(self.read(*args, **kwargs)))
        self.step(0)
        with self.assertRaises(LifecycleHold):
            self.step(0)

    def test_untrusted_index_or_cursor_rejected_and_bad_compile_rolls_back(self):
        self.prepare([2, 1])
        m = self.manifests[0]
        with self.assertRaises(ArchiveIntegrityError):
            compile_inventory(self.journal, self.pin, [(m, "first")], key=self.key)
        wrong_seal = replace(self.pin, seal_sha256="a" * 64)
        with self.assertRaises(ArchiveIntegrityError):
            compile_inventory(
                self.journal, wrong_seal, zip(self.manifests, self.versions), key=self.key
            )
        with self.admin() as db:
            self.assertEqual(
                db.execute(
                    "SELECT count(*) AS n FROM archive.generated_raw_read_inventory WHERE scope IN (%s,%s)",
                    (self.pin.scope, wrong_seal.scope),
                ).fetchone()["n"],
                0,
            )
        self.compile()
        with self.admin() as db:
            db.execute(
                "UPDATE archive.generated_raw_read_chunks SET descriptor_proof=%s WHERE scope=%s AND ordinal=0",
                ("b" * 64, self.pin.scope),
            )
        with self.assertRaises(ArchiveIntegrityError):
            self.step(0)
        with self.admin() as db:
            db.execute(
                "UPDATE archive.generated_raw_read_inventory SET next_ordinal=1 WHERE scope=%s",
                (self.pin.scope,),
            )
        with self.assertRaises(ArchiveIntegrityError):
            self.step(1)
        self.assertEqual(self.reads, 0)

    def test_two_successful_reads_contribute_one_committed_chunk(self):
        self.prepare([1])
        self.compile()

        def overlapping(*args, **kwargs):
            observed = self.read(*args, **kwargs)
            self.assertTrue(self.step(0)["complete"])
            return observed

        with self.assertRaisesRegex(LifecycleHold, "concurrent"):
            self.step(0, overlapping)
        self.assertEqual(self.reads, 2)
        with self.admin() as db:
            row = db.execute(
                "SELECT next_ordinal,verified_rows FROM archive.generated_raw_read_inventory WHERE scope=%s",
                (self.pin.scope,),
            ).fetchone()
        self.assertEqual((row["next_ordinal"], row["verified_rows"]), (1, 1))
