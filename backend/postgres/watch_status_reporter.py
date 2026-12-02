"""One best-effort recorder for the fenced session's latest effective feed states."""
import asyncio
import logging

from psycopg import Error as PostgresError

from . import benchmark_telemetry as metrics

LOG = logging.getLogger(__name__)


class EffectiveStatusReporter:
    def __init__(self, store, write, *, retry_min):
        self.store = store
        self.write = write
        self.retry_min = retry_min
        # Keys come only from the supervisor's fixed component registry.
        self.pending = {}
        self.changed = asyncio.Event()

    def set(self, component, state):
        self.pending[component] = state
        metrics.pending_effective(self.pending)
        self.changed.set()

    async def run(self):
        delay = self.retry_min
        while True:
            if not self.pending:
                self.changed.clear()
                await self.changed.wait()
            component = next(iter(self.pending))
            state = self.pending[component]
            try:
                await asyncio.to_thread(self.write, self.store, component, state)
            except PostgresError as error:
                # No data/authority operation is retried here. Redact driver messages.
                LOG.warning('pp_feed_status_unconfirmed component=%s state=%s error=%s sqlstate=%s retry_s=%s',
                            component, state, type(error).__name__, error.sqlstate, delay)
                # Give other pending components the next attempt.
                self.pending[component] = self.pending.pop(component)
                await asyncio.sleep(delay)
                delay = min(60, delay * 2)
            else:
                delay = self.retry_min
                if self.pending[component] == state:
                    del self.pending[component]
                    metrics.pending_effective(self.pending)
