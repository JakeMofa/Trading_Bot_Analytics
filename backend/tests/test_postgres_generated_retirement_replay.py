"""Disposable generated-origin retirement with two independent logins and actual partition drops.

Only tests own this verifier; it never issues a PP permit. The destination is a generated
PostgreSQL version store, not Supabase Storage or evidence of hosted retention.
"""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from types import MappingProxyType
import sys
import unittest
import asyncio
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'backend'), str(ROOT / 'backend/tests'), str(ROOT / 'deploy/preprod')]
import test_postgres_raw_manifest_progress as progress_fixture
from postgres.archive_codec import ArchiveIntegrityError, ArchiveLimit, ArchiveLimits, ArchiveUnavailable, CycleBudget, encoded
from postgres.archive_codec import pack_chunk, sha256
from postgres.connection import connect
from postgres.history import ArchiveHistory
from postgres.lifecycle import ArchiveWorker, LifecycleHold, LifecycleRepository
from postgres.sealed_manifest_reader import ManifestBinding, read_page
from postgres.versioned_storage_reader import ObjectPin, PolicyReceipt, VersionedReadError, VersionedStorageReader
import raw_manifest_progress as progress


class GeneratedVersions:
    """INSERT-only fixture construction; all verification reads use the separate SELECT-only login."""

    def __init__(self, fixture):
        self.fixture = fixture
        self.versions = {}
        self.approved_by_generation = {}
        self.raw_reads = []
        self.structured_reads = []
        self.on_raw_read = None

    def put_if_absent(self, key, body, *, timeout_seconds):
        f = self.fixture
        with f.admin(f.archive_db) as db:
            if key in self.versions:
                previous = db.execute('SELECT body FROM archive.generated_raw_read_versions WHERE object_key=%s AND version=%s',
                                      (key, self.versions[key])).fetchone()
                f.assertEqual(bytes(previous['body']), body)
            else:
                version = str(uuid4())
                db.execute('INSERT INTO archive.generated_raw_read_versions VALUES (%s,%s,%s)', (key, version, body))
                self.versions[key] = version

    def put_structured(self, records, *, timeout_seconds):
        for row in records:
            self.put_if_absent(self.structured_key(row), encoded(row), timeout_seconds=timeout_seconds)

    def structured_key(self, row):
        self.fixture.assertEqual(row['origin_id'], self.fixture.origin)
        return f"fixture/{row['origin_id']}/{row['generation_id']}/{row['id']}"

    def read_version(self, key, version, challenge, *, max_bytes, timeout_seconds):
        f = self.fixture
        f.assertLessEqual(timeout_seconds, 4.0)
        with psycopg.connect(f.archive_dsn) as db:
            db.read_only = True
            observed = db.execute("""SELECT current_database(),session_user,current_user,
                current_setting('transaction_read_only'),
                has_table_privilege(current_user,'archive.generated_raw_read_versions','INSERT,UPDATE,DELETE,TRUNCATE'),
                CASE WHEN octet_length(body)<=%s THEN body END FROM archive.generated_raw_read_versions
                WHERE object_key=%s AND version=%s""", (max_bytes, key, version)).fetchone()
            if observed is None or observed[-1] is None:
                raise ArchiveUnavailable('requested generated revision unavailable')
            f.assertEqual(observed[:-1], (f.archive_db, f.archive_user, f.archive_user, 'on', False))
            return progress.VersionedRead(f.reader, key, version, challenge, bytes(observed[-1]))

    def read_authenticated(self, key, *, max_bytes, timeout_seconds):
        generation = key.split('/')[2]
        version = self.versions[key]
        if generation in self.approved_by_generation:
            expected = self.approved_by_generation[generation].get(key)
            if expected is None or expected != version:
                raise ArchiveIntegrityError('version mapping differs from compiled raw inventory')
            version = expected
        response = self.read_version(key, version, str(uuid4()),
                                     max_bytes=max_bytes, timeout_seconds=timeout_seconds)
        self.raw_reads.append((key, response.version))
        if self.on_raw_read is not None:
            callback, self.on_raw_read = self.on_raw_read, None
            callback()
        return response.body

    def read_structured_authenticated(self, records, *, max_bytes, timeout_seconds):
        result = []
        for row in records:
            key = self.structured_key(row)
            response = self.read_version(key, self.versions[key], str(uuid4()),
                                         max_bytes=max_bytes, timeout_seconds=timeout_seconds)
            result.append(json.loads(response.body))
            self.structured_reads.append(row['id'])
        self.fixture.assertLessEqual(len(encoded(result)), max_bytes)
        return result


