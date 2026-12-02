"""Unstarted, private PP operator surface; never mounted in the dashboard API.

The host controller must bind and authenticate this service separately. It
cannot enable collection, change the data mode, or touch production.
"""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
import hmac

from fastapi import FastAPI, Header, HTTPException, Query

from .operator_session import SessionBusy, SessionStopUnproven


def create_operator_app(repository, *, origin_id: str, token: str, session=None, status_repository=None,
                        feed_store=None, max_session_seconds=4560, required_session_seconds=None,
                        reader_cleanup=None, watch_anchor=None):
    if not origin_id.startswith('pp-live-') or len(origin_id) <= len('pp-live-'):
        raise ValueError('operator origin must be a distinct PP live origin')
    if not isinstance(token, str) or len(token) < 32 or len(token) > 256 or not token.isascii():
        raise ValueError('operator token must be bounded ASCII secret')
    if reader_cleanup is not None and not callable(reader_cleanup):
        raise ValueError('private reader cleanup must be callable')
    secret = ('Bearer ' + token).encode('ascii')
    status_repository = repository if status_repository is None else status_repository
    @asynccontextmanager
    async def lifespan(_app):
        try:
            yield
        finally:
            try:
                if session is not None:
                    await session.stop()
            finally:
                if reader_cleanup is not None:
                    # This is process shutdown, not ordinary collector OFF:
                    # status and a later explicit ON still need the reader.
                    await asyncio.to_thread(reader_cleanup)

    app = FastAPI(title='Private PP collector control', docs_url=None,
                  redoc_url=None, openapi_url=None, lifespan=lifespan)

    def require_operator(authorization: str | None):
        candidate = authorization.encode('utf-8') if authorization is not None else b''
        if len(candidate) != len(secret) or not hmac.compare_digest(candidate, secret):
            raise HTTPException(401, 'operator authentication required',
                                headers={'WWW-Authenticate': 'Bearer'})

    if feed_store is not None:
        from .feed_control_routes import install
        if feed_store.origin != origin_id:
            raise ValueError('feed control origin mismatch')
        install(app, feed_store, token, require_operator)

    if callable(getattr(session, 'watch_explicit_off', None)) and watch_anchor is None:
        raise ValueError('watch status requires its initial A generation')
    status_scope = {} if watch_anchor is None else {'watch_anchor': watch_anchor}

    @app.get('/collector/status')
    async def status(authorization: str | None = Header(default=None)):
        require_operator(authorization)
        try:
            durable = await asyncio.to_thread(status_repository.collector_state, origin_id, **status_scope)
            explicit_off = ({'watch_explicit_off': durable['watch_explicit_off']}
                            if watch_anchor is not None else {})
        except Exception:
            raise HTTPException(503, 'collector state unavailable') from None
        process = session.state() if session else {}
        return {'environment': 'preprod', 'origin_id': origin_id,
                'collector_enabled': bool(durable['collector_enabled']),
                'epoch': durable['epoch'], 'generation_id': durable['generation_id'],
                'updated_at': durable['updated_at'],
                'initialized': durable['initialized'],
                'lease_expires_at': durable.get('collector_lease_expires_at'),
                'lease_expired': bool(durable.get('stored_enabled') and not durable['collector_enabled']),
                'process_running': process.get('process_running'),
                'session_failure_code': process.get('failure_code'),
                'session_failure_acknowledged': process.get('failure_acknowledged', False),
                'live_fence_qualified': False,
                **explicit_off}

    if session is not None and callable(getattr(session, 'renew_watch', None)):
        @app.post('/collector/watch/arm')
        async def arm_watch(authorization: str | None = Header(default=None)):
            require_operator(authorization)
            await asyncio.to_thread(session.set_watch_off, False)
            return {'origin_id':origin_id, 'watch_explicit_off':False}

        @app.post('/collector/watch/renew')
        async def renew(authorization: str | None = Header(default=None)):
            require_operator(authorization)
            try:
                return await asyncio.to_thread(session.renew_watch)
            except Exception:
                raise HTTPException(409, 'Benchmark collector lease could not renew') from None

    if session is not None:
        @app.post('/collector/on', status_code=202)
        async def on(max_seconds: int = Query(default=900, ge=1, le=max_session_seconds),
                     authorization: str | None = Header(default=None)):
            require_operator(authorization)
            if required_session_seconds is not None and max_seconds != required_session_seconds:
                raise HTTPException(422, 'explicit complete two-leg session budget required')
            try:
                result = await session.start(max_seconds=max_seconds)
            except SessionBusy:
                raise HTTPException(409, 'PP collector already running') from None
            except SessionStopUnproven:
                raise HTTPException(503, 'PP collector requires explicit OFF') from None
            # The task may still be enabling its lease. Report acceptance only;
            # status must independently read the durable writer state.
            return {'environment': 'preprod', 'origin_id': origin_id,
                    'accepted': True, 'process_running': result['process_running']}

    @app.post('/collector/off')
    async def off(authorization: str | None = Header(default=None)):
        require_operator(authorization)
        try:
            if session is not None:
                if callable(getattr(session, 'set_watch_off', None)):
                    await asyncio.to_thread(session.set_watch_off, True)
                await session.stop()
            durable = await asyncio.to_thread(repository.disable_collector, origin_id)
        except Exception:
            raise HTTPException(503, 'collector stop unavailable') from None
        return {'environment': 'preprod', 'origin_id': origin_id,
                **durable, 'process_running': session.state()['process_running'] if session else None,
                'live_fence_qualified': False,
                **({'watch_explicit_off': await asyncio.to_thread(session.watch_explicit_off)}
                   if callable(getattr(session, 'watch_explicit_off', None)) else {})}

    return app
