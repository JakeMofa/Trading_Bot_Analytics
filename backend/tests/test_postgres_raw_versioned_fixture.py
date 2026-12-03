"""Stock codec / version-pinned candidate / generated journal via real loopback HTTP."""

from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from http import client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import sys
from threading import Thread
from urllib.parse import urlsplit, parse_qs
import unittest
from uuid import uuid4

import httpx

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "backend/tests"), str(ROOT / "deploy/preprod")]
import test_postgres_raw_manifest_progress as pg
from postgres.archive_codec import ArchiveIntegrityError, manifest_set_hash, pack_chunk, sha256
from postgres.lifecycle import LifecycleHold
from postgres.versioned_storage_reader import (
    BUCKET,
    ORIGIN,
    PROJECT,
    PolicyReceipt,
    VersionedReadError,
)
from raw_manifest_progress import (
    LIMITS,
    ReaderIdentity,
    SealedRawInventory,
    compile_inventory,
    resume_status,
    verify_chunk,
)
from raw_versioned_fixture import CycleFixtureInventory, versioned_fixture_read


@contextmanager
def loopback_objects(uid):
    versions = {}
    current = {}
    requests = []
    flags = {"deny": False}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            url = urlsplit(self.path)
            metadata = "/object/info/" in url.path
            prefix = f"/storage/v1/object/{'info/' if metadata else ''}{BUCKET}/"
            key = url.path.removeprefix(prefix)
            pinned = parse_qs(url.query).get("versionId", [])
            requests.append((metadata, key, tuple(pinned)))
            import base64

            try:
                middle = self.headers["Authorization"].split(".")[1]
                claims = json.loads(base64.urlsafe_b64decode(middle + "=" * (-len(middle) % 4)))
                recognized = (
                    self.headers["apikey"] == "sb_publishable_generated_fixture"
                    and claims["sub"] == uid
                )
            except (AttributeError, IndexError, KeyError, ValueError):
                recognized = False
            if flags["deny"] or not recognized:
                self.send_error(403)
                return
            if not url.path.startswith(prefix) or len(pinned) != 1:
                self.send_error(400)
                return
            version = pinned[0]
            if (key, version) not in versions:
                self.send_error(404)
                return
            data = versions[key, version]
            if metadata:
                data = json.dumps(
                    dict(
                        name=key,
                        bucket_id=BUCKET,
                        version=version,
                        size=len(data) if data is not None else 0,
                        is_versioned=True,
                        is_delete_marker=data is None,
                        archived_at="2026-01-01T00:00:00Z" if current[key] != version else None,
                    )
                ).encode()
            if data is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()

    def forward(req):
        # MockTransport rewrites ONLY the destination of this stock GET to our owned socket.
        if req.method != "GET" or req.url.host != f"{PROJECT}.supabase.co":
            raise AssertionError("unexpected fixture request")
        conn = client.HTTPConnection("127.0.0.1", server.server_port, timeout=1.5)
        try:
            conn.request(req.method, req.url.raw_path.decode(), headers=dict(req.headers))
            response = conn.getresponse()
            body = response.read(LIMITS.max_object_bytes + 1)
            return httpx.Response(response.status, stream=httpx.ByteStream(body))
        finally:
            conn.close()

    try:
        yield versions, current, requests, flags, httpx.MockTransport(forward)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


