"""A bounded writer pipeline and a disposable latest-price view for PP."""
import asyncio
from datetime import datetime, timezone
from decimal import Decimal
import json
import logging
import os
import time
from uuid import uuid4

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed, InvalidStatus

from . import benchmark_telemetry as metrics
from .boundary_trace import boundary_trace
from .boundary_shadow import WS_URL, headers, signing_key
from .contract import content_hash, source_timestamp
from .domain import timestamp
from .live_contract import polymarket_bbo
from .live_sources import MAX_RESPONSE_BYTES, discover_polymarket_15m, fetch_polymarket_bbo
from .live_ingest import _pause_or_stop, _step, POLYMARKET_DISCOVERY_UNAVAILABLE
from .live_diagnostics import LiveDiagnostic
from .feed_writer import feed_writer
from .quote_display import DisplaySender
from .quote_recovery import QuietQuoteRecovery, QuoteFeedSnapshot, usable_websocket_quote
from .reference_prices import ONE_SECOND_ORIGINS, collect_reference


def utc():
    return datetime.now(timezone.utc).isoformat()


class QuotePipeline:
    def __init__(self, store, display):
        self.store = store
        self.display = display
        self.queue = asyncio.Queue(maxsize=32)
        self.current = self.upcoming = None
        self.quote = None
        self.ws_quote = None
        self.last_usable_ws_at = None
        self.ws_revision = 0
        self.empty_book_at = None
        self.received = self.saved = self.duplicates = 0
        self.started = utc()
        self.reference = None
        self.reference_held = False
        self.previous_robinhood = None
        self.last_commit = None
        self.first_event_id = None

    def broadcast(self):
        market = self.current
        if market:
            terms = market['payload']
            self.display.send({'market': {'id': market['market_id'], 'origin': self.store.settings.origin_id,
                                **{k: terms[k] for k in ('slug', 'start', 'end', 'target_usd', 'status')}},
                               'reference': self.reference, 'reference_held': self.reference_held, 'quote': self.quote, 'received': self.received, 'saved': self.saved,
                               'duplicates': self.duplicates, 'started_at': self.started, 'last_commit': self.last_commit,
                               'empty_book_at': self.empty_book_at})

    def publish_reference(self, event):
        if self.reference and timestamp(event['source_time']) < timestamp(self.reference['source_time']):
            return
        self.reference = {'price_usd': event['price'], 'source_time': event['source_time'],
                          'received_at': event['received_at'], 'event_id': event['event_id']}
        self.broadcast()

    def publish_robinhood(self, event):
        from .robinhood_history import quote_movement
        current = {'event_id': event['event_id'], 'price_usd': event['price'],
                   'received_at': event['received_at'], 'source_time': event['source_time'],
                   'book_status': event['payload']['book_status']}
        if self.previous_robinhood and current['event_id'] == self.previous_robinhood['event_id']:
            return
        movement = quote_movement(self.previous_robinhood, current)
        self.previous_robinhood = current
        self.display.send({'type': 'robinhood_reference', 'reference': {**current, 'movement': movement}})

    async def market(self, event):
        if self.current and self.current['event_id'] == event['event_id']:
            return
        if not self.current or self.current['market_id'] != event['market_id']:
            self.quote = None
            self.ws_quote = None
            self.last_usable_ws_at = None
            self.empty_book_at = None
            self.first_event_id = None
        # Enqueue the market before its socket subscription becomes visible.
        await self.queue.put(event)
        self.current = event
        self.broadcast()

    async def book(self, doc, *, received_at=None):
        event = self.current
        data = doc.get('marketData')
        if not data:
            return
        now = received_at or utc()
        upcoming = self.upcoming
        if (upcoming and data.get('marketSlug') == upcoming['payload']['slug']
                and timestamp(upcoming['payload']['start']) <= timestamp(now) < timestamp(upcoming['payload']['end'])):
            await self.market(upcoming)
            event = upcoming
        if not event or data.get('marketSlug') != event['payload']['slug']:
            return
        if not timestamp(event['payload']['start']) <= timestamp(now) < timestamp(event['payload']['end']):
            return
        # Transport request IDs change on reconnect. Use the venue book itself.
        quote = polymarket_bbo({'marketData': data}, event, now, route='book')
        if not quote:
            return
        quote['provenance']['feed'] = 'polymarket_us_websocket'
        if quote['source_time']:
            quote['event_id'] = 'ws-' + content_hash([event['market_id'], data])
            if self.ws_quote and self.ws_quote['source_time'] and source_timestamp(quote['source_time'])[1] < source_timestamp(self.ws_quote['source_time'])[1]:
                return
        self.received += 1
        duplicate = self.ws_quote and quote['event_id'] == self.ws_quote['event_id']
        self.ws_quote = quote
        if usable_websocket_quote(quote):
            self.last_usable_ws_at = timestamp(now)
            self.ws_revision += 1
            self.set_display_quote(quote)
        elif not self.empty_book_at and (not self.quote
                or self.quote['provenance']['feed'] == 'polymarket_us_websocket'):
            self.set_display_quote(quote)
        if duplicate:
            self.duplicates += 1
            self.broadcast()
            return
        if self.first_event_id is None:
            self.first_event_id = quote['event_id']
            boundary_trace('usable_receipt', event, quote=quote, reader='canonical_ws')
        self.broadcast()
        await self.queue.put(quote)

    def set_display_quote(self, quote):
        self.empty_book_at = None
        self.quote = {**quote['payload'], **{key: quote[key] for key in
                      ('market_id', 'event_id', 'source_time', 'received_at', 'provenance')}}

    def publish_recovery(self, result):
        if result.quote is None:
            self.quote = None
            self.empty_book_at = result.checked_at.isoformat()
        else:
            quote = {**result.quote,
                     'provenance': {**result.quote['provenance'], 'recovery': 'quiet_websocket'}}
            try:
                self.queue.put_nowait(quote)
            except asyncio.QueueFull:
                return
            self.set_display_quote(quote)
        self.broadcast()

    def recovery_snapshot(self, stop):
        return QuoteFeedSnapshot(self.current, self.last_usable_ws_at, self.ws_revision, stop.is_set())

    async def write(self):
        async with feed_writer(self.store):
            await self._write_queue()

    async def _write_queue(self):
        next_trace = 0.0
        while True:
            event = await self.queue.get()
            ack = await asyncio.to_thread(self.store.ingest, event)
            if event['kind'] == 'quote' and event['provenance']['feed'] == 'polymarket_us_websocket':
                if not ack['duplicate']:
                    self.saved += 1
                else:
                    self.duplicates += 1
                self.last_commit = {'event_id': event['event_id'], 'at': utc()}
                if time.monotonic() >= next_trace:
                    boundary_trace('writer_sample', quote=event, reader='canonical_ws',
                                   queue_depth=self.queue.qsize(), queue_limit=self.queue.maxsize,
                                   committed_at=self.last_commit['at'], duplicate=ack['duplicate'])
                    next_trace = time.monotonic() + 5
                if event['event_id'] == self.first_event_id:
                    boundary_trace('write_complete', quote=event, reader='canonical_ws',
                                   generation_id=ack['generation_id'], content_hash=ack['content_hash'])
                self.broadcast()
            self.queue.task_done()


