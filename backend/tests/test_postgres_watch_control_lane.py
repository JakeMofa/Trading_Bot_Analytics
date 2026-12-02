"""A watch mutation retains its sole native ticket through physical completion."""
import asyncio
import inspect
import os
from concurrent.futures import ThreadPoolExecutor
import threading
import unittest
from unittest.mock import Mock, patch

import test_postgres_trial07_permit as fixture
import test_benchmark_watch as watch_fixture
from postgres.cloud_origin_binding import DISPLAY_ORIGIN
from postgres.lifecycle import LifecycleHold, LifecycleRepository
from postgres.connection import connect
from postgres.rehearsal_profile import WATCH_LEASE_SECONDS
from postgres.watch_connections import LocalAdmissionBusy, SessionBudget
from postgres.watch_control import ControlBusy, ControlLane


class ControlLaneTests(unittest.IsolatedAsyncioTestCase):
    setup = fixture.Trial07Permit
    setUpClass = setup.__dict__['setUpClass']
    tearDownClass = setup.__dict__['tearDownClass']
    admin = setup.__dict__['admin']

    async def asyncSetUp(self):
        self.lane = ControlLane()
        self.addCleanup(self.lane.close)
        self.budget = SessionBudget(self.lifecycle_dsn, 'tradebot_lifecycle', 1)

    async def wait_entered(self, event):
        async with asyncio.timeout(2):
            while not event.is_set():
                await asyncio.sleep(.002)

    async def test_cancelled_http_wait_keeps_single_native_ticket_and_physical_role_slot(self):
        entered, finish = threading.Event(), threading.Event()
        def transaction():
            with self.budget.open(readonly=False) as db:
                row = db.execute('SELECT session_user AS login').fetchone()
                entered.set()
                finish.wait(3)
                return row['login']
        caller = asyncio.create_task(self.lane.call('renew', transaction))
        try:
            await self.wait_entered(entered)
            caller.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await caller
            with self.assertRaises(ControlBusy):
                await self.lane.call('renew', self.fail)
            with self.assertRaises(LocalAdmissionBusy):
                self.budget.open(readonly=False, wait=0)
            self.lane.close()
            with self.assertRaises(ControlBusy):
                await self.lane.call('release', self.fail)
        finally:
            finish.set()
        async with asyncio.timeout(2):
            while self.lane.in_flight:
                await asyncio.sleep(.005)
        with self.budget.open(readonly=False, wait=0) as db:
            self.assertEqual(db.execute('SELECT session_user AS login').fetchone()['login'],
                             'tradebot_lifecycle')

    async def test_release_uses_its_own_lane_with_default_source_pool_saturated(self):
        loop = asyncio.get_running_loop()
        pool = ThreadPoolExecutor(max_workers=1)
        loop.set_default_executor(pool)
        blocked, finish = threading.Event(), threading.Event()
        def block():
            blocked.set()
            finish.wait(3)
        occupied = loop.run_in_executor(None, block)
        def read_off():
            with self.budget.open(readonly=True) as db:
                return db.execute("SELECT NOT EXISTS (SELECT 1 FROM ops.writer_state "
                                  "WHERE collector_enabled AND origin_id='pp-live-no-control-fixture') AS stopped").fetchone()['stopped']
        try:
            await self.wait_entered(blocked)
            self.assertIs(await asyncio.wait_for(self.lane.call('release', read_off), 2), True)
            self.assertFalse(occupied.done())
        finally:
            finish.set()
            await occupied

    async def test_only_one_priority_waiter_and_cancelled_arm_never_clears_stop_latch(self):
        entered, finish = threading.Event(), threading.Event()
        def arm():
            entered.set()
            finish.wait(3)
        arming = asyncio.create_task(self.lane.call('arm', arm))
        await self.wait_entered(entered)
        try:
            with self.lane.explicit_off():
                waiting = asyncio.create_task(self.lane.call('mark_off', lambda: True))
                await asyncio.sleep(.02)
                with self.assertRaises(ControlBusy):
                    await self.lane.call('release', self.fail)
                with self.assertRaises(ControlBusy):
                    self.lane.allow_start()
                with self.assertRaises(ControlBusy):
                    await self.lane.call('renew', self.fail)
                arming.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await arming
                finish.set()
                self.assertTrue(await waiting)
        finally:
            finish.set()
        with self.assertRaises(ControlBusy):
            self.lane.allow_start()
        await self.lane.call('arm', lambda: True)
        self.lane.allow_start()

    async def test_failed_sql_rolls_back_and_releases_physical_ticket_without_replay(self):
        from psycopg.errors import DivisionByZero
        calls = []
        def fail():
            with self.budget.open(readonly=False) as db:
                calls.append(db.info.backend_pid)
                db.execute('SELECT 1 / 0')
        with self.assertRaises(DivisionByZero):
            await self.lane.call('release', fail)
        self.assertEqual(len(calls), 1)
        with self.budget.open(readonly=True, wait=0) as db:
            self.assertNotEqual(db.info.backend_pid, calls[0])

    async def test_terminal_cleanup_waits_for_actual_close_and_never_admits_another_write(self):
        entered, finish = threading.Event(), threading.Event()
        observed = []
        def write():
            with self.budget.open(readonly=False):
                entered.set()
                finish.wait(3)
            observed.append('physical-close')
        write_task = asyncio.create_task(self.lane.call('renew', write))
        try:
            await self.wait_entered(entered)
            self.lane.begin_shutdown()
            cleanup = self.lane.close(lambda: observed.append('reader-cleanup'))
            self.assertFalse(cleanup.done())
            with self.assertRaises(ControlBusy):
                await self.lane.call('renew', self.fail)
        finally:
            finish.set()
        await write_task
        await asyncio.wrap_future(cleanup)
        self.assertEqual(observed, ['physical-close', 'reader-cleanup'])

    async def test_commit_error_closes_before_the_next_native_lifecycle_connection(self):
        from psycopg import OperationalError
        pids = []
        def lose_backend_before_commit():
            with self.budget.open(readonly=False) as db:
                pids.append(db.execute('SELECT pg_backend_pid() AS pid').fetchone()['pid'])
                with connect(self.lifecycle_dsn) as killer:
                    self.assertTrue(killer.execute('SELECT pg_terminate_backend(%s) AS killed',
                                                   (pids[-1],)).fetchone()['killed'])
        with self.assertRaises(OperationalError):
            await self.lane.call('release', lose_backend_before_commit)
        self.assertEqual(len(pids), 1)
        with self.budget.open(readonly=True, wait=0) as db:
            self.assertNotEqual(db.info.backend_pid, pids[0])

    async def test_failed_validation_close_holds_the_native_lifecycle_budget(self):
        from psycopg import Connection
        from postgres.connection import EnvironmentMismatch
        handles = []
        def broken_close(db):
            handles.append(db)
            raise RuntimeError('injected physical close failure')
        with patch('postgres.connection.validate_environment', side_effect=EnvironmentMismatch()), \
                patch.object(Connection, 'close', broken_close):
            with self.assertRaisesRegex(RuntimeError, 'physical close'):
                await self.lane.call('release', lambda: self.budget.open(readonly=False, wait=0))
        try:
            self.assertEqual(len(handles), 1)
            self.assertFalse(handles[0].closed)
            with self.assertRaises(LocalAdmissionBusy):
                await self.lane.call('release', lambda: self.budget.open(readonly=False, wait=0))
        finally:
            for db in handles:
                db.close()
        with self.budget.open(readonly=True, wait=0) as db:
            self.assertEqual(db.execute('SELECT session_user AS login').fetchone()['login'],
                             'tradebot_lifecycle')


