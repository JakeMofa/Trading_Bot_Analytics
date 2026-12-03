"""Fixed, non-payload failure codes for the private PP collector operator."""
from __future__ import annotations

import asyncio

import httpx
from psycopg import OperationalError
from websockets.exceptions import (ConnectionClosed, ConnectionClosedOK,
                                   InvalidHandshake, InvalidStatus,
                                   WebSocketException)

from .live_contract import QuoteContractError
from .store import CandleRevisionConflict, PendingOutboxCapacity, StorageHold


OPERATIONS = frozenset({
    'ownership', 'session', 'selected_feeds', 'coinbase_stream', 'coinbase_write',
    'coinbase_candles', 'coinbase_candle_write', 'coinbase_candle_loop',
    'polymarket_discovery', 'polymarket_market_write', 'polymarket_bbo',
    'polymarket_bbo_write', 'polymarket_loop',
})
CATEGORIES = frozenset({
    'timeout', 'transport', 'http_404', 'http_429', 'http_4xx', 'http_5xx',
    'http_unexpected',
    'invalid_or_unavailable', 'identity_mismatch', 'invalid_quote', 'invalid_source_time',
    'response_limit', 'invalid_json', 'pending_capacity', 'write_rejected', 'candle_revision_conflict', 'unexpected', 'ended',
    'lease_lost', 'database_unavailable', 'database_connection_limit', 'deadline_reached', 'durable_off_unproven',
    'ws_closed_ok', 'ws_closed_error', 'ws_handshake_invalid', 'ws_protocol',
})


def _http_category(status):
    # A provider handshake response is untrusted. Only its bounded integer
    # status enters the private diagnostic; reason, headers and body do not.
    if isinstance(status, bool) or not isinstance(status, int):
        return 'http_unexpected'
    return ('http_429' if status == 429 else
            'http_404' if status == 404 else
            'http_5xx' if 500 <= status <= 599 else
            'http_4xx' if 400 <= status <= 499 else 'http_unexpected')


READ_CAPACITY_BACKOFF = (0.1, 0.3, None)


class OwnershipConnectionLimit(RuntimeError):
    """Opening a read-only watch ownership connection failed before its SELECT."""


def connection_capacity(error, *, login='tradebot_app'):
    from .watch_connections import LocalAdmissionBusy
    if isinstance(error, LocalAdmissionBusy):
        return True
    if login not in ('tradebot_app','tradebot_reader'):
        return False
    if error.sqlstate is not None:
        return error.sqlstate == '53300'
    # libpq may return an untyped startup refusal. Accept only its native
    # single diagnostic for this login, never a match in arbitrary exception text.
    pgconn = error.pgconn if isinstance(error, OperationalError) else None
    raw = pgconn.error_message if pgconn is not None and pgconn.user == login.encode('ascii') else b''
    if not (0 < len(raw) <= 2048):
        return False
    lines = raw.strip().splitlines()
    if len(lines) != 1:
        return False
    prefix, marker, reason = lines[0].partition(b'FATAL:')
    return (bool(marker) and (not prefix.strip() or
            (prefix.startswith(b'connection to server ') and prefix.rstrip().endswith(b'failed:')))
            and reason.strip() == ('too many connections for role "'+login+'"').encode('ascii'))


class CollectorHold(RuntimeError):
    """A collector session must stop and leave its durable writer OFF."""


class LiveDiagnostic(CollectorHold):
    def __init__(self, operation: str, category: str):
        if operation not in OPERATIONS or category not in CATEGORIES:
            raise ValueError('unreviewed collector diagnostic')
        self.code = operation + '.' + category
        super().__init__(self.code)


class SourceHTTPFailure(ValueError):
    """Provider status is reduced to an allowlisted category, never a body."""

    def __init__(self, status: int, message: str):
        self.category = _http_category(status)
        super().__init__(message)


class SourceTransportFailure(ValueError):
    def __init__(self, *, timeout: bool, message: str):
        self.category = 'timeout' if timeout else 'transport'
        super().__init__(message)


def diagnose(operation: str, error: Exception) -> LiveDiagnostic:
    """Classify types and fixed fields only; never copy exception text."""
    if isinstance(error, (SourceHTTPFailure, SourceTransportFailure, QuoteContractError)):
        category = error.category
    elif isinstance(error, InvalidStatus):
        category = _http_category(error.response.status_code)
    elif isinstance(error, ConnectionClosedOK):
        category = 'ws_closed_ok'
    elif isinstance(error, ConnectionClosed):
        category = 'ws_closed_error'
    elif isinstance(error, InvalidHandshake):
        category = 'ws_handshake_invalid'
    elif isinstance(error, WebSocketException):
        category = 'ws_protocol'
    elif isinstance(error, CandleRevisionConflict):
        category = 'candle_revision_conflict'
    elif isinstance(error, PendingOutboxCapacity):
        category = 'pending_capacity'
    elif isinstance(error, StorageHold):
        category = 'write_rejected'
    elif isinstance(error, (asyncio.TimeoutError, TimeoutError, httpx.TimeoutException)):
        category = 'timeout'
    elif isinstance(error, (httpx.TransportError, OSError, EOFError)):
        category = 'transport'
    elif isinstance(error, ValueError):
        category = 'invalid_or_unavailable'
    else:
        category = 'unexpected'
    return LiveDiagnostic(operation, category)
