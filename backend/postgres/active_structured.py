"""Default-off, bounded structured sync while a PP raw generation collects.

Raw upload, generation verification, and local retirement stay on the sealed
archive path. Nothing in this module is wired to a deployed service.
"""
from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
import time

from .archive_codec import ArchiveIntegrityError, ArchiveLimits, CycleBudget, encoded
from .history_v2_envelope import validate_outbox_stream
from .lifecycle import LifecycleHold
from .outbox_packing import envelope

from .cloud_origin_binding import STRUCTURED_ORIGINS

PP_STRUCTURED_ORIGIN = 'pp-live-pp'

_TIMINGS = ContextVar('structured_cycle_timings', default=None)
_TIMING_PHASES = frozenset(('local_prepare','cloud_import','cloud_readback','local_ack','after_local_ack'))


@contextmanager
def collect_cycle_timings():
    """Optional observations only; CPU is client process CPU across all threads."""
    measurements = {}
    token = _TIMINGS.set(measurements)
    try:
        yield measurements
    finally:
        _TIMINGS.reset(token)


class _CycleTiming:
    def __init__(self):
        self.rows = _TIMINGS.get()
        self.current = None
        self.mark('local_prepare')

    def page_info(self, identities, size):
        try:
            if self.rows is not None:
                first, last, count = identities
                if 0<first<=last and 1<=count<=100 and 0<size<=256*1024:
                    self.rows['page'] = dict(first_outbox_id=first,last_outbox_id=last,
                                             page_rows=count,logical_page_bytes=size)
        except Exception:
            pass

    def mark(self, name):
        if self.rows is None:
            return
        try:
            wall, cpu = time.monotonic(), time.process_time()
            if self.current is not None:
                row = self.rows.setdefault(self.current, {'calls':0,'wall_seconds':0.,'client_process_cpu_seconds':0.})
                row['calls'] += 1
                row['wall_seconds'] = round(row['wall_seconds'] + max(0.,wall-self.wall),6)
                row['client_process_cpu_seconds'] = round(row['client_process_cpu_seconds'] + max(0.,cpu-self.cpu),6)
            self.current = name if name in _TIMING_PHASES else None
            self.wall, self.cpu = wall, cpu
        except Exception:
            # Diagnostic failures must not alter imports, readbacks or ACKs.
            self.rows = None



class ActiveStructuredWorker:
    allowed_states = frozenset({'collecting'})
    hold_other_pending = True

    def __init__(self, repository, transport, *, origin_id: str,
                 limits: ArchiveLimits = ArchiveLimits()):
        if origin_id not in (PP_STRUCTURED_ORIGIN,*STRUCTURED_ORIGINS):
            raise ValueError('active structured sync requires exact PP origin')
        self.repository, self.transport = repository, transport
        self.origin_id, self.limits = origin_id, limits

    def cycle(self, generation_id: str) -> dict:
        budget = CycleBudget(self.limits)
        phase, identities = 'local_prepare', None
        timing = _CycleTiming()
        try:
            with budget, self.repository.structured_sync_lock(self.origin_id):
                generation = self.repository.generation(generation_id)
                if (generation['origin_id'] != self.origin_id or
                        generation['state'] not in self.allowed_states):
                    raise LifecycleHold('structured generation state is not eligible')
                if self.hold_other_pending and self.repository.has_other_pending(self.origin_id, generation_id):
                    raise LifecycleHold('another generation has pending structured evidence')
                rows = self.repository.outbox(generation_id, self.limits.max_rows,
                                              self.limits.max_decoded_bytes)
                if not rows:
                    return {'status': 'idle', 'acknowledged': 0,
                            'raw_archive': 'not_started', 'retirement': 'off'}
                records = [envelope(row) for row in rows]
                validate_outbox_stream(records, origin_id=self.origin_id,
                                       generation_id=generation_id)
                identities = (records[0]['id'], records[-1]['id'], len(records))
                canonical = encoded(records)
                size = len(canonical)
                timing.page_info(identities,size)
                if size > self.limits.max_decoded_bytes:
                    raise ArchiveIntegrityError('structured stream exceeds byte bound')
                phase = 'cloud_import'
                timing.mark(phase)
                self.transport.put_structured(records, timeout_seconds=budget.request(size))
                budget.check()
                phase = 'cloud_readback'
                timing.mark(phase)
                readback = self.transport.read_structured_authenticated(
                    records, max_bytes=self.limits.max_decoded_bytes,
                    timeout_seconds=budget.request(size))
                budget.check()
                if encoded(readback) != canonical:
                    raise ArchiveIntegrityError('structured authenticated readback mismatch')
                phase = 'local_ack'
                timing.mark(phase)
                self.repository.acknowledge(generation_id, records)
                phase = 'after_local_ack'
                timing.mark(phase)
                budget.check()
                return {'status': 'acknowledged', 'acknowledged': len(records),
                        'raw_archive': 'not_started', 'retirement': 'off',
                        'requests': budget.requests, 'bytes': budget.bytes}
        except Exception as error:
            # Remote import and local ACK can commit before a later deadline
            # check. Preserve the attempted identities without claiming either
            # outcome or emitting exception text, which can contain credentials.
            error.structured_phase = phase
            error.structured_page = identities
            raise
        finally:
            timing.mark(None)


class SealedStructuredWorker(ActiveStructuredWorker):
    """Drain A's structured outbox while B collects; never upload raw here."""
    allowed_states = frozenset({'sealed', 'verified'})
    hold_other_pending = False
