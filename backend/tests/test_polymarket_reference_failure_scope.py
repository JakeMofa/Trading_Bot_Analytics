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
from postgres.cloud_origin_binding import DISPLAY_ORIGIN
from postgres.live_state import LiveState
from postgres.live_supervisor import run_bounded
from postgres.rehearsal_profile import WATCH_LEASE_SECONDS
from postgres.store import IdentityConflict


class ReferenceWriterFailureScope(unittest.IsolatedAsyncioTestCase):
    async def test_reference_integrity_failure_holds_only_reference_and_next_book_is_saved(self):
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
        reference_failure = IdentityConflict('fixture private provider error')
        held, second_book = asyncio.Event(), asyncio.Event()
        loop = asyncio.get_running_loop()
        close_reasons = []
        saved = []

        class Socket:
            delivered = 0

            async def __aenter__(self):
                return self

            async def __aexit__(self, exc_type, *_):
                close_reasons.append(exc_type)

            async def send(self, message):
                if json.loads(message)['subscribe']['marketSlugs'] == ['fixture']:
                    subscribed.set()

            async def recv(self):
                await subscribed.wait()
                if self.delivered == 1:
                    await held.wait()
                elif self.delivered >= 2:
                    await asyncio.Event().wait()
                self.delivered += 1
                return json.dumps({'marketData': {'marketSlug':'fixture', 'transactTime':now.isoformat(),
                                                  'bids':[{'px':{'value': '0.45' if self.delivered == 1 else '0.46'}}]}})

        def ingest(event):
            if event['event_id'] == reference['event_id']:
                raise reference_failure
            saved.append(event['event_id'])
            return {'duplicate':False, 'generation_id':'fixture-a', 'content_hash':'a'*64}

        def publish(frame):
            state.display(frame)
            if frame['saved'] == 2:
                second_book.set()
            if frame['saved'] == 1:
                saved_book.set()

        async def reference_fetch(*_):
            await saved_book.wait()
            return [reference]

        async def idle_recovery(_pipe, _client, signal, _clock):
            await signal.wait()

        def effective(_, component, status, *, session_id):
            self.assertEqual(session_id, 'fixture-session')
            if (component, status) == ('polymarket_reference', 'held'):
                loop.call_soon_threadsafe(held.set)

        store = Mock(settings=Settings(data_mode='pp_live', origin_id=DISPLAY_ORIGIN),
                     producer_session_id='fixture-session')
        state = LiveState(store.settings, clock=lambda:now)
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
            mocks.enter_context(patch('postgres.quote_ack_counter.register', return_value=now.isoformat()))
            mocks.enter_context(patch('postgres.feed_controls.desired_feeds', return_value={
                'polymarket':True, 'coinbase':False, 'robinhood':False}))
            mocks.enter_context(patch('postgres.feed_controls.record_effective', side_effect=effective))
            owner_check, disable = Mock(return_value=True), Mock(return_value=False)
            with self.assertLogs('postgres.reference_prices', 'ERROR') as logs:
                supervisor = asyncio.create_task(run_bounded(
                    store, None, stop, owner_check=owner_check, disable_collector=disable,
                    max_seconds=WATCH_LEASE_SECONDS, clock=lambda:now))
                try:
                    await asyncio.wait_for(second_book.wait(), 7)
                    self.assertEqual(close_reasons, [])
                    self.assertFalse(supervisor.done())
                    visible = state.snapshot()
                    self.assertEqual(visible['polymarket_reference']['status'], 'held')
                    self.assertEqual(visible['polymarket']['best_bid'], '0.46')
                    self.assertEqual(visible['quote_counts']['saved'], 2)
                    disable.assert_not_called()
                finally:
                    stop.set()
                    await asyncio.wait_for(supervisor, 5)

        self.assertEqual(len([event_id for event_id in saved if event_id.startswith('ws-')]), 2)
        self.assertNotIn(reference['event_id'], saved)
        self.assertEqual(len(close_reasons), 1)
        self.assertIn('IdentityConflict', logs.output[0])
        self.assertIn(reference['event_id'], logs.output[0])
        self.assertNotIn('private provider error', logs.output[0])
        owner_check.assert_called()
        disable.assert_called_once()


