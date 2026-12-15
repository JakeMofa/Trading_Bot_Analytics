"""Native regression: admission waiters must not pin the renewable writer row."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from datetime import datetime, timezone
import unittest
import uuid

import test_benchmark_watch as base
from postgres.cloud_origin_binding import DISPLAY_ORIGIN
from postgres.config import Settings
from postgres.connection import connect
from postgres.domain import digest
from postgres.lifecycle import LifecycleRepository
from postgres.live_contract import coinbase_ticker
from postgres.store import Store, StorageHold
from postgres.watch_lease import WatchLease


class Native(unittest.TestCase):
    setUpClass=base.BenchmarkLease.__dict__['setUpClass']
    tearDownClass=base.BenchmarkLease.__dict__['tearDownClass']
    setup=base.BenchmarkLease.setup
    admin=base.BenchmarkLease.__dict__['admin']
    cleanup_origin=base.BenchmarkLease.cleanup_origin
    enable=base.BenchmarkLease.enable
    setUp=base.BenchmarkLease.setUp

    def queued(self, release_owner):
        owner=self.enable()
        def cleanup():
            with self.admin() as db:
                for table in ('ops.outbox','core.current_prices','ops.worker_checkpoints','ops.dedup'):
                    db.execute('DELETE FROM '+table+' WHERE origin_id=%s',(DISPLAY_ORIGIN,))
        self.addCleanup(cleanup)
        settings=Settings(data_mode='pp_live',origin_id=DISPLAY_ORIGIN,dsn=self.app_dsn)
        ready=[Event(),Event()]
        def producer(index):
            store=Store(settings,producer_session_id=owner)
            original=store._admission_lock
            def waiting(db):
                ready[index].set()
                return original(db)
            store._admission_lock=waiting
            at=datetime.now(timezone.utc).isoformat()
            event=coinbase_ticker(dict(type='ticker',product_id='BTC-USD',time=at,
                price='100000.25',trade_id=uuid.uuid4().hex),at)
            return store.ingest(event)
        def short():
            db=connect(self.lifecycle_dsn)
            db.execute("SET lock_timeout='200ms'");db.commit()
            return db
        renewal=WatchLease(LifecycleRepository(short),self.anchor)
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.admin() as hold,hold.transaction():
                hold.execute('SELECT pg_advisory_xact_lock(%s)',
                    (int(digest(['outbox-admission',DISPLAY_ORIGIN])[:15],16),))
                futures=[pool.submit(producer,i) for i in range(2)]
                self.assertTrue(all(e.wait(2) for e in ready))
                # Both real producer transactions are queued behind admission.
                # Renewal can take its existing exclusive row lock promptly.
                renewed=renewal.renew(owner)
                self.assertEqual(renewed['generation_id'],self.anchor)
                if release_owner:
                    self.assertFalse(self.watch.release(owner)['collector_enabled'])
                # The holder context releases admission even if an assertion fails.
            for future in futures:
                if release_owner:
                    with self.assertRaises(StorageHold):future.result(3)
                else:
                    self.assertEqual(str(future.result(3)['generation_id']),self.anchor)
        with self.admin() as db:
            count=db.execute('SELECT count(*) AS n FROM raw.events WHERE origin_id=%s',
                (DISPLAY_ORIGIN,)).fetchone()['n']
        self.assertEqual(count,0 if release_owner else 2)

    def test_renewal_does_not_wait_for_queued_source_admission(self):
        self.queued(False)

    def test_off_fences_queued_sources_before_they_get_writer_lock(self):
        self.queued(True)