async def stream_books(pipe, stop, keypair, *, refresh_key=None):
    delay = 1
    next_reject_log = 0
    reconnect = False
    while not stop.is_set():
        if reconnect:
            metrics.issue('polymarket_book', 'retry')
        try:
            if refresh_key:
                try:
                    keypair = refresh_key()
                except (ValueError, OSError):
                    metrics.issue('polymarket_book','auth')
                    logging.getLogger(__name__).warning('pp_websocket_signer_unavailable')
                    await _pause_or_stop(stop, delay)
                    delay = min(60, delay * 2)
                    continue
            async with connect(WS_URL, additional_headers=headers(keypair), proxy=None,
                               open_timeout=5, close_timeout=2, max_size=MAX_RESPONSE_BYTES,
                               max_queue=16) as sock:
                subscribed = {}
                while not stop.is_set():
                    wanted = {market['payload']['slug'] for market in (pipe.current, pipe.upcoming) if market}
                    for slug in sorted(subscribed.keys() - wanted):
                        await sock.send(json.dumps({'unsubscribe': {'requestId': subscribed[slug]}}))
                        del subscribed[slug]
                    for slug in sorted(wanted - subscribed.keys()):
                        request_id = str(uuid4())
                        await sock.send(json.dumps({'subscribe': {'requestId': request_id,
                            'subscriptionType': 'SUBSCRIPTION_TYPE_MARKET_DATA', 'marketSlugs': [slug]}}))
                        subscribed[slug] = request_id
                    try:
                        wire = await asyncio.wait_for(sock.recv(), .25)
                        received_at = utc()
                    except TimeoutError:
                        continue
                    try:
                        doc = json.loads(wire, parse_float=Decimal)
                        if not isinstance(doc,dict):
                            raise ValueError('unexpected WebSocket frame')
                        if doc.get('error'):
                            metrics.issue('polymarket_book','invalid')
                            # Resubscribe with backoff; the writer retains already accepted quotes.
                            break
                        await pipe.book(doc, received_at=received_at)
                    except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError):
                        metrics.issue('polymarket_book','invalid')
                        if time.monotonic() >= next_reject_log:
                            logging.getLogger(__name__).warning('pp_websocket_frame_rejected')
                            next_reject_log = time.monotonic() + 30
                        continue
                    delay = 1
        except InvalidStatus as exc:
            metrics.issue('polymarket_book',metrics.classify_status(exc.response.status_code))
            if exc.response.status_code not in (429, 500, 502, 503, 504) and not (
                refresh_key and exc.response.status_code in (401,403)
            ):
                raise
        except (OSError, TimeoutError, ConnectionClosed):
            metrics.issue('polymarket_book', 'transport')
        reconnect = True
        await _pause_or_stop(stop, delay)
        delay = min(30, delay * 2)