class GeneratedRetirement(unittest.TestCase):
    shared = progress_fixture.RawManifestProgressTest
    setUpClass = shared.__dict__['setUpClass']
    tearDownClass = shared.__dict__['tearDownClass']
    create_versions = shared.__dict__['create_versions']
    admin = shared.__dict__['admin']
    journal = shared.journal

    def setUp(self):
        self.shared.setUp(self)
        self.repo = LifecycleRepository(self.journal)
        self.limits = ArchiveLimits(max_rows=2)
        self.transport = GeneratedVersions(self)
        self.worker = ArchiveWorker(self.repo, self.transport, self.limits)
        self.history = ArchiveHistory(self.repo, self.transport, self.limits)
        self.session = str(uuid4())
        self.started = datetime.now(timezone.utc) - timedelta(hours=146)
        self.a = self.repo.bootstrap(self.origin, self.started)['generation_id']
        self.generations = [self.a]
        self.addCleanup(self.cleanup_origin)
        self.set_owner(True)
        self.index = 0

    def cleanup_origin(self):
        # Each method uses one random generated-shadow origin and the exact created UUIDs.
        with self.admin() as db, db.transaction():
            for channel in ('archive.reader_leases','archive.checkpoints','archive.manifests','ops.writer_state',
                            'ops.outbox'):
                db.execute(sql.SQL('DELETE FROM {} WHERE origin_id=%s').format(sql.Identifier(*channel.split('.'))),
                           (self.origin,))
            for generation in self.generations:
                name = 'events_g_' + generation.replace('-', '')
                db.execute(sql.SQL('DROP TABLE IF EXISTS raw.{}').format(sql.Identifier(name)))
            db.execute('DELETE FROM archive.generations WHERE origin_id=%s', (self.origin,))

    def set_owner(self, enabled):
        with self.journal() as db:
            db.execute("""UPDATE ops.writer_state SET collector_enabled=%s,collector_session_id=%s,
                collector_lease_expires_at=CASE WHEN %s THEN now()+interval '10 minutes' END,
                epoch=epoch+1 WHERE origin_id=%s""",
                       (enabled, self.session if enabled else None, enabled, self.origin))

    def write(self, generation):
        # Separate application transaction, including the durable UUID and lease fence used for this fixture.
        self.index += 1
        event = f'quote-{self.index:08d}'
        with connect(self.app_dsn) as db:
            state = db.execute("""SELECT generation_id FROM ops.writer_state WHERE origin_id=%s
                AND collector_enabled AND collector_session_id=%s AND collector_lease_expires_at>clock_timestamp()
                FOR SHARE""", (self.origin, self.session)).fetchone()
            self.assertEqual(state['generation_id'], generation)
            payload = {'bid': '0.5400', 'depth': 1, 'event_id': event}
            digest = sha256(encoded(payload))
            db.execute("""INSERT INTO raw.events (generation_id,origin_id,source,event_id,kind,received_at,
                available_at,payload,content_hash) VALUES(%s,%s,'fixture',%s,'quote',now(),now(),%s,%s)""",
                       (generation, self.origin, event, Jsonb(payload), digest))
            db.execute("""INSERT INTO ops.outbox (generation_id,origin_id,entity_type,entity_id,content_hash,
                payload,created_at) VALUES(%s,%s,'core.current_prices',%s,%s,%s,now())""",
                       (generation, self.origin, event, digest, Jsonb(payload)))

    def rotate(self, hours):
        switched = self.repo.switch_if_due(self.origin, now=self.started + timedelta(hours=hours))
        self.assertEqual(switched['status'], 'switched')
        self.generations.append(switched['generation_id'])
        return self.generations[-1]

    def catalog(self, generation):
        g = self.repo.generation(generation)
        bound = ManifestBinding(self.origin, generation, g['seal_hash'], g['seal_count'])
        reader_dsn = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external
                      else f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        manifests, cursor = [], None
        with connect(reader_dsn, readonly=True) as db:
            while True:
                page = read_page(db, bound, after=cursor, page_rows=1)
                manifests.extend(page.items)
                cursor = page.next_after
                if cursor is None: break
        return g, manifests

    def archive(self, generation):
        for _ in range(10):
            if self.worker.archive_cycle(generation)['status'] == 'archived':
                break
        g, manifests = self.catalog(generation)
        self.assertGreaterEqual(len(manifests), 2)
        pin = progress.SealedRawInventory(self.origin, generation, g['seal_hash'], g['seal_count'], len(manifests),
            sum(m['byte_count'] for m in manifests), 'generated-revision', self.reader,
            datetime.now(timezone.utc)+timedelta(minutes=5))
        versions = MappingProxyType({m['object_key']: self.transport.versions[m['object_key']]
                                     for m in manifests})
        progress.compile_inventory(self.journal, pin, ((m,versions[m['object_key']])
                                   for m in manifests), key=self.key)
        for i, m in enumerate(manifests):
            with self.journal() as db:
                rows, _ = self.repo._page(db, generation, m['coverage']['after'],
                                          replace(self.limits, max_rows=m['row_count']))
            progress.verify_chunk(self.journal,pin,i,m,versions[m['object_key']],rows,
                                  self.transport.read_version,key=self.key)
        self.assertFalse(progress.resume_status(self.journal,pin,key=self.key)['retirement_authorized'])
        self.assertNotIn(generation, self.transport.approved_by_generation)
        self.transport.approved_by_generation[generation] = versions
        return pin, manifests

    def finalize(self, generation, successor):
        # Fixture-only composition. Native generated function still requires its own current-tx proof.
        with self.journal() as db:
            before = db.execute('SELECT epoch,collector_session_id FROM ops.writer_state WHERE origin_id=%s',
                                (self.origin,)).fetchone()
        with CycleBudget(self.limits) as budget, self.repo.retirement(generation) as (db, g, manifests):
            self.assertTrue(self.origin.startswith('generated-shadow-'))
            self.assertEqual(g['origin_id'], self.origin)
            proof = self.worker.fresh_retirement_readback(db, g, manifests, budget)
            live = db.execute("""SELECT w.epoch FROM ops.writer_state w JOIN archive.generations s
                USING (origin_id,generation_id) WHERE w.origin_id=%s AND w.generation_id=%s
                AND s.slot<>%s AND s.state='collecting' AND s.started_at=%s
                AND w.collector_enabled AND w.collector_session_id=%s AND w.epoch=%s
                AND w.collector_lease_expires_at>clock_timestamp() FOR SHARE OF w,s""",
                (self.origin,successor,g['slot'],g['sealed_at'],self.session,before['epoch'])).fetchone()
            if not live or str(before['collector_session_id']) != self.session:
                raise LifecycleHold('opposite writer no longer owns its lease')
            budget.check()
            self.repo.retire_in_transaction(db,g,proof['manifest_digest'])
        return proof

    def capture_history(self, generation, tier):
        cursor, rows = None, []
        for _ in range(20):
            page = self.history.read_generation(generation, limit=2, after_event_id=cursor)
            self.assertEqual(page['provenance']['tier'], tier)
            rows.extend(page['rows'])
            cursor = page['next_cursor']
            if cursor is None:return encoded(rows)
        self.fail('bounded history cursor did not exhaust')

    def relation(self, generation):
        with self.journal() as db:
            return db.execute('SELECT to_regclass(%s) AS name',
                ('raw.events_g_'+generation.replace('-',''),)).fetchone()['name']

    def test_both_handoffs_fresh_authenticated_reads_and_archive_only_replay(self):
        for _ in range(4):self.write(self.a)
        first = self.rotate(73)
        for generation, successor in ((self.a,first),(first,None)):
            if successor is None:
                for _ in range(3):self.write(first)
                successor = self.rotate(146)
                self.assertNotEqual(successor,self.a)
            before = self.capture_history(generation, 'local_postgres')
            pin, manifests = self.archive(generation)
            with self.repo.reader_lease(generation, 'generated-live-reader'):
                with self.assertRaises(LifecycleHold):self.finalize(generation,successor)
            self.assertIsNotNone(self.relation(generation))
            self.transport.raw_reads.clear()
            self.transport.structured_reads.clear()
            # Raw proof and then exact structured proof must still read every revision after progress completed.
            self.transport.on_raw_read = lambda: self.write(successor)
            evidence = self.finalize(generation, successor)
            self.assertEqual(evidence['structured_count'], pin.sealed_rows)
            self.assertEqual(set(self.transport.raw_reads),
                             {(m['object_key'],self.transport.versions[m['object_key']]) for m in manifests})
            self.assertEqual(len(set(self.transport.structured_reads)), pin.sealed_rows)
            self.assertIsNone(self.relation(generation))
            self.assertEqual(self.capture_history(generation,'authenticated_archive'),before)
        self.write(successor)

    def test_cached_completion_cannot_cover_missing_version_altered_receipt_or_manual_off(self):
        for _ in range(4):self.write(self.a)
        b = self.rotate(73)
        _, manifests = self.archive(self.a)
        # Substitute a real second revision containing the *same* compressed bytes.
        # The content hash alone cannot distinguish the approved immutable version.
        raw_key = manifests[0]['object_key']
        approved_version = self.transport.versions[raw_key]
        substitute = str(uuid4())
        with self.admin(self.archive_db) as db:
            db.execute("""INSERT INTO archive.generated_raw_read_versions (object_key,version,body)
                SELECT object_key,%s,body FROM archive.generated_raw_read_versions
                WHERE object_key=%s AND version=%s""", (substitute,raw_key,approved_version))
        self.transport.versions[raw_key] = substitute
        try:
            with self.assertRaisesRegex(ArchiveIntegrityError, 'compiled raw inventory'):
                self.finalize(self.a,b)
            self.assertIsNotNone(self.relation(self.a))
        finally:
            self.transport.versions[raw_key] = approved_version
        # Changing a JSON number to a boolean retains Python equality but changes
        # canonical archive bytes. Exercise the actual stock finalizer, not a test-only comparator.
        with self.admin() as db:
            db.execute("""UPDATE raw.events SET payload=jsonb_set(payload,'{depth}','true')
                WHERE generation_id=%s AND event_id='quote-00000001'""", (self.a,))
        before_write = self.index
        self.transport.on_raw_read = lambda: self.write(b)
        with self.assertRaisesRegex(ArchiveIntegrityError, 'sealed local content'):
            self.finalize(self.a,b)
        self.assertEqual(self.index, before_write + 1)
        self.assertIsNotNone(self.relation(self.a))
        with self.admin() as db:
            db.execute("""UPDATE raw.events SET payload=jsonb_set(payload,'{depth}','1')
                WHERE generation_id=%s AND event_id='quote-00000001'""", (self.a,))
        key = next(key for key in self.transport.versions if key.startswith('fixture/'))
        version = self.transport.versions[key]
        with self.admin(self.archive_db) as db:
            changed = db.execute("""UPDATE archive.generated_raw_read_versions SET body=%s
                WHERE object_key=%s AND version=%s""",(b'{}',key,version))
            self.assertEqual(changed.rowcount, 1)
        with self.assertRaises(ArchiveIntegrityError):self.finalize(self.a,b)
        self.assertIsNotNone(self.relation(self.a))
        # Restore the structured fixture from the exact local envelope to isolate the independent OFF case.
        with self.journal() as db:
            originals = self.repo._pending(db,self.a,20,include_acknowledged=True,max_bytes=2**20)
        record = next(r for r in self.worker.structured_records(originals) if self.transport.structured_key(r)==key)
        with self.admin(self.archive_db) as db:
            db.execute('UPDATE archive.generated_raw_read_versions SET body=%s WHERE object_key=%s AND version=%s',
                       (encoded(record),key,version))
        self.transport.on_raw_read = lambda: self.repo.disable_collector(self.origin)
        with self.assertRaisesRegex(LifecycleHold,'opposite writer'):self.finalize(self.a,b)
        self.assertIsNotNone(self.relation(self.a))
        # New generated session only, no real operator action. Delete the exact version and never restore it.
        self.session = str(uuid4())
        self.set_owner(True)
        m = manifests[-1]
        with self.admin(self.archive_db) as db:
            db.execute('DELETE FROM archive.generated_raw_read_versions WHERE object_key=%s AND version=%s',
                       (m['object_key'],self.transport.versions[m['object_key']]))
            db.execute('INSERT INTO archive.generated_raw_read_versions VALUES(%s,%s,%s)',
                       (m['object_key'],str(uuid4()),b'replacement'))
        with self.assertRaises(ArchiveUnavailable):self.finalize(self.a,b)
        self.assertIsNotNone(self.relation(self.a))
        self.write(b)

    def test_129_authentic_manifests_hold_stock_finalization(self):
        # Seed small genuine objects to exercise the object count, without
        # requiring 64,500 raw rows to fill them. No certificate is fabricated.
        for _ in range(129): self.write(self.a)
        b = self.rotate(73)
        with self.journal() as db:
            rows, _ = self.repo._page(db, self.a, None, replace(self.limits, max_rows=129))
        self.assertEqual(len(rows), 129)
        after = None
        for i, row in enumerate(rows):
            blob, manifest = pack_chunk([row],origin_id=self.origin,generation_id=self.a,
                                        after=after,limits=self.limits)
            manifest['manifest_id'] = f'raw.events:{i:012d}'
            manifest['object_key'] = f"raw-v1/{sha256(self.origin.encode())}/{self.a}/{manifest['sha256']}.jsonl.gz"
            self.transport.put_if_absent(manifest['object_key'],blob,timeout_seconds=4)
            self.assertEqual(self.transport.read_authenticated(manifest['object_key'],
                max_bytes=manifest['byte_count'],timeout_seconds=4),blob)
            self.repo.record_manifest(self.a,manifest)
            after = manifest['coverage']['last']
        with self.assertRaisesRegex(ArchiveLimit, 'manifest catalog'):
            self.repo.manifests(self.a)
        with self.assertRaisesRegex(ArchiveLimit, 'manifest catalog'):
            self.repo.mark_verified(self.a)
        with self.assertRaisesRegex(LifecycleHold, 'not verified'):
            self.finalize(self.a,b)
        self.assertEqual(self.repo.generation(self.a)['state'], 'sealed')
        self.assertIsNotNone(self.relation(self.a))
        self.write(b)

    def test_generated_key_refused_by_hosted_candidate_before_transport(self):
        from postgres.versioned_storage_reader import PROJECT, BUCKET, ORIGIN
        receipt = PolicyReceipt(PROJECT,BUCKET,ORIGIN,self.a,'a'*64,True,str(uuid4()))
        digest = 'b'*64
        generated_key = f'raw-v1/{sha256(self.origin.encode())}/{self.a}/{digest}.jsonl.gz'
        from httpx import MockTransport

        async def attempt():
            reader = VersionedStorageReader(receipt,'unused','sb_publishable_fixture',
                enabled=True,mock_transport=MockTransport(lambda req: self.fail('network attempted')))
            async with reader:
                await reader.read(ObjectPin(generated_key,str(uuid4()),digest,20))

        with self.assertRaisesRegex(VersionedReadError, 'object_scope_mismatch'):
            asyncio.run(attempt())
