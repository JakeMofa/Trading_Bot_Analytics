"""Low-cardinality private operator diagnostics. No new SQL or authority."""
import logging
import time

from psycopg import Error, OperationalError

from .connection import EnvironmentMismatch
from .watch_connections import LocalAdmissionBusy
from .watch_control import ControlBusy


PHASES=frozenset({'operator','control','transaction_open','writer_lock','disk','pending','off_marker',
                  'guarded_update','result','transaction_exit','native_complete'})
REASONS=frozenset({'no_session','lane_closed','lane_stopping','lane_occupied','admission_deadline',
                   'confirmation_deadline','timeout_unconfirmed','writer_missing','filesystem_reserve',
                   'filesystem_sample_unavailable','filesystem_guard_unknown','pending_cap_changed','pending_cap_reached',
                   'explicit_off','update_predicates_unmatched','local_slot_unavailable','database_identity',
                   'db_lock_unavailable','db_query_cancelled','db_connections','db_privilege','db_readonly',
                   'db_serialization','db_deadlock','db_shutdown','db_auth','db_connection','db_other',
                   'db_operational','unknown'})
SQL_REASONS={'55P03':'db_lock_unavailable','57014':'db_query_cancelled','53300':'db_connections',
             '42501':'db_privilege','25006':'db_readonly','40001':'db_serialization','40P01':'db_deadlock',
             '57P01':'db_shutdown','28P01':'db_auth','28000':'db_auth','08006':'db_connection',
             '08003':'db_connection','08001':'db_connection'}


class Attempt:
    def __init__(self):
        self.started=time.monotonic()
        self.position=('control',None)

    def mark(self, phase, reason=None):
        # Atomic immutable tuple publication between the control worker and
        # event-loop caller. A deadline samples only the last observed position.
        self.position=(phase,reason)

    def report(self,error):
        phase,reason=self.position
        if isinstance(error,ControlBusy):
            reason=error.renew_reason
            if reason != 'confirmation_deadline':
                phase='control'
        elif isinstance(error,TimeoutError):
            reason='timeout_unconfirmed'
        elif isinstance(error,LocalAdmissionBusy):
            reason='local_slot_unavailable'
        elif isinstance(error,EnvironmentMismatch):
            reason='database_identity'
        elif isinstance(error,Error):
            reason=SQL_REASONS.get(error.sqlstate,'db_operational' if isinstance(error,OperationalError) else 'db_other')
        if type(phase) is not str or phase not in PHASES:
            phase='operator'
        if type(reason) is not str or reason not in REASONS:
            reason='unknown'
        logging.getLogger(__name__).warning('pp_watch_renew_refused phase=%s reason=%s elapsed_ms=%d',
            phase,reason,int(min(60000,max(0,(time.monotonic()-self.started)*1000))))
