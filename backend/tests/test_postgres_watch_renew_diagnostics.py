"""Sanitized renewal refusals, with real PG17 and the authenticated operator route."""
import asyncio
from contextlib import contextmanager
from threading import Event
import time
import unittest
import uuid
from unittest.mock import Mock,patch

import httpx
from psycopg import errors
import test_benchmark_watch as base
from postgres.cloud_origin_binding import DISPLAY_ORIGIN
from postgres.operator_api import create_operator_app
from postgres.operator_runtime import build_live_session
from postgres.rehearsal_profile import WATCH_LEASE_SECONDS
from postgres.watch_connections import LocalAdmissionBusy
from postgres.watch_control import ControlBusy
from postgres.watch_renew_diagnostics import Attempt

LOGGER='postgres.watch_renew_diagnostics'


class Native(unittest.TestCase):
    setup=base.BenchmarkLease.setup
    setUpClass=base.BenchmarkLease.__dict__['setUpClass']
    tearDownClass=base.BenchmarkLease.__dict__['tearDownClass']
    admin=base.BenchmarkLease.__dict__['admin']
    cleanup_origin=base.BenchmarkLease.cleanup_origin
    enable=base.BenchmarkLease.enable

    def setUp(self):
        base.BenchmarkLease.setUp(self)
        self.session=build_live_session(self.repo,DISPLAY_ORIGIN,self.app_dsn,diagnostic_anchor=self.anchor,
                                        watch_store=Mock(),owner_reader=self.repo)
        self.addCleanup(self.session.watch_controls.close)
        self.token='disposable-fixture-only-operator-token-NOT-LOGGABLE'
        self.app=create_operator_app(self.repo,origin_id=DISPLAY_ORIGIN,token=self.token,
                                     session=self.session,watch_anchor=self.anchor)
        self.owner=self.enable();self.session.current_session_id=self.owner

    async def post(self,auth=True):
        headers={'Authorization':'Bearer '+(self.token if auth else 'bad-secret')}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),
                                     base_url='http://fixture',headers=headers) as client:
            return await client.post('/collector/watch/renew')

    async def refuse(self,phase,reason):
        with self.assertLogs(LOGGER,'WARNING') as cap:
            result=await self.post()
        self.assertEqual(result.status_code,409)
        self.assertEqual(result.json(),{'detail':'Benchmark collector lease could not renew'})
        self.assertEqual(len(cap.records),1)
        self.assertRegex(cap.records[0].getMessage(),fr'^pp_watch_renew_refused phase={phase} reason={reason} elapsed_ms=[0-9]{{1,5}}$')
        self.assertIsNone(cap.records[0].exc_info)

    def test_missing_session_wrong_uuid_expiry_explicit_off_cap_and_disk(self):
        async def run():
            self.session.current_session_id=None
            await self.refuse('operator','no_session')
            self.session.current_session_id=str(uuid.uuid4())
            await self.refuse('guarded_update','update_predicates_unmatched')
            self.session.current_session_id=self.owner
            self.sample.return_value={'space_hold':'pp_filesystem_sample_unavailable'}
            await self.refuse('disk','filesystem_sample_unavailable')
            self.sample.return_value={'space_hold':'pp_filesystem_reserve'}
            await self.refuse('disk','filesystem_reserve')
            self.sample.return_value={'space_hold':None}
            with patch.object(self.repo,'pending_outbox_limit',9000):
                await self.refuse('pending','pending_cap_changed')
            self.watch.set_explicit_off(True)
            await self.refuse('off_marker','explicit_off')
            self.watch.set_explicit_off(False)
            with self.assertNoLogs(LOGGER,'WARNING'):
                self.assertEqual((await self.post()).status_code,200)
                self.assertEqual((await self.post(False)).status_code,401)
            with self.admin() as db:
                db.execute("UPDATE ops.writer_state SET collector_lease_expires_at=clock_timestamp() WHERE origin_id=%s",(DISPLAY_ORIGIN,))
            await self.refuse('guarded_update','update_predicates_unmatched')
        asyncio.run(run())

    def test_real_pending_cap_with_ten_thousand_fixture_rows(self):
        with self.admin() as db:
            db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at)
                          SELECT %s,%s,'fixture',i::text,repeat('a',64),'{}',clock_timestamp()
                          FROM generate_series(1,10000) i""",(DISPLAY_ORIGIN,self.anchor))
        try:asyncio.run(self.refuse('pending','pending_cap_reached'))
        finally:
            with self.admin() as db:db.execute("DELETE FROM ops.outbox WHERE origin_id=%s",(DISPLAY_ORIGIN,))

    def test_native_pg_lock_timeout_and_control_lane_occupancy_have_distinct_phases(self):
        original=self.repo.collector_state(DISPLAY_ORIGIN)['collector_lease_expires_at']
        with self.admin() as db:
            with db.transaction():
                db.execute("SELECT FROM ops.writer_state WHERE origin_id=%s FOR UPDATE",(DISPLAY_ORIGIN,))
                asyncio.run(self.refuse('writer_lock','db_lock_unavailable'))
        self.assertEqual(self.repo.collector_state(DISPLAY_ORIGIN)['collector_lease_expires_at'],original)
        async def run():
            started,release=Event(),Event()
            def block():
                started.set();release.wait(2)
            task=asyncio.create_task(self.session.watch_controls.call('release',block))
            try:
                self.assertTrue(await asyncio.to_thread(started.wait,1))
                await self.refuse('control','lane_occupied')
            finally:
                release.set();await task
        asyncio.run(run())

    def test_caller_deadline_before_native_commit_does_not_assert_rollback(self):
        before=self.repo.collector_state(DISPLAY_ORIGIN)['collector_lease_expires_at']
        real=self.repo.transaction
        allow_commit=Event()
        @contextmanager
        def delayed():
            with real() as db:
                yield db
                self.assertTrue(allow_commit.wait(2))
        async def run():
            with patch.object(self.repo,'transaction',delayed):
                ctx=self.session.watch_controls._deadline
                token=ctx.set(time.monotonic()+.15)
                try:
                    await self.refuse('transaction_exit','timeout_unconfirmed')
                finally:
                    ctx.reset(token);allow_commit.set()
                for _ in range(100):
                    if not self.session.watch_controls.in_flight:break
                    await asyncio.sleep(.01)
                self.assertFalse(self.session.watch_controls.in_flight)
        asyncio.run(run())
        after=self.repo.collector_state(DISPLAY_ORIGIN)['collector_lease_expires_at']
        self.assertGreater(after,before)
        self.assertTrue(self.repo.owns_collector(DISPLAY_ORIGIN,self.owner))


class Privacy(unittest.TestCase):
    def test_type_and_sqlstate_allowlists_never_emit_exception_payload_or_unknown_label(self):
        secret='sensitive fixture DSN/token/server-text'
        for error,expected in ((errors.QueryCanceled(secret),'db_query_cancelled'),
                               (errors.InsufficientPrivilege(secret),'db_privilege'),
                               (LocalAdmissionBusy(secret),'local_slot_unavailable'),
                               (ControlBusy(secret,renew_reason=secret),'unknown'),
                               (ValueError(secret),'unknown')):
            attempt=Attempt();attempt.mark(secret)
            with self.assertLogs(LOGGER,'WARNING') as cap:attempt.report(error)
            text=cap.records[0].getMessage()
            self.assertIn('reason='+expected+' ',text);self.assertNotIn(secret,text)
            self.assertIsNone(cap.records[0].exc_info)


if __name__=='__main__':unittest.main()
