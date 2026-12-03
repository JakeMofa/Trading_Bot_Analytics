"""Disposable PG17: a full watch cannot accept/renew, but committed work can drain."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
from uuid import uuid4

import psycopg
from psycopg import sql

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import test_benchmark_watch as fixture
from postgres.archive_codec import ArchiveIntegrityError, encoded
from postgres.cloud_origin_binding import DISPLAY_ORIGIN as ORIGIN
from postgres.config import Settings
from postgres.lifecycle import LifecycleHold
from postgres.live_contract import coinbase_ticker
from postgres.pp_structured_drain import DrainLimits, drain_bounded
from postgres.rehearsal_profile import WATCH_LEASE_SECONDS
from postgres.store import StorageHold, Store


class OverCapDrain(unittest.TestCase):
    setup = fixture.BenchmarkLease.setup
    setUpClass = fixture.BenchmarkLease.__dict__['setUpClass']
    tearDownClass = fixture.BenchmarkLease.__dict__['tearDownClass']
    admin = fixture.BenchmarkLease.__dict__['admin']
    setUp = fixture.BenchmarkLease.setUp
    enable = fixture.BenchmarkLease.enable
    cleanup_origin = fixture.BenchmarkLease.cleanup_origin

    def test_verified_pages_clear_backlog_while_watch_admission_refuses(self):
        owner = self.enable()
        with self.admin() as db:
            db.execute("UPDATE archive.generations SET started_at=now()-interval '73 hours' WHERE generation_id=%s",
                       (self.anchor,))
        successor = self.repo.switch_if_due(ORIGIN, require_live_lease=True)['generation_id']
        self.generations.append(successor)

        # Use exact test-owned generations for setup/cleanup, including the
        # single live-path sample saved into the successor after recovery.
        receipt_table = sql.Identifier('archive', 'overcap_fixture_' + uuid4().hex)
        with self.admin() as db:
            self.assertIsNone(db.execute(
                "SELECT FROM core.current_prices WHERE origin_id=%s AND source='coinbase' AND symbol='BTC-USD'",
                (ORIGIN,)).fetchone())
            db.execute(sql.SQL('CREATE TABLE {} (id bigint PRIMARY KEY, envelope bytea NOT NULL)').format(receipt_table))
            db.execute(sql.SQL('GRANT SELECT ON {} TO tradebot_reader').format(receipt_table))

        def cleanup():
            with self.admin() as db:
                db.execute(sql.SQL('DROP TABLE {}').format(receipt_table))
                db.execute('DELETE FROM ops.outbox WHERE origin_id=%s AND generation_id=ANY(%s::text[])',
                           (ORIGIN, self.generations))
                db.execute('DELETE FROM ops.dedup WHERE origin_id=%s AND generation_id=%s', (ORIGIN,successor))
                db.execute('DELETE FROM core.current_prices WHERE origin_id=%s AND generation_id=%s', (ORIGIN,successor))
        self.addCleanup(cleanup)

        def insert(generation, start, stop):
            with self.admin() as db:
                db.execute("""INSERT INTO ops.outbox
                    (origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at)
                    SELECT %(origin)s,%(generation)s,'core.candles',
                        replace(jsonb_build_array(%(origin)s::text,'coinbase','BTC-USD',60,n)::text,', ', ','),
                        lpad(to_hex(n),64,'0'),jsonb_build_object(
                            'origin_id',%(origin)s::text,'source','coinbase','symbol','BTC-USD','time',n,
                            'granularity',60,'low','99','high','101','open','100','close','100','volume','1',
                            'first_seen','2026-12-02T00:00:00Z','payload','{}'::jsonb,
                            'content_hash',lpad(to_hex(n),64,'0')),now()
                    FROM generate_series(%(start)s::int,%(stop)s::int) n ORDER BY n""",
                           dict(origin=ORIGIN, generation=generation, start=start, stop=stop))

        insert(successor, 1, 1)  # This lower id still follows the sealed generation.
        insert(self.anchor, 2, 10027)
        reader = os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else (
            f'host={self.socket} dbname=tradebot_pp user=tradebot_reader')
        evidence = []
        fixture_case = self

        class Archive:
            # Separate committed write and fresh SELECT-only fixture login.
            corrupt = False

            def put_structured(self, records, *, timeout_seconds):
                with fixture_case.admin() as db:
                    db.cursor().executemany(sql.SQL('INSERT INTO {} VALUES(%s,%s) ON CONFLICT DO NOTHING').format(receipt_table),
                                            [(r['id'],encoded(r)) for r in records])

            def read_structured_authenticated(self, records, *, max_bytes, timeout_seconds):
                with psycopg.connect(reader) as db:
                    db.read_only = True
                    fixture_case.assertEqual(db.execute('SELECT current_user').fetchone()[0], 'tradebot_reader')
                    rows = db.execute(sql.SQL('SELECT envelope FROM {} WHERE id=ANY(%s) ORDER BY id').format(receipt_table),
                                      ([r['id'] for r in records],)).fetchall()
                values = [json.loads(bytes(row[0])) for row in rows]
                evidence.append([r['id'] for r in values])
                return values[:-1] if self.corrupt else values

        archive = Archive()
        def transport(generation, *, timeout_seconds):
            self.assertEqual(generation, self.anchor)
            return archive

        def drain_page():
            return drain_bounded(self.repo,transport,execute=True,origin_id=ORIGIN,
                                 limits=DrainLimits(max_cycles=1,max_cycle_rows=25))

        def pending():
            with self.admin() as db:
                return db.execute('SELECT count(*) n FROM ops.outbox WHERE origin_id=%s AND acknowledged_at IS NULL',
                                  (ORIGIN,)).fetchone()['n']

        stamp = datetime.now(timezone.utc).isoformat()
        quote = coinbase_ticker({'type':'ticker','product_id':'BTC-USD','time':stamp,
                                 'price':'100.25','trade_id':uuid4().hex}, stamp)
        store = Store(Settings(data_mode='pp_live',origin_id=ORIGIN,dsn=self.app_dsn),producer_session_id=owner)

        def guarded():
            for operation in (lambda: self.watch.admit(WATCH_LEASE_SECONDS), lambda: self.watch.renew(owner)):
                with self.assertRaisesRegex(LifecycleHold, 'reached its configured cap'):
                    operation()
            with self.assertRaisesRegex(StorageHold, 'pending outbox bound reached'):
                store.ingest(quote)

        self.assertEqual(pending(), 10027)
        guarded()
        archive.corrupt = True
        with self.assertRaisesRegex(ArchiveIntegrityError,'authenticated readback mismatch'):
            drain_page()
        self.assertEqual(pending(), 10027)
        guarded()

        archive.corrupt = False
        for expected in (10002,9977):
            result = drain_page()
            self.assertEqual((result['acknowledged'],result['cloud_operations']), (25,2))
            self.assertEqual(pending(), expected)
            if expected >= 10000:
                guarded()
        self.assertEqual(evidence[0], evidence[1])
        self.assertLess(max(evidence[1]), min(evidence[2]))
        self.assertEqual(self.watch.renew(owner)['generation_id'], successor)
        self.assertEqual(str(store.ingest(quote)['generation_id']), successor)