class VersionedRawFixture(unittest.TestCase):
    setUpClass = pg.RawManifestProgressTest.__dict__["setUpClass"]
    tearDownClass = pg.RawManifestProgressTest.__dict__["tearDownClass"]
    admin = pg.RawManifestProgressTest.__dict__["admin"]
    create_versions = pg.RawManifestProgressTest.__dict__["create_versions"]
    journal = pg.RawManifestProgressTest.journal

    def setUp(self):
        self.key = secrets.token_bytes(32)
        self.generation = str(uuid4())
        uid = str(uuid4())
        self.identity = ReaderIdentity(
            f"{PROJECT}/{BUCKET}", uid, "immutable-fixture-r1", sha256(b"private fixture policy")
        )
        self.observed_identity = self.identity
        self.versions, self.current, self.requests, self.flags, self.transport = self.enterContext(
            loopback_objects(uid)
        )
        self.manifests = []
        self.ids = []
        self.rows = []
        after = None
        for i in range(3):
            row = dict(
                origin_id=ORIGIN,
                generation_id=self.generation,
                source="fixture",
                event_id=str(i),
                payload={"bid": "0.5400"},
            )
            blob, m = pack_chunk(
                [row], origin_id=ORIGIN, generation_id=self.generation, after=after, limits=LIMITS
            )
            key = f"raw-v1/{sha256(ORIGIN.encode())}/{self.generation}/{m['sha256']}.jsonl.gz"
            m.update(object_key=key, manifest_id=f"raw.events:{i:012d}")
            v = str(uuid4())
            self.versions[key, v] = blob
            self.current[key] = v
            self.manifests.append(m)
            self.ids.append(v)
            self.rows.append([row])
            after = m["coverage"]["last"]
        self.base = dict(
            origin=ORIGIN,
            generation=self.generation,
            seal_sha256=manifest_set_hash(self.manifests),
            sealed_rows=3,
            objects=3,
            compressed_bytes=sum(m["byte_count"] for m in self.manifests),
            source_revision="sealed-fixture-1",
            destination=self.identity,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
        )
        self.pin = CycleFixtureInventory(**self.base, transport=self.transport)
        self.receipt = PolicyReceipt(
            PROJECT, BUCKET, ORIGIN, self.generation, self.identity.policy_sha256, True, uid
        )
        self.read = versioned_fixture_read(self.pin, self.receipt, lambda: self.observed_identity)
        compile_inventory(self.journal, self.pin, zip(self.manifests, self.ids), key=self.key)

    def step(self, i, reader=None):
        return verify_chunk(
            self.journal,
            self.pin,
            i,
            self.manifests[i],
            self.ids[i],
            self.rows[i],
            reader or self.read,
            key=self.key,
        )

    def test_replacement_and_current_delete_marker_still_read_exact_version(self):
        m = self.manifests[0]
        key = m["object_key"]
        replacement = str(uuid4())
        self.versions[key, replacement] = b"different latest body"
        self.current[key] = replacement
        self.assertEqual(self.step(0)["next_ordinal"], 1)
        m = self.manifests[1]
        key = m["object_key"]
        marker = str(uuid4())
        self.versions[key, marker] = None
        self.current[key] = marker
        with self.assertRaisesRegex(VersionedReadError, "metadata_version_not_protected"):
            self.read(key, marker, "marker-control", max_bytes=m["byte_count"], timeout_seconds=4)
        self.assertEqual(self.requests.pop(), (True, key, (marker,)))
        saved = resume_status(self.journal, self.pin, key=self.key)
        self.assertEqual(saved["next_ordinal"], 1)
        self.step(saved["next_ordinal"])
        last = self.step(2)
        self.assertTrue(last["complete"])
        self.assertFalse(last["retirement_authorized"])
        self.assertEqual(
            self.requests,
            [
                (info, m["object_key"], (v,))
                for m, v in zip(self.manifests, self.ids)
                for info in (True, False)
            ],
        )
        # Late loss after a complete historical checkpoint cannot authorize a local removal.
        del self.versions[self.manifests[0]["object_key"], self.ids[0]]
        with self.assertRaisesRegex(VersionedReadError, "version_read_unavailable"):
            self.read(
                self.manifests[0]["object_key"],
                self.ids[0],
                "fresh-terminal-read",
                max_bytes=self.manifests[0]["byte_count"],
                timeout_seconds=4,
            )
        self.assertFalse(
            resume_status(self.journal, self.pin, key=self.key)["retirement_authorized"]
        )

    def test_loss_denial_policy_drift_expiry_and_cross_generation_preserve_cursor(self):
        self.step(0)
        key = self.manifests[1]["object_key"]
        v = self.ids[1]
        replacement = str(uuid4())
        self.versions[key, replacement] = self.versions[key, v]
        self.current[key] = replacement
        saved = self.versions.pop((key, v))
        with self.assertRaisesRegex(VersionedReadError, "version_read_unavailable"):
            self.step(1)
        self.assertEqual(self.requests[-1], (True, key, (v,)))
        self.versions[key, v] = saved
        self.flags["deny"] = True
        with self.assertRaisesRegex(VersionedReadError, "version_read_unavailable"):
            self.step(1)
        self.flags["deny"] = False
        self.observed_identity = replace(self.identity, policy_sha256="1" * 64)
        count = len(self.requests)
        with self.assertRaisesRegex(ArchiveIntegrityError, "revision changed"):
            self.step(1)
        self.assertEqual(len(self.requests), count)
        self.assertEqual(resume_status(self.journal, self.pin, key=self.key)["next_ordinal"], 1)
        calls = iter([self.identity, self.observed_identity])
        read = versioned_fixture_read(self.pin, self.receipt, lambda: next(calls))
        with self.assertRaisesRegex(ArchiveIntegrityError, "during read"):
            self.step(1, read)
        with self.assertRaisesRegex(ArchiveIntegrityError, "scope differs"):
            versioned_fixture_read(
                self.pin, replace(self.receipt, generation=str(uuid4())), lambda: self.identity
            )
        with self.assertRaises(LifecycleHold):
            CycleFixtureInventory(
                **(self.base | {"expires_at": datetime.now(timezone.utc) - timedelta(seconds=1)}),
                transport=self.transport,
            )
        self.observed_identity = self.identity
        self.assertEqual(self.step(1)["next_ordinal"], 2)

    def test_base_rejects_cycle_and_fixture_rejects_unbound_transport(self):
        with self.assertRaises(LifecycleHold):
            SealedRawInventory(**self.base).check()
        for transport in (None, object()):
            with self.assertRaisesRegex(LifecycleHold, "fixture transport"):
                CycleFixtureInventory(**self.base, transport=transport)
        with self.assertRaisesRegex(LifecycleHold, "exact generated cycle"):
            CycleFixtureInventory(
                **(self.base | {"origin": "pp-live-pp-benchmark-watch"}), transport=self.transport
            )
        self.assertEqual(self.requests, [])
