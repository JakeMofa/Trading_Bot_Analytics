"""Default-executor OFF queueing is separate from the dedicated ownership lane.

Generated scheduling fixtures only: no PostgreSQL, live feeds, CPU-quota claim
or runtime repair. These prove a possible cleanup bottleneck, not the cause of
Benchmark .14's original ownership deadline.
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from threading import Event
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from postgres.live_diagnostics import LiveDiagnostic
from postgres.live_supervisor import run_bounded
from postgres.operator_session import OperatorSession


class ShutdownScheduling(unittest.IsolatedAsyncioTestCase):
    async def occupied_default_pool(self):
        loop = asyncio.get_running_loop()
        loop.set_default_executor(ThreadPoolExecutor(max_workers=1))
        entered, release = Event(), Event()
        def blocked():
            entered.set()
            if not release.wait(10):
                raise AssertionError('fixture cleanup did not release worker')
        work = loop.run_in_executor(None, blocked)
        for _ in range(1000):
            if entered.is_set():break
            await asyncio.sleep(.001)
        self.assertTrue(entered.is_set())
        return release, work

    async def test_false_owner_opens_no_source_but_off_waits_for_shared_default_worker(self):
        release, work = await self.occupied_default_pool()
        owner_ran, off_ran = Event(), Event()
        def owner():owner_ran.set();return False
        def durable_off():off_ran.set();return {'collector_enabled':False}
        async def source(*args, **kwargs):self.fail('false owner must not start a source')
        store = SimpleNamespace(settings=SimpleNamespace(environment='preprod',data_mode='pp_live',
                                   origin_id='pp-live-generated-off-scheduling'))
        task = asyncio.create_task(run_bounded(store,None,asyncio.Event(),owner_check=owner,
                                  disable_collector=durable_off,max_seconds=3,
                                  coinbase=source,market=source,candles=source))
        try:
            for _ in range(1000):
                if owner_ran.is_set():break
                await asyncio.sleep(.001)
            self.assertTrue(owner_ran.is_set())
            # shield prevents the observer from cancelling the real coordinator.
            with self.assertRaises(asyncio.TimeoutError):
                await asyncio.wait_for(asyncio.shield(task),.05)
            self.assertFalse(off_ran.is_set())
            self.assertFalse(task.done())
        finally:
            release.set()
            await work
            with self.assertRaises(LiveDiagnostic) as caught:await task
        self.assertEqual(caught.exception.code,'ownership.lease_lost')
        self.assertTrue(off_ran.is_set())

    async def test_session_failure_remains_running_until_queued_off_callback_finishes(self):
        release, work = await self.occupied_default_pool()
        failed, off_ran = Event(), Event()
        async def run(stop, max_seconds):
            failed.set()
            raise LiveDiagnostic('ownership','timeout')
        def durable_off():off_ran.set();return {'collector_enabled':False}
        session = OperatorSession(run,durable_off)
        await session.start(max_seconds=3)
        try:
            for _ in range(1000):
                if failed.is_set():break
                await asyncio.sleep(.001)
            self.assertTrue(failed.is_set())
            await asyncio.sleep(.05)
            status=session.state()
            self.assertEqual(status['failure_code'],'ownership.timeout')
            self.assertTrue(status['process_running'])
            self.assertFalse(off_ran.is_set())
        finally:
            release.set()
            await work
            await asyncio.wait_for(asyncio.shield(session._task),2)
        self.assertTrue(off_ran.is_set())
        self.assertFalse(session.state()['process_running'])
        self.assertEqual(session.state()['failure_code'],'ownership.timeout')


if __name__=='__main__':unittest.main()