class NativeReferenceCustody(unittest.TestCase):
    """Verify rollback and the book writer's session fence with disposable PG17."""
    import test_pp_initial_trial_drain as fixture
    setUpClass = fixture.InitialSealNative.__dict__['setUpClass']
    tearDownClass = fixture.InitialSealNative.__dict__['tearDownClass']
    admin = fixture.InitialSealNative.__dict__['admin']

    def test_conflicting_reference_leaves_original_raw_hash_and_book_outbox_intact(self):
        from uuid import uuid4
        from postgres.connection import connect
        from postgres.lifecycle import LifecycleRepository
        from postgres.quote_session import QuotePipeline
        from postgres.reference_prices import BUCKET, published_buckets
        from postgres.store import StorageHold, Store

        repo = LifecycleRepository(lambda: connect(self.lifecycle_dsn))
        generation = str(repo.bootstrap(DISPLAY_ORIGIN)['generation_id'])
        session = str(uuid4())
        repo.enable_collector(DISPLAY_ORIGIN, session_id=session, expected_generation_id=generation,
                              watch_anchor=generation, max_seconds=WATCH_LEASE_SECONDS)
        store = Store(Settings(data_mode='pp_live', origin_id=DISPLAY_ORIGIN, dsn=self.app_dsn),
                      producer_session_id=session)
        now = datetime.now(timezone.utc)
        second = int(now.timestamp())
        timestamp = now.isoformat()
        reference, = published_buckets({'series':[{'asset':{'assetClass':'ASSET_CLASS_CRYPTO','symbol':'btc'},
            'currency':'USD','bucket':BUCKET,'candles':[{'timestamp':second,'tickCount':1,
            'open':'60000','high':'60001','low':'60000','close':'60001'}]}]},second,second,timestamp)
        original = store.ingest(reference)
        with self.assertRaises(IdentityConflict):
            store.ingest({**reference, 'price':'61000'})
        opening = now - timedelta(seconds=1)
        market = polymarket_market({
            'id':'fixture','slug':'fixture','status':'open','assetPriceTerms':{
                'asset':{'symbol':'btc'},'marketType':'ASSET_PRICE_MARKET_TYPE_UP_DOWN','horizon':'15m',
                'windowStart':opening.isoformat(),'windowEnd':(opening + timedelta(minutes=15)).isoformat(),
                'priceToBeat':'60000'}}, timestamp)
        frame = {'marketData':{'marketSlug':'fixture','transactTime':timestamp,'bids':[{'px':{'value':'0.46'}}]}}
        async def accepted_book():
            pipe = QuotePipeline(store, Mock())
            await pipe.market(market)
            await pipe.book(frame, received_at=timestamp)
            return pipe.queue.get_nowait(), pipe.queue.get_nowait()
        metadata, quote = asyncio.run(accepted_book())
        store.ingest(metadata)
        self.assertTrue(quote['event_id'].startswith('ws-'))
        book = store.ingest(quote)
        self.assertEqual(book['generation_id'], generation)
        with self.admin() as db:
            rows = db.execute("""SELECT event_id,content_hash FROM raw.events WHERE origin_id=%s
                AND event_id=ANY(%s)""", (DISPLAY_ORIGIN,[reference['event_id'],quote['event_id']])).fetchall()
            self.assertEqual({r['event_id']:r['content_hash'] for r in rows},
                             {reference['event_id']:original['content_hash'],quote['event_id']:book['content_hash']})
            queued = db.execute("""SELECT content_hash FROM ops.outbox WHERE origin_id=%s
                AND content_hash=ANY(%s)""", (DISPLAY_ORIGIN,[original['content_hash'],book['content_hash']])).fetchall()
            self.assertCountEqual([r['content_hash'] for r in queued], [original['content_hash'],book['content_hash']])
        repo.disable_collector(DISPLAY_ORIGIN)
        with self.assertRaises(StorageHold):
            store.ingest(quote)
