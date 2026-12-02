"""Effective-status outages never authorize a feed or terminate healthy readers."""
import asyncio
from pathlib import Path
import sys
from threading import Event
import unittest
from unittest.mock import Mock, patch

from psycopg import OperationalError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from postgres.config import Settings
from postgres.live_diagnostics import LiveDiagnostic
from postgres.live_state import LiveState
from postgres.watch_sources import run_watch_sources
from postgres.watch_status_reporter import EffectiveStatusReporter


class EffectiveStatusFailureScope(unittest.IsolatedAsyncioTestCase):
    async def test_retry_status_failure_keeps_ticks_running_and_still_enforces_a_pause(self):
        clock = asyncio.get_running_loop()
        failed, resumed, healthy_tick = asyncio.Event(), asyncio.Event(), asyncio.Event()
        paused, stop = asyncio.Event(), asyncio.Event()
        enabled = dict.fromkeys(('polymarket', 'coinbase', 'robinhood'), True)
        attempts = []

        async def book(signal):
            await failed.wait()
            healthy_tick.set()
            await signal.wait()
            paused.set()

        async def candles(_):
            raise LiveDiagnostic('coinbase_candles', 'transport')

        def effective(_, component, state):
            if (component, state) == ('coinbase_candles', 'retrying'):
                attempts.append(state)
                if len(attempts) == 1:
                    clock.call_soon_threadsafe(failed.set)
                    raise OperationalError('fixture private vendor message')
                clock.call_soon_threadsafe(resumed.set)

        feeds = {'polymarket': ('polymarket', book), 'coinbase_candles': ('coinbase', candles)}
        with self.assertLogs('postgres.watch_status_reporter', 'WARNING') as logs:
            task = asyncio.create_task(run_watch_sources(
                None, stop, feeds, lambda _: enabled.copy(), effective, interval=.01, retry_min=.05))
            try:
                async with asyncio.timeout(3):
                    await healthy_tick.wait()
                    enabled['polymarket'] = False
                    await paused.wait()
                    await resumed.wait()
                self.assertFalse(task.done())
                self.assertFalse(stop.is_set())
            finally:
                stop.set()
                await asyncio.wait_for(task, 3)
        self.assertIn('OperationalError', logs.output[0])
        self.assertNotIn('private vendor message', logs.output[0])

    async def test_delayed_write_cannot_overwrite_newer_state_and_queue_is_bounded(self):
        loop = asyncio.get_running_loop()
        entered, finished, release = asyncio.Event(), asyncio.Event(), Event()
        commits = []

        def write(_, component, state):
            if state == 'running':
                loop.call_soon_threadsafe(entered.set)
                if not release.wait(3):
                    raise AssertionError('test did not release native writer')
            commits.append((component, state))
            if state == 'paused':
                loop.call_soon_threadsafe(finished.set)

        reporter = EffectiveStatusReporter(None, write, retry_min=.01)
        with patch('postgres.watch_status_reporter.metrics.pending_effective') as pending:
            task = asyncio.create_task(reporter.run())
            try:
                reporter.set('polymarket', 'running')
                await asyncio.wait_for(entered.wait(), 3)
                for _ in range(100):
                    reporter.set('polymarket', 'retrying')
                reporter.set('polymarket', 'paused')
                self.assertEqual(reporter.pending, {'polymarket':'paused'})
                release.set()
                await asyncio.wait_for(finished.wait(), 3)
                async with asyncio.timeout(3):
                    while reporter.pending:
                        await asyncio.sleep(0)
                self.assertEqual(commits, [('polymarket','running'), ('polymarket','paused')])
                self.assertTrue(pending.called)
            finally:
                release.set()
                task.cancel()
                await asyncio.gather(task, return_exceptions=True)

    async def test_unreadable_desired_preferences_still_prevent_any_feed_start(self):
        start = Mock()
        desired = Mock(side_effect=OperationalError('fixture desired read failed'))
        with self.assertRaises(OperationalError):
            await run_watch_sources(None, asyncio.Event(), {'book':('polymarket',start)}, desired, Mock())
        start.assert_not_called()

    def test_only_active_session_marks_a_durable_state_as_unconfirmed(self):
        state = LiveState(Settings(data_mode='pp_live', origin_id='pp-live-pp-benchmark-watch'))
        state.feed_controls = {
            feed:{'enabled':True, 'revision':0, 'components':{feed:'running'}}
            for feed in ('coinbase','polymarket','robinhood')
        }
        state.health_session = 'new'
        state.source_health = {'session':'old','unconfirmed_components':['polymarket']}
        self.assertEqual(state.snapshot()['feed_controls']['polymarket']['components']['polymarket'], 'running')
        state.source_health['session'] = 'new'
        actual = state.snapshot()['feed_controls']
        self.assertEqual(actual['polymarket']['components']['polymarket'], 'unconfirmed')
        self.assertTrue(actual['polymarket']['enabled'])
        self.assertEqual(actual['coinbase']['components']['coinbase'], 'running')
        self.assertEqual(state.feed_controls['polymarket']['components']['polymarket'], 'running')