class WatchReferenceFeed:
    """Share display updates within one watch session, independently of each writer."""
    def __init__(self):
        self.pipe = None
        self.latest = None
        self.held = False

    def attach(self, pipe):
        self.pipe = pipe
        pipe.reference_held = self.held
        if self.latest is not None:
            pipe.publish_reference(self.latest)

    def publish(self, event):
        if self.latest and timestamp(event['source_time']) < timestamp(self.latest['source_time']):
            return
        self.held = False
        self.latest = event
        if self.pipe is not None:
            self.pipe.reference_held = False
            self.pipe.publish_reference(event)

    async def run(self, store, client, stop, clock):
        try:
            await collect_reference(store, client, stop, clock, self.publish, cadence=1)
        except Exception:
            self.held = True
            if self.pipe is not None:
                self.pipe.reference_held = True
                self.pipe.broadcast()
            raise


async def run_robinhood(store, stop):
    from .robinhood_history import collect
    sender = DisplaySender(store.settings.origin_id)
    try:
        await collect(store, stop, QuotePipeline(store, sender).publish_robinhood, surface_write_failure=True)
    finally:
        sender.socket.close()


async def recover_books(pipe, client, stop, clock):
    logger = logging.getLogger(__name__)
    recovery = QuietQuoteRecovery(
        lambda: pipe.recovery_snapshot(stop),
        lambda market: fetch_polymarket_bbo(client, market),
        pipe.publish_recovery, clock=clock,
        on_failure=lambda category: logger.warning('pp_quote_recovery_failed reason=%s', category),
    )
    while not stop.is_set():
        now = clock()
        upcoming = pipe.upcoming
        if (upcoming and not pipe.queue.full()
                and (not pipe.current or timestamp(pipe.current['payload']['end']) <= now)
                and timestamp(upcoming['payload']['start']) <= now < timestamp(upcoming['payload']['end'])):
            await pipe.market(upcoming)
        await recovery.check()
        await _pause_or_stop(stop, 1)


async def run(store, client, stop, interval, clock, *, include_robinhood=True, watch_reference=None):
    sender = DisplaySender(store.settings.origin_id)
    pipe = QuotePipeline(store, sender)
    try:
        if watch_reference is not None:
            watch_reference.attach(pipe)
        from .quote_ack_counter import WATCH_ORIGIN, register
        if store.settings.origin_id == WATCH_ORIGIN:
            try:
                pipe.started = await asyncio.to_thread(register,store)
            except Exception:
                # A missing display counter remains unknown; keep market ingestion available.
                pass
        try:
            keypair = signing_key() if include_robinhood else None
        except (OSError, ValueError):
            metrics.issue('polymarket_book', 'auth')
            raise
        async with asyncio.TaskGroup() as tasks:
            writer = tasks.create_task(pipe.write())
            reader = tasks.create_task(stream_books(pipe, stop, keypair, refresh_key=None if include_robinhood else signing_key))
            recovery_task = tasks.create_task(recover_books(pipe, client, stop, clock))
            if include_robinhood and os.getenv('TRADEBOT_PP_ROBINHOOD_REFERENCE') == '1':
                from .robinhood_history import collect
                tasks.create_task(collect(store, stop, pipe.publish_robinhood))
            if watch_reference is None:
                cadence = 1 if store.settings.origin_id in ONE_SECOND_ORIGINS else 5
                tasks.create_task(collect_reference(store, client, stop, clock, pipe.publish_reference, cadence=cadence))
            discovery_retry = False
            while not stop.is_set():
                if discovery_retry:
                    metrics.issue('polymarket_catalog', 'retry')
                try:
                    market, upcoming = await _step('polymarket_discovery',
                        discover_polymarket_15m(client, clock(), include_next=True))
                except LiveDiagnostic as error:
                    discovery_retry = True
                    if error.code not in POLYMARKET_DISCOVERY_UNAVAILABLE:
                        raise
                else:
                    discovery_retry = False
                    pipe.upcoming = upcoming
                    if market and timestamp(market['payload']['end']) > clock():
                        await pipe.market(market)
                        pipe.broadcast()
                await _pause_or_stop(stop, interval)
            await reader
            recovery_task.cancel()
            await asyncio.gather(recovery_task, return_exceptions=True)
            await pipe.queue.join()
            writer.cancel()
    finally:
        if watch_reference is not None and watch_reference.pipe is pipe:
            watch_reference.pipe = None
        sender.socket.close()
