"""Characterize how a failed feed-status write currently affects healthy readers."""
import asyncio
from pathlib import Path
import sys
import unittest

from psycopg import OperationalError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from postgres.live_diagnostics import LiveDiagnostic
from postgres.watch_sources import run_watch_sources


class EffectiveStatusFailureScope(unittest.IsolatedAsyncioTestCase):
    async def test_failed_candle_retry_status_drains_healthy_polymarket_and_coinbase_ticks(self):
        stop = asyncio.Event()
        healthy = {name: asyncio.Event() for name in ('polymarket', 'coinbase_stream')}
        drained = set()
        reported = []
        reporting_failure = OperationalError('fixture effective-status write failed')

        async def reader(name, component_stop):
            healthy[name].set()
            await component_stop.wait()
            drained.add(name)

        async def unavailable_provider(_):
            await asyncio.gather(*(started.wait() for started in healthy.values()))
            raise LiveDiagnostic('coinbase_candles', 'transport')

        def effective(_, component, state):
            reported.append((component, state))
            if (component, state) == ('coinbase_candles', 'retrying'):
                raise reporting_failure

        feeds = {
            'polymarket': ('polymarket', lambda signal: reader('polymarket', signal)),
            'coinbase_stream': ('coinbase', lambda signal: reader('coinbase_stream', signal)),
            'coinbase_candles': ('coinbase', unavailable_provider),
        }
        enabled = dict.fromkeys(('polymarket', 'coinbase', 'robinhood'), True)
        with self.assertRaises(OperationalError) as error:
            await asyncio.wait_for(
                run_watch_sources(None, stop, feeds, lambda _: enabled, effective, interval=.01),
                timeout=3,
            )

        self.assertIs(error.exception, reporting_failure)
        self.assertIn(('coinbase_candles', 'retrying'), reported)
        self.assertEqual(drained, {'polymarket', 'coinbase_stream'})
        self.assertFalse(stop.is_set())
