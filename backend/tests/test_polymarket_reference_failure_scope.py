"""Offline task-group test for a BRTI write failure on a healthy book connection."""
import asyncio
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import AsyncMock, Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from postgres.config import Settings
from postgres.live_contract import polymarket_market
from postgres.quote_session import run


class ReferenceWriterFailureScope(unittest.IsolatedAsyncioTestCase):
    async def test_reference_integrity_failure_cancels_a_subscribed_book_after_a_saved_quote(self):
        now = datetime(2026, 11, 28, 14, 30, 1, tzinfo=timezone.utc)
        opening = now.replace(second=0)
        market = polymarket_market({
            'id': 'fixture', 'slug': 'fixture', 'status': 'open', 'assetPriceTerms': {
                'asset': {'symbol': 'btc'}, 'marketType': 'ASSET_PRICE_MARKET_TYPE_UP_DOWN',
                'horizon': '15m', 'windowStart': opening.isoformat(),
                'windowEnd': (opening + timedelta(minutes=15)).isoformat(), 'priceToBeat': '60000',
            },
        }, now.isoformat())
        reference = {'kind':'price', 'event_id':'fixture-reference', 'price':'60001.23',
                     'source_time':now.isoformat(), 'received_at':now.isoformat()}
        subscribed = asyncio.Event()
        saved_book = asyncio.Event()
        stop = asyncio.Event()
        reference_failure = ValueError('fixture reference identity conflict')
        close_reasons = []
        saved = []

        class Socket:
            delivered = False

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, *_):
                close_reasons.append(exc_type)

            async def send(self, message):
                if json.loads(message)['subscribe']['marketSlugs'] == ['fixture']:
                    subscribed.set()

            async def recv(self):
                await subscribed.wait()
                if self.delivered:
                    await stop.wait()
                self.delivered = True
                return json.dumps({'marketData': {'marketSlug':'fixture', 'transactTime':now.isoformat(),
                                                  'bids':[{'px':{'value':'0.45'}}]}})

        def ingest(event):
            if event['event_id'] == reference['event_id']:
                raise reference_failure
            saved.append(event['event_id'])
            return {'duplicate':False, 'generation_id':'fixture-a', 'content_hash':'a'*64}

        def publish(frame):
            if frame['saved'] == 1:
                saved_book.set()

        async def reference_fetch(*_):
            await saved_book.wait()
            return [reference]

        async def idle_recovery(_pipe, _client, signal, _clock):
            await signal.wait()

        store = Mock(settings=Settings(data_mode='pp_live', origin_id='pp-live-display-test'))
        store.ingest.side_effect = ingest
        display = Mock()
        display.send.side_effect = publish
        with ExitStack() as mocks:
            for symbol, value in {
                'DisplaySender':Mock(return_value=display), 'connect':Mock(return_value=Socket()),
                'headers':Mock(return_value={}), 'signing_key':Mock(return_value=None),
                'discover_polymarket_15m':AsyncMock(return_value=(market,None)),
                'recover_books':idle_recovery, 'utc':lambda: now.isoformat(),
            }.items():
                mocks.enter_context(patch('postgres.quote_session.' + symbol, value))
            mocks.enter_context(patch('postgres.reference_prices._fetch', reference_fetch))
            with self.assertRaises(ExceptionGroup) as error:
                await asyncio.wait_for(run(store, None, stop, 10, lambda:now, include_robinhood=False), 3)

        # The exact injected failure remains available for integrity diagnosis.
        self.assertIsNotNone(error.exception.subgroup(lambda e: e is reference_failure))
        self.assertTrue(saved_book.is_set())
        self.assertTrue(any(event_id.startswith('ws-') for event_id in saved))
        self.assertNotIn(reference['event_id'], saved)
        self.assertEqual(close_reasons, [asyncio.CancelledError])
        self.assertFalse(stop.is_set())