class NativeWatchControl(unittest.TestCase):
    fixture = watch_fixture.BenchmarkLease
    setUpClass = fixture.__dict__['setUpClass']
    tearDownClass = fixture.__dict__['tearDownClass']
    admin = fixture.__dict__['admin']
    setUp = fixture.setUp
    cleanup_origin = fixture.cleanup_origin
    enable = fixture.enable

    def test_runtime_refuses_enable_after_durable_off_committed_since_admission(self):
        from postgres.operator_runtime import build_live_session

        async def race():
            observed = {}
            async def delayed_activation(_store, _client, _stop, **callbacks):
                # The non-mutating generation admission already succeeded. A
                # separately authenticated OFF commits before actual ON.
                self.watch.set_explicit_off(True)
                try:
                    enabled = callbacks['enable_collector']()
                    if inspect.isawaitable(enabled):
                        await enabled
                except LifecycleHold:
                    pass
                observed.update(self.repo.collector_state(DISPLAY_ORIGIN))
            with patch('postgres.operator_runtime.run_session', delayed_activation):
                session = build_live_session(self.repo, DISPLAY_ORIGIN, self.app_dsn,
                                             diagnostic_anchor=self.anchor, watch_store=Mock(),
                                             owner_reader=self.repo)
                self.addCleanup(session.watch_controls.close)
                await session.start(max_seconds=WATCH_LEASE_SECONDS)
                await asyncio.wait_for(asyncio.shield(session._task), 5)
                self.assertIs(observed['stored_enabled'], False)

        asyncio.run(race())

    def test_stale_release_does_not_report_successor_as_durably_off(self):
        old = self.enable()
        self.watch.release(old)
        current = self.enable()
        observed = self.watch.release(old)
        self.assertTrue(self.repo.owns_collector(DISPLAY_ORIGIN, current))
        self.assertIs(observed['collector_enabled'], True)


    def test_waiting_old_finalizer_cannot_disable_a_transferred_uuid(self):
        old = self.enable()
        lane = ControlLane()
        self.addCleanup(lane.close)
        occupied, finish = threading.Event(), threading.Event()
        def block():
            occupied.set()
            finish.wait(3)
        async def transfer():
            running = asyncio.create_task(lane.call('renew', block))
            try:
                async with asyncio.timeout(2):
                    while not occupied.is_set():
                        await asyncio.sleep(.002)
                finalizer = asyncio.create_task(lane.call('release', self.watch.release, old))
                await asyncio.sleep(.02)
                self.assertFalse(finalizer.done())
                self.watch.release(old)
                current = self.enable()
                finish.set()
                await running
                self.assertIs((await finalizer)['collector_enabled'], True)
                self.assertTrue(self.repo.owns_collector(DISPLAY_ORIGIN, current))
            finally:
                finish.set()

        asyncio.run(transfer())

    def test_authenticated_off_with_source_pool_blocked_and_transferred_native_writer(self):
        from fastapi.testclient import TestClient
        from postgres.operator_api import create_operator_app
        from postgres.operator_runtime import build_live_session

        active = self.enable()
        budget = SessionBudget(self.lifecycle_dsn, 'tradebot_lifecycle', 1)
        controls_repo = LifecycleRepository(lambda: budget.open(readonly=False, wait=0))
        reader = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else
                  f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        status_repo = LifecycleRepository(lambda: connect(reader, readonly=True))
        session = build_live_session(controls_repo, DISPLAY_ORIGIN, self.app_dsn,
                                     diagnostic_anchor=self.anchor, watch_store=Mock(),
                                     owner_reader=status_repo)
        token = 'generated-private-test-token-that-is-over-thirty-two-bytes'
        app = create_operator_app(controls_repo, origin_id=DISPLAY_ORIGIN, token=token,
                                  session=session, watch_anchor=self.anchor,
                                  status_repository=status_repo)
        entered, finish = threading.Event(), threading.Event()
        with TestClient(app) as client:
            def fill_default_pool():
                loop = asyncio.get_running_loop()
                loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
                def blocked():
                    entered.set()
                    finish.wait(6)
                loop.run_in_executor(None, blocked)
            client.portal.call(fill_default_pool)
            self.assertTrue(entered.wait(1))
            try:
                response = client.post('/collector/off')
                self.assertEqual(response.status_code, 401)
                self.assertTrue(self.repo.owns_collector(DISPLAY_ORIGIN, active))
                response = client.post('/collector/off', headers={'Authorization': 'Bearer ' + token})
                self.assertEqual(response.status_code, 200, response.text)
                self.assertFalse(response.json()['collector_enabled'])
                self.assertTrue(response.json()['watch_explicit_off'])
                self.assertFalse(self.repo.owns_collector(DISPLAY_ORIGIN, active))
            finally:
                finish.set()

    def test_http_disconnect_holds_native_off_and_rejects_duplicate_until_reconciled(self):
        import httpx
        from postgres.operator_api import create_operator_app
        from postgres.operator_runtime import build_live_session
        budget = SessionBudget(self.lifecycle_dsn, 'tradebot_lifecycle', 1)
        repo = LifecycleRepository(lambda: budget.open(readonly=False, wait=0))
        reader = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else
                  f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        status = LifecycleRepository(lambda: connect(reader, readonly=True))
        session = build_live_session(repo, DISPLAY_ORIGIN, self.app_dsn,
                                     diagnostic_anchor=self.anchor, watch_store=Mock(),
                                     owner_reader=status)
        self.addCleanup(session.watch_controls.close)
        secret = 'generated-local-control-disconnect-test-token'
        app = create_operator_app(repo, origin_id=DISPLAY_ORIGIN, token=secret, session=session,
                                  watch_anchor=self.anchor, status_repository=status)
        entered, finish = threading.Event(), threading.Event()
        original = repo._checkpoint
        writes = []
        def checkpoint(db, generation, consumer, cursor):
            writes.append(cursor)
            entered.set()
            finish.wait(3)
            return original(db, generation, consumer, cursor)

        async def disconnect():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url='http://test', headers={
                                             'Authorization': 'Bearer ' + secret}) as client:
                with patch.object(repo, '_checkpoint', side_effect=checkpoint):
                    request = asyncio.create_task(client.post('/collector/off'))
                    try:
                        async with asyncio.timeout(2):
                            while not entered.is_set():
                                await asyncio.sleep(.002)
                        request.cancel()
                        with self.assertRaises(asyncio.CancelledError):
                            await request
                        self.assertTrue(session.watch_controls.in_flight)
                        with self.assertRaises(LocalAdmissionBusy):
                            budget.open(readonly=False, wait=0)
                        self.assertEqual((await client.post('/collector/off')).status_code, 503)
                        self.assertEqual((await client.post('/collector/watch/arm')).status_code, 503)
                        self.assertEqual((await client.post('/collector/watch/renew')).status_code, 409)
                        self.assertEqual(len(writes), 1)
                    finally:
                        finish.set()
                    async with asyncio.timeout(2):
                        while session.watch_controls.in_flight:
                            await asyncio.sleep(.002)
                # The late checkpoint alone must not be treated as confirmed
                # completion of the interrupted authenticated OFF request.
                self.assertEqual((await client.post('/collector/watch/arm')).status_code, 503)
                self.assertTrue((await client.get('/collector/status')).json()['watch_explicit_off'])
                self.assertEqual((await client.post('/collector/off')).status_code, 200)
                self.assertEqual((await client.post('/collector/watch/arm')).status_code, 200)

        asyncio.run(disconnect())

    def test_cancelled_enable_committed_by_pg_releases_exact_uuid_inside_native_ticket(self):
        from postgres.operator_runtime import build_live_session
        committed, finish = threading.Event(), threading.Event()
        original = self.repo.enable_collector
        observed = {}
        def slow_return(*args, **kwargs):
            result = original(*args, **kwargs)
            committed.set()
            finish.wait(3)
            return result

        async def cancel_after_commit(_store, _client, _stop, **callbacks):
            # Hold the enclosing session (and its finalizer) open until the
            # native ticket has returned. Only native cleanup can clear ON here.
            task = asyncio.create_task(callbacks['enable_collector']())
            try:
                async with asyncio.timeout(2):
                    while not committed.is_set():
                        await asyncio.sleep(.002)
                observed['before'] = self.repo.collector_state(DISPLAY_ORIGIN)['stored_enabled']
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
                self.assertTrue(session.watch_controls.in_flight)
            finally:
                finish.set()
            async with asyncio.timeout(2):
                while session.watch_controls.in_flight:
                    await asyncio.sleep(.002)
            observed['after'] = self.repo.collector_state(DISPLAY_ORIGIN)['stored_enabled']

        session = build_live_session(self.repo, DISPLAY_ORIGIN, self.app_dsn,
                                     diagnostic_anchor=self.anchor, watch_store=Mock(),
                                     owner_reader=self.repo)
        self.addCleanup(session.watch_controls.close)
        async def exercise():
            with patch.object(self.repo, 'enable_collector', side_effect=slow_return), \
                    patch('postgres.operator_runtime.run_session', cancel_after_commit):
                await session.start(max_seconds=WATCH_LEASE_SECONDS)
                await asyncio.wait_for(session._task, 5)
        asyncio.run(exercise())
        self.assertEqual(observed, {'before': True, 'after': False})

    def test_authenticated_off_fences_real_writer_before_waiting_for_stuck_source(self):
        import httpx
        from postgres.operator_api import create_operator_app
        from postgres.operator_runtime import build_live_session
        budget = SessionBudget(self.lifecycle_dsn, 'tradebot_lifecycle', 1)
        repo = LifecycleRepository(lambda: budget.open(readonly=False, wait=0))
        reader = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else
                  f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        status = LifecycleRepository(lambda: connect(reader, readonly=True))
        session = build_live_session(repo, DISPLAY_ORIGIN, self.app_dsn, diagnostic_anchor=self.anchor,
                                     watch_store=Mock(), owner_reader=status)
        self.addCleanup(session.watch_controls.close)
        token = 'generated-local-control-stuck-source-test-token'
        app = create_operator_app(repo, origin_id=DISPLAY_ORIGIN, token=token, session=session,
                                  watch_anchor=self.anchor, status_repository=status)
        async def exercise():
            started, allow_exit = asyncio.Event(), asyncio.Event()
            async def stuck_source(_store, _client, _stop, **callbacks):
                await callbacks['enable_collector']()
                started.set()
                while not allow_exit.is_set():
                    try:
                        await allow_exit.wait()
                    except asyncio.CancelledError:
                        continue
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                         base_url='http://test', headers={
                                             'Authorization': 'Bearer ' + token}) as client:
                with patch('postgres.operator_runtime.run_session', stuck_source):
                    self.assertEqual((await client.post('/collector/on', params={
                        'max_seconds': WATCH_LEASE_SECONDS})).status_code, 202)
                    await asyncio.wait_for(started.wait(), 2)
                    self.assertTrue(self.repo.owns_collector(DISPLAY_ORIGIN, session.current_session_id))
                    try:
                        response = await client.post('/collector/off')
                        durable = status.collector_state(DISPLAY_ORIGIN, watch_anchor=self.anchor)
                        self.assertEqual((response.status_code, durable['stored_enabled'],
                                          durable['watch_explicit_off']), (200, False, True))
                        self.assertTrue(response.json()['process_running'])
                        self.assertFalse(response.json()['collector_enabled'])
                    finally:
                        allow_exit.set()
                        await asyncio.wait_for(session._task, 2)

        asyncio.run(exercise())

    def test_watch_startup_pre_and_post_ownership_use_dedicated_reader_with_full_source_pool(self):
        from postgres.collector_session import run_session
        from postgres.operator_runtime import build_live_session
        read = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else
                f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        reader = LifecycleRepository(lambda: connect(read, readonly=True))
        session = build_live_session(self.repo, DISPLAY_ORIGIN, self.app_dsn, diagnostic_anchor=self.anchor,
                                     watch_store=Mock(), owner_reader=reader)
        self.addCleanup(session.watch_controls.close)
        entered, finish = threading.Event(), threading.Event()
        observed = []
        async def supervise(*args, **kwargs):
            observed.append(reader.owns_collector(DISPLAY_ORIGIN, session.current_session_id))
        async def exercise():
            loop = asyncio.get_running_loop()
            loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
            def occupy():
                entered.set()
                finish.wait(4)
            occupied = loop.run_in_executor(None, occupy)
            try:
                async with asyncio.timeout(2):
                    while not entered.is_set():
                        await asyncio.sleep(.002)
                with patch('postgres.operator_runtime.run_session',
                           new=lambda *a, **kw: run_session(*a, **kw, supervisor=supervise)):
                    await session.start(max_seconds=WATCH_LEASE_SECONDS)
                    await asyncio.wait_for(asyncio.shield(session._task), 2)
                self.assertFalse(occupied.done())
            finally:
                finish.set()
                await occupied
        asyncio.run(exercise())
        self.assertEqual(observed, [True])
        self.assertFalse(self.repo.collector_state(DISPLAY_ORIGIN)['stored_enabled'])

    def test_late_true_from_real_startup_status_does_not_enable_or_start_any_source(self):
        from postgres.operator_runtime import build_live_session
        import time
        read = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external else
                f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')
        reader = LifecycleRepository(lambda: connect(read, readonly=True))
        original = reader.collector_state
        returned = threading.Event()
        def late_read(origin):
            durable = original(origin)
            time.sleep(2.2)
            returned.set()
            return durable
        session = build_live_session(self.repo, DISPLAY_ORIGIN, self.app_dsn, diagnostic_anchor=self.anchor,
                                     watch_store=Mock(), owner_reader=reader)
        self.addCleanup(session.watch_controls.close)
        async def exercise():
            with patch.object(reader, 'collector_state', side_effect=late_read), \
                    patch.object(self.repo, 'enable_collector', wraps=self.repo.enable_collector) as enable:
                await session.start(max_seconds=WATCH_LEASE_SECONDS)
                await asyncio.wait_for(asyncio.shield(session._task), 4)
                enable.assert_not_called()
                self.assertEqual(session.state()['failure_code'], 'ownership.timeout')
                async with asyncio.timeout(1):
                    while not returned.is_set():
                        await asyncio.sleep(.01)
        asyncio.run(exercise())
        self.assertFalse(self.repo.collector_state(DISPLAY_ORIGIN)['stored_enabled'])
