"""Distinguish a native ownership lock wait from late asyncio delivery."""
import asyncio
import json
from threading import Event
from time import sleep
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

import test_postgres_shared_read_connection as shared_fixture
from postgres.lifecycle import LifecycleRepository
from postgres.live_diagnostics import LiveDiagnostic
from postgres.live_supervisor import run_bounded
from postgres.ownership_probe import OwnershipProbe, submit_ownership


class NativeOwnershipLockVsLoop(unittest.TestCase):
    def test_writer_update_relation_lock_and_late_true_have_distinct_outcomes(self):
        fixture = shared_fixture.NativeSharedReader()
        cls = type(fixture)
        cls.setUpClass()
        self.addCleanup(cls.tearDownClass)
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        with fixture.seeded_writer() as (origin, _, session):
            self.exercise(fixture, origin, session)

    def exercise(self, fixture, origin, session):
        reader = fixture.reader
        repository = LifecycleRepository(lambda: reader.open(readonly=True))
        store = SimpleNamespace(settings=SimpleNamespace(
            environment='preprod', data_mode='pp_live', origin_id=origin))
        original_pid = fixture.backend_pid()
        sqlstates = []

        def owner():
            try:
                return repository.owns_collector(origin, session)
            except Exception as error:
                sqlstates.append(getattr(error, 'sqlstate', None))
                raise

        async def fail_closed():
            source = AsyncMock()
            disable = Mock(return_value={'collector_enabled': False})
            with self.assertLogs('postgres.ownership_probe', 'WARNING') as logs:
                with self.assertRaises(LiveDiagnostic) as error:
                    await run_bounded(store, None, asyncio.Event(), owner_check=owner,
                                      disable_collector=disable, max_seconds=4,
                                      coinbase=source, market=source, candles=source)
            source.assert_not_awaited()
            disable.assert_called_once_with()
            return error.exception.code, json.loads(logs.output[0].split('pp_ownership_check ', 1)[1])

        async def observe_relation_lock(observer):
            result = asyncio.create_task(fail_closed())
            lock = None
            while not result.done():
                with observer.transaction():
                    lock = observer.execute("""SELECT a.wait_event_type,a.wait_event
                        FROM pg_locks l JOIN pg_stat_activity a ON a.pid=l.pid
                        WHERE l.pid=%s AND l.locktype='relation' AND NOT l.granted
                        AND l.relation='ops.writer_state'::regclass""", (original_pid,)).fetchone()
                if lock:
                    break
                await asyncio.sleep(.01)
            outcome = await result
            self.assertIsNotNone(lock)
            # The generated CI migrator can see pg_locks even when activity
            # fields for the separate reader login are hidden.
            if lock['wait_event_type'] is not None:
                self.assertEqual((lock['wait_event_type'], lock['wait_event']), ('Lock', 'relation'))
            return outcome

        with fixture.admin() as writer, fixture.admin() as observer:
            with writer.transaction():
                writer.execute('UPDATE ops.writer_state SET updated_at=clock_timestamp() WHERE origin_id=%s',
                               (origin,))
                probe = OwnershipProbe()
                self.assertIs(asyncio.run(submit_ownership(owner, probe)), True)
                self.assertEqual(probe.attempts[0]['result'], 'true')
                self.assertEqual(fixture.backend_pid(), original_pid)

            with writer.transaction():
                writer.execute('LOCK TABLE ops.writer_state IN ACCESS EXCLUSIVE MODE')
                lock_code, lock_record = asyncio.run(observe_relation_lock(observer))

        self.assertEqual(lock_code, 'ownership.database_unavailable')
        self.assertEqual(sqlstates, ['55P03'])
        self.assertEqual(lock_record['attempts'][0]['result'], 'raised')
        self.assertIsNotNone(lock_record['attempts'][0]['native_ms'])
        self.assertGreater(lock_record['phase_ms']['query'], 0)
        self.assertNotEqual(fixture.backend_pid(), original_pid)

        completed = Event()
        wrap = asyncio.wrap_future

        def bridge(future, **kwargs):
            wrapped = wrap(future, **kwargs)

            def delay_after_native_completion(result):
                if result.result() is True:
                    completed.set()
                    sleep(2.10)

            wrapped.add_done_callback(delay_after_native_completion)
            return wrapped

        with patch('postgres.ownership_probe.asyncio.wrap_future', bridge):
            loop_code, loop_record = asyncio.run(fail_closed())
        self.assertTrue(completed.is_set())
        self.assertEqual(loop_code, 'ownership.timeout')
        self.assertEqual(loop_record['outcome'], 'async_deadline')
        attempt, = loop_record['attempts']
        self.assertEqual(attempt['result'], 'true')
        self.assertGreaterEqual(attempt['resume_ms'], 2000)
        self.assertEqual(sqlstates, ['55P03'])

        with fixture.admin() as observer:
            row = observer.execute('SELECT state FROM pg_stat_activity WHERE pid=%s',
                                   (fixture.backend_pid(),)).fetchone()
        self.assertEqual(row['state'], 'idle')
        self.assertTrue(reader._db.read_only)
