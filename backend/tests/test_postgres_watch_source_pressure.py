"""Native pre-write pressure at the real cap, using the normal fenced watch source loop."""
import asyncio
from datetime import datetime, timezone
import os
from pathlib import Path
import sys
import unittest
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import test_benchmark_watch as fixture
from postgres.cloud_origin_binding import DISPLAY_ORIGIN as ORIGIN
from postgres.config import Settings
from postgres.feed_controls import desired_feeds
from postgres.live_contract import coinbase_ticker
from postgres.live_diagnostics import LiveDiagnostic, diagnose
from postgres.live_ingest import _step
from postgres.outbox_packing import envelope
from postgres.store import PendingOutboxCapacity, StorageHold
from postgres.watch_connections import SessionBudget, WatchOperatorStore
from postgres.watch_sources import retryable_source, run_watch_sources


class WatchSourcePressure(unittest.TestCase):
    setup = fixture.BenchmarkLease.setup
    setUpClass = fixture.BenchmarkLease.__dict__['setUpClass']
    tearDownClass = fixture.BenchmarkLease.__dict__['tearDownClass']
    admin = fixture.BenchmarkLease.__dict__['admin']
    setUp = fixture.BenchmarkLease.setUp
    enable = fixture.BenchmarkLease.enable
    cleanup_origin = fixture.BenchmarkLease.cleanup_origin

    def setup_pressure(self):
        owner = self.enable()
        reader = os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else (
            f'host={self.socket} dbname=tradebot_pp user=tradebot_reader')
        store = WatchOperatorStore(Settings(data_mode='pp_live', origin_id=ORIGIN, dsn=self.app_dsn),
                                   SessionBudget(self.app_dsn, 'tradebot_app', 6),
                                   SessionBudget(reader, 'tradebot_reader', 1)).for_producer(owner)
        def cleanup():
            with self.admin() as db:
                for table in ('ops.outbox', 'ops.dedup', 'core.current_prices'):
                    db.execute('DELETE FROM '+table+' WHERE origin_id=%s AND generation_id=%s',(ORIGIN,self.anchor))
        self.addCleanup(cleanup)
        with self.admin() as db:
            self.assertIsNone(db.execute('SELECT FROM core.current_prices WHERE origin_id=%s AND source=%s AND symbol=%s',
                                         (ORIGIN,'coinbase','BTC-USD')).fetchone())
            db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at)
                SELECT %s,%s,'core.candles',n::text,lpad(to_hex(n),64,'0'),'{}',now() FROM generate_series(1,10000) n""",
                       (ORIGIN,self.anchor))
        return store

    def state(self):
        with self.admin() as db:
            return tuple(db.execute('SELECT count(*) AS n FROM '+table+' WHERE generation_id=%s'+condition,
                (self.anchor,)).fetchone()['n'] for table,condition in (
                    ('raw.events',''),('ops.outbox',''),('ops.outbox',' AND acknowledged_at IS NOT NULL')))

    def exercise(self, action):
        store = self.setup_pressure()
        starts, tags, reports = [], [], []

        async def run():
            stop = asyncio.Event()
            async def source(signal):
                at = datetime.now(timezone.utc).isoformat()
                tick = coinbase_ticker({'type':'ticker','product_id':'BTC-USD','price':'100.25',
                                        'trade_id':uuid4().hex,'time':at},at)
                starts.append(tick['event_id'])
                # The first failed write never returns an acknowledgement. Reconnect
                # creates an independent subsequent tick; the missing one stays missing.
                ack = await _step('coinbase_write',asyncio.to_thread(store.ingest,tick))
                tags.append(ack['event_id'])
                stop.set()

            async def after_pressure():
                while 'retrying' not in reports:
                    await asyncio.sleep(.002)
                self.assertEqual(self.state(),(0,10000,0))
                if action=='off':
                    self.repo.disable_collector(ORIGIN,watch_anchor=self.anchor)
                elif action in ('expiry','transfer'):
                    with self.admin() as db:
                        if action=='expiry':
                            db.execute("UPDATE ops.writer_state SET collector_lease_expires_at=now()-interval '1 second' WHERE origin_id=%s",(ORIGIN,))
                        else:
                            db.execute('UPDATE ops.writer_state SET collector_session_id=%s WHERE origin_id=%s',
                                       (str(uuid4()),ORIGIN))
                else:
                    # Model the worker's already-verified ACK of exactly one committed
                    # fixture row. Remote readback itself is tested by test_postgres_overcap_drain.
                    self.repo.acknowledge(self.anchor,[envelope(self.repo.outbox(self.anchor,1)[0])])
            async with asyncio.timeout(4):
                async with asyncio.TaskGroup() as group:
                    group.create_task(after_pressure())
                    supervisor = run_watch_sources(store,stop,{'coinbase_stream':('coinbase',source)},
                        effective=lambda _,name,state: reports.append(state),interval=.01,retry_min=.25)
                    if action=='drain':
                        await supervisor
                    else:
                        with self.assertRaisesRegex(LiveDiagnostic,'ownership.lease_lost'):
                            await supervisor

        asyncio.run(run())
        if action=='drain':
            self.assertEqual(len(starts),2)
            self.assertEqual(tags,[starts[1]])
            self.assertEqual(self.state(),(1,10001,1))
            self.assertEqual(reports[:2],['running','retrying'])
        else:
            self.assertEqual((len(starts),tags,self.state()),(1,[],(0,10000,0)))
            self.assertNotIn('paused',reports)
            self.assertTrue(all(desired_feeds(store).values()))  # Stored user preferences survived.

    def test_drain_reopens_same_fenced_source_for_new_receipts(self):
        self.exercise('drain')

    def test_explicit_off_ends_retry(self):
        self.exercise('off')
        self.assertTrue(self.watch.explicit_off())

    def test_expired_lease_ends_retry(self):
        self.exercise('expiry')

    def test_transferred_session_ends_retry(self):
        self.exercise('transfer')

    def test_only_precise_write_rejection_can_retry(self):
        pressure=PendingOutboxCapacity('fixture')
        for error in (pressure,diagnose('coinbase_write',pressure),ExceptionGroup('writers',[pressure,pressure])):
            self.assertTrue(retryable_source(error))
        for error in (StorageHold('pending outbox bound reached'), diagnose('coinbase_write',StorageHold('fixture')),
                      RuntimeError('unknown commit'),LiveDiagnostic('coinbase_write','timeout'),
                      diagnose('coinbase_stream',pressure), ExceptionGroup('mixed',[pressure,StorageHold('ownership')]),
                      ExceptionGroup('mixed',[pressure,LiveDiagnostic('coinbase_stream','http_4xx')])):
            self.assertFalse(retryable_source(error))
