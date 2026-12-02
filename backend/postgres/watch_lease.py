"""Renew only a currently owned Benchmark writer after checking disk and backlog."""

from . import pp_space
from .cloud_origin_binding import DISPLAY_ORIGIN
from .lifecycle import LifecycleHold
from .rehearsal_profile import WATCH_LEASE_SECONDS


def stopped_at_anchor(db, anchor):
    row = db.execute(
        """SELECT cursor IS DISTINCT FROM '{"stopped":false}'::jsonb AS stopped
        FROM archive.checkpoints WHERE origin_id=%s AND generation_id=%s
        AND consumer='watch:operator-off' FOR SHARE""",
        (DISPLAY_ORIGIN, anchor),
    ).fetchone()
    return row is not None and row['stopped']


class WatchLease:
    def __init__(self, repository, anchor):
        if repository.environment != 'preprod' or not anchor:
            raise LifecycleHold('Benchmark watch requires a prepared initial generation')
        self.repository = repository
        self.anchor = anchor
        self.session_id = None

    def set_explicit_off(self, stopped):
        with self.repository.transaction() as db:
            self._lock_writer(db)
            self.repository._checkpoint(
                db,
                {'origin_id': DISPLAY_ORIGIN, 'generation_id': self.anchor},
                'watch:operator-off',
                {'stopped': stopped},
            )

    def explicit_off(self):
        with self.repository.transaction() as db:
            return self._stopped(db)

    def _stopped(self, db):
        return stopped_at_anchor(db, self.anchor)

    @staticmethod
    def _lock_writer(db, attempt=None):
        row = db.execute('SELECT 1 FROM ops.writer_state WHERE origin_id=%s FOR UPDATE',
                         (DISPLAY_ORIGIN,)).fetchone()
        if not row:
            if attempt: attempt.mark('writer_lock','writer_missing')
            raise LifecycleHold('Benchmark writer unavailable')

    def _capacity(self, db, attempt=None):
        if attempt: attempt.mark('disk')
        hold = pp_space.sample()['space_hold']
        if hold:
            if attempt:
                attempt.mark('disk', {'pp_filesystem_reserve':'filesystem_reserve',
                    'pp_filesystem_sample_unavailable':'filesystem_sample_unavailable'}.get(hold,'filesystem_guard_unknown'))
            raise LifecycleHold('Benchmark PostgreSQL filesystem reserve unavailable')
        if attempt: attempt.mark('pending')
        cap = self.repository.pending_outbox_limit
        if cap != 10000:
            if attempt: attempt.mark('pending','pending_cap_changed')
            raise LifecycleHold('Benchmark pending outbox guard changed')
        pending = db.execute(
            """SELECT count(*) AS n FROM (
            SELECT 1 FROM ops.outbox WHERE origin_id=%s AND acknowledged_at IS NULL LIMIT %s
            ) AS remaining""",
            (DISPLAY_ORIGIN, cap),
        ).fetchone()['n']
        if pending >= cap:
            if attempt: attempt.mark('pending','pending_cap_reached')
            raise LifecycleHold('Benchmark pending outbox reached its configured cap')

    def admit(self, seconds):
        if seconds != WATCH_LEASE_SECONDS:
            raise LifecycleHold('unexpected Benchmark lease interval')
        with self.repository.transaction() as db:
            self._capacity(db)
            if self._stopped(db):
                raise LifecycleHold('Benchmark operator requested OFF')
            row = db.execute(
                """SELECT w.generation_id FROM ops.writer_state w
                JOIN archive.generations g USING (origin_id,generation_id)
                WHERE w.origin_id=%s AND NOT w.collector_enabled AND w.collector_session_id IS NULL
                  AND w.collector_lease_expires_at IS NULL AND g.state='collecting' AND g.hold_reason IS NULL
                  AND EXISTS (SELECT FROM archive.generations a WHERE a.origin_id=w.origin_id
                              AND a.generation_id=%s AND a.slot='A')""",
                (DISPLAY_ORIGIN, self.anchor),
            ).fetchone()
            if not row:
                raise LifecycleHold('Benchmark writer generation unavailable')
            return str(row['generation_id'])

    def renew(self, session=None, attempt=None):
        session = self.session_id if session is None else session
        if not session:
            if attempt: attempt.mark('operator','no_session')
            raise LifecycleHold('Benchmark process has no live writer')
        if attempt: attempt.mark('transaction_open')
        with self.repository.transaction() as db:
            if attempt: attempt.mark('writer_lock')
            self._lock_writer(db, attempt)
            self._capacity(db, attempt)
            if attempt: attempt.mark('off_marker')
            if self._stopped(db):
                if attempt: attempt.mark('off_marker','explicit_off')
                raise LifecycleHold('Benchmark operator requested OFF')
            if attempt: attempt.mark('guarded_update')
            row = db.execute(
                """UPDATE ops.writer_state w SET
                    collector_lease_expires_at=clock_timestamp()+(%s * interval '1 second')
                FROM archive.generations g WHERE w.origin_id=%s AND w.collector_session_id=%s
                  AND w.collector_enabled AND w.collector_lease_expires_at>clock_timestamp()
                  AND g.origin_id=w.origin_id AND g.generation_id=w.generation_id
                  AND g.state='collecting' AND g.hold_reason IS NULL
                RETURNING w.epoch,w.generation_id,w.collector_lease_expires_at""",
                (WATCH_LEASE_SECONDS, DISPLAY_ORIGIN, session),
            ).fetchone()
            if not row:
                if attempt: attempt.mark('guarded_update','update_predicates_unmatched')
                raise LifecycleHold('Benchmark lease expired, held, or transferred')
            if attempt: attempt.mark('result')
            result = dict(
                origin_id=DISPLAY_ORIGIN,
                generation_id=str(row['generation_id']),
                epoch=row['epoch'],
                lease_expires_at=row['collector_lease_expires_at'].isoformat(),
            )
            if attempt: attempt.mark('transaction_exit')
        if attempt: attempt.mark('native_complete')
        return result

    def release(self, session):
        # An old process's finally block must never switch off its successor.
        with self.repository.transaction() as db:
            if session:
                row = db.execute(
                    """UPDATE ops.writer_state SET collector_enabled=false,collector_session_id=NULL,
                    collector_lease_expires_at=NULL,epoch=epoch+1,updated_at=clock_timestamp()
                    WHERE origin_id=%s AND collector_session_id=%s RETURNING collector_enabled""",
                    (DISPLAY_ORIGIN, session),
                ).fetchone()
            else:
                row = None
            if row is None:
                row = db.execute('SELECT collector_enabled FROM ops.writer_state '
                                 'WHERE origin_id=%s FOR SHARE', (DISPLAY_ORIGIN,)).fetchone()
        if self.session_id == session:
            self.session_id = None
        return {'collector_enabled': bool(row and row['collector_enabled'])}
