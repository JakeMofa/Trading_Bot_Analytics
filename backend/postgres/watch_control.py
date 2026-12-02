"""Bounded native control lane for one Benchmark watch operator process."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from contextvars import ContextVar
import inspect
from threading import Event, Lock, local
from time import monotonic



_OPERATIONS = frozenset({'arm', 'admit', 'enable', 'renew', 'release', 'mark_off', 'disable', 'confirm_off'})


class ControlBusy(RuntimeError):
    """No mutation was admitted, or its completion has not been confirmed."""

    def __init__(self, *args, renew_reason='unknown'):
        super().__init__(*args)
        self.renew_reason = renew_reason


async def invoke_control(callback, *args, inline=False):
    if inspect.iscoroutinefunction(callback):
        return await callback(*args)
    if inline:
        return callback(*args)
    return await asyncio.to_thread(callback, *args)


class ControlLane:
    def __init__(self):
        self._executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='benchmark-control')
        self._lock = Lock()
        self._native = local()
        self._busy = False
        self._kind = None
        self._since = None
        self._waiter = False
        self._closed = False
        self._shutting_down = False
        self._deadline = ContextVar('watch_control_deadline', default=None)
        self._stopping = False
        self._off_request = False
        self._off_serial = 0
        self._arm_unconfirmed = False
        self._off_confirmed = False

    @property
    def in_flight(self):
        with self._lock:
            return self._busy

    def status(self):
        with self._lock:
            return {'operation': self._kind, 'in_flight': self._busy, 'stopping': self._stopping,
                    'busy_ms': round(1000 * (monotonic() - self._since), 1) if self._busy else 0}

    def allow_start(self):
        with self._lock:
            if self._stopping or self._arm_unconfirmed or self._closed:
                raise ControlBusy('watch is stopping', renew_reason='lane_stopping')

    @contextmanager
    def explicit_off(self):
        with self._lock:
            if self._closed or self._shutting_down or self._off_request or self._kind in ('mark_off', 'disable', 'confirm_off'):
                raise ControlBusy('watch OFF pending')
            self._off_serial += 1
            self._off_request = self._stopping = True
            self._off_confirmed = False
        token = self._deadline.set(monotonic() + 5)
        try:
            yield
            with self._lock:
                self._off_confirmed = True
        finally:
            self._deadline.reset(token)
            with self._lock:
                self._off_request = False

    def _eligible(self, kind):
        if self._closed or (self._shutting_down and kind != 'release'):
            raise ControlBusy('watch control lane closed', renew_reason='lane_closed')
        if kind == 'arm' and (self._off_request or self._stopping and not self._off_confirmed):
            raise ControlBusy('watch OFF unproven')
        if kind in ('admit', 'enable', 'renew') and (self._stopping or self._arm_unconfirmed):
            raise ControlBusy('watch is stopping', renew_reason='lane_stopping')

    def guard_enable(self):
        # May run only inside the admitted native enable, including its COMMIT
        # boundary. An async timeout does not cancel an already executing SQL.
        deadline, abandoned = self._native.enable
        with self._lock:
            self._eligible('enable')
            if abandoned.is_set() or monotonic() >= deadline:
                raise ControlBusy('watch enable no longer authorized')

    async def call(self, kind, callback, *args):
        # Keep only one STOP-related waiter, outside the executor. Ordinary
        # requests have no queue. A disconnected caller cannot free a ticket.
        if kind not in _OPERATIONS:
            raise ValueError('unknown Benchmark control operation')
        deadline = self._deadline.get() or monotonic() + 5
        priority = kind in ('release', 'mark_off', 'disable', 'confirm_off')
        waiting = False
        abandoned = Event()

        def native():
            with self._lock:
                self._eligible(kind)
                if monotonic() >= deadline:
                    raise ControlBusy('watch control admission expired', renew_reason='admission_deadline')
            if kind == 'enable':
                self._native.enable = deadline, abandoned
            try:
                return callback(*args)
            finally:
                if kind == 'enable':
                    del self._native.enable

        def finished(_):
            with self._lock:
                self._busy = False
                self._kind = self._since = None

        try:
            while True:
                with self._lock:
                    self._eligible(kind)
                    if monotonic() >= deadline:
                        raise ControlBusy('watch control admission expired', renew_reason='admission_deadline')
                    if not self._busy and (not self._waiter or waiting):
                        self._busy = True
                        self._kind, self._since = kind, monotonic()
                        off_serial = self._off_serial
                        if kind == 'arm':
                            self._arm_unconfirmed = True
                        try:
                            future = self._executor.submit(native)
                            future.add_done_callback(finished)
                        except BaseException:
                            self._busy = False
                            self._kind = self._since = None
                            raise
                        break
                    if not priority or self._waiter and not waiting:
                        raise ControlBusy('watch control lane occupied', renew_reason='lane_occupied')
                    self._waiter = waiting = True
                await asyncio.sleep(min(.01, max(0, deadline - monotonic())))
        finally:
            if waiting:
                with self._lock:
                    self._waiter = False
        pending = asyncio.wrap_future(future)
        # Retrieve late exceptions after caller cancellation, without consuming
        # the caller's own result or releasing the native transaction early.
        pending.add_done_callback(lambda done: done.exception() if not done.cancelled() else None)
        try:
            result = await asyncio.wait_for(asyncio.shield(pending), max(0, deadline - monotonic()))
        except (asyncio.CancelledError, TimeoutError):
            abandoned.set()
            raise
        if monotonic() >= deadline:
            raise ControlBusy('watch control confirmation expired', renew_reason='confirmation_deadline')
        if kind == 'arm':
            with self._lock:
                if self._off_request or self._off_serial != off_serial:
                    raise ControlBusy('watch arm superseded by OFF')
                self._arm_unconfirmed = self._stopping = self._off_confirmed = False
        return result

    def begin_shutdown(self):
        with self._lock:
            self._stopping = self._shutting_down = True

    def close(self, reader_cleanup=None):
        with self._lock:
            if self._closed:
                return None
            self._closed = True
            # A single terminal cleanup may follow already-running native work.
            # It closes the existing reader and cannot issue a writer operation.
            cleanup = self._executor.submit(reader_cleanup) if reader_cleanup is not None else None
        self._executor.shutdown(wait=False)
        return cleanup
