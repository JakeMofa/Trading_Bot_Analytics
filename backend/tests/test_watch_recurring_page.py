"""The opt-in applies only to verified Benchmark watch pages. No external services."""
import json
from contextlib import ExitStack, redirect_stdout
from copy import deepcopy
from io import StringIO
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from postgres.archive_codec import ArchiveIntegrityError, ArchiveLimit, ArchiveUnavailable
from postgres.cloud_origin_binding import BOUNDARY_ORIGIN, DISPLAY_ORIGIN, WatchRecurringPage, cloud_binding
from postgres.history_v2_transport import HistoryV2PostgresTransport
from postgres.lifecycle import LifecycleHold
from postgres.pp_structured_drain import DrainLimits, drain_bounded
from postgres.pp_structured_probe import check_environment
from postgres.pp_structured_service import RECURRING_LIMITS, failure_context
import test_pp_structured_drain as fixture
import postgres.pp_structured_service as service


class WatchRecurringPageTests(unittest.TestCase):
    profile = WatchRecurringPage.UP_TO_100

    def environment(self):
        return dict(TRADEBOT_ENVIRONMENT='preprod', TRADEBOT_DATA_MODE='pp_live',
                    TRADEBOT_ORIGIN_ID=DISPLAY_ORIGIN, TRADEBOT_PP_STRUCTURED_RECURRING='true',
                    TRADEBOT_PP_BOUNDARY_STRUCTURED='true', TRADEBOT_PP_RETAIN_REVISIONS='true',
                    TRADEBOT_PP_SYNC_BARRIERS='true', TRADEBOT_PP_REUSE_HISTORY_SESSION='true',
                    TRADEBOT_DATABASE_DSN_FILE='/run/secrets/lifecycle_dsn')

    def test_watch_flag_is_fail_closed_for_every_other_profile(self):
        env = self.environment()
        flag = 'TRADEBOT_PP_WATCH_PAGE_100'
        self.assertIsNone(check_environment(env, recurring=True, origin_id=DISPLAY_ORIGIN))
        env[flag] = 'true'
        self.assertIs(check_environment(env, recurring=True, origin_id=DISPLAY_ORIGIN), self.profile)
        self.assertEqual(RECURRING_LIMITS.max_cycle_rows, 50)
        self.assertEqual(DrainLimits().max_cycle_rows, 25)
        for override in ({flag:'1'}, {flag:'True'}, {flag:100}, {flag:True}, {flag:100.0},
                         {'TRADEBOT_PP_REUSE_HISTORY_SESSION':'false'}, {'TRADEBOT_PP_SYNC_BARRIERS':'false'},
                         {'TRADEBOT_PP_RETAIN_REVISIONS':'false'}, {'TRADEBOT_PP_STRUCTURED_ONE_SHOT':'true'},
                         {'TRADEBOT_PP_STRUCTURED_RECURRING':'false'}, {'TRADEBOT_ORIGIN_ID':BOUNDARY_ORIGIN}):
            with self.subTest(override=override), self.assertRaises((LifecycleHold, ValueError)):
                check_environment(env|override, recurring=True, origin_id=override.get('TRADEBOT_ORIGIN_ID',DISPLAY_ORIGIN))
        one_shot = dict(env, TRADEBOT_ORIGIN_ID=fixture.ORIGIN, TRADEBOT_PP_STRUCTURED_RECURRING='false',
                        TRADEBOT_PP_STRUCTURED_ONE_SHOT='true')
        with self.assertRaises(LifecycleHold):
            check_environment(one_shot, origin_id=fixture.ORIGIN)
        with self.assertRaises(LifecycleHold):
            drain_bounded(fixture.Repository(), Mock(), execute=True, limits=self.profile, origin_id=BOUNDARY_ORIGIN)
        for n in (51, 100, 101, True, 100.0):
            with self.subTest(rows=n), self.assertRaises(ValueError):
                DrainLimits(max_cycle_rows=n)

    def test_service_passes_named_opt_in_to_both_layers_and_keeps_ready_marker(self):
        env = self.environment() | {'TRADEBOT_PP_WATCH_PAGE_100':'true'}
        with ExitStack() as stack:
            stack.enter_context(patch.dict(service.os.environ, env, clear=True))
            for name in ('require_trial_files','validate_schema','private_dsn','LifecycleRepository',
                         'ReusablePPHistoryConnectionFactory'):
                stack.enter_context(patch.object(service,name))
            stack.enter_context(patch.object(service.signal,'signal'))
            connect = stack.enter_context(patch.object(service,'connect'))
            connect.return_value.__enter__.return_value.execute.return_value.fetchone.return_value = {
                'login':'tradebot_lifecycle'}
            t = stack.enter_context(patch.object(service,'HistoryV2PostgresTransport'))
            drain = stack.enter_context(patch.object(service,'drain_bounded'))
            def run_page(page, stop, emit, page_rows):
                page()
                self.assertEqual(page_rows,100)
                return 0
            stack.enter_context(patch.object(service,'supervise',side_effect=run_page))
            with redirect_stdout(StringIO()) as output:
                self.assertEqual(service.main(),0)
            self.assertIs(drain.call_args.kwargs['limits'],self.profile)
            self.assertEqual(drain.call_args.kwargs['origin_id'],DISPLAY_ORIGIN)
            drain.call_args.args[1](fixture.A, timeout_seconds=20)
            self.assertIs(t.call_args.kwargs['watch_profile'],self.profile)
            self.assertTrue(t.call_args.kwargs['retain_revisions'] and t.call_args.kwargs['sync_barriers'])
            self.assertEqual(json.loads(output.getvalue().splitlines()[-1]),{'status':'structured_worker_ready'})

    @patch.object(fixture,'ORIGIN',DISPLAY_ORIGIN)
    def test_missing_transport_marker_rejects_before_cloud_io(self):
        transport = fixture.Transport()
        with self.assertRaises(LifecycleHold):
            drain_bounded(fixture.Repository(),lambda *a,**k:transport,execute=True,
                          origin_id=DISPLAY_ORIGIN,limits=self.profile)
        self.assertEqual(transport.calls,[])

    def test_synchronized_transport_requires_the_same_scope_on_both_operations(self):
        factory = Mock()
        role = cloud_binding(DISPLAY_ORIGIN)
        kw = dict(origin_id=DISPLAY_ORIGIN, generation_id=fixture.B, expected_database='postgres',
                  expected_role=role.writer_role, retain_revisions=True, sync_barriers=True)
        for changes in ({'expected_role':role.reader_role}, {'retain_revisions':False}, {'sync_barriers':False},
                        {'origin_id':BOUNDARY_ORIGIN,'expected_role':cloud_binding(BOUNDARY_ORIGIN).writer_role}):
            with self.subTest(changes=changes), self.assertRaises((ArchiveIntegrityError, ValueError)):
                HistoryV2PostgresTransport(factory, **(kw|changes), watch_profile=self.profile)
        for scalar in (100,100.0,True,'100','true'):
            with self.subTest(scalar=scalar), self.assertRaises(ArchiveIntegrityError):
                HistoryV2PostgresTransport(factory,**kw,watch_profile=scalar)
        for config, count in (({},51), ({'watch_profile':self.profile},101)):
            t = HistoryV2PostgresTransport(factory, **kw, **config)
            with self.assertRaises(ArchiveLimit):
                t.put_structured([{}]*count, timeout_seconds=4)
            with self.assertRaises(ArchiveLimit):
                t.read_structured_authenticated([{}]*count,max_bytes=262144,timeout_seconds=4)
        t = HistoryV2PostgresTransport(factory, **kw, watch_profile=self.profile)
        with self.assertRaises(ArchiveLimit):
            t.read_structured_authenticated([],max_bytes=262145,timeout_seconds=4)
        factory.assert_not_called()

    @patch.object(fixture,'ORIGIN',DISPLAY_ORIGIN)
    def test_tail_corruption_or_unavailable_readback_cannot_ack_then_retry_converges(self):
        start = datetime(2026, 11, 18, tzinfo=timezone.utc)
        for failure in ('corrupt','missing','reversed','unavailable'):
            with self.subTest(failure=failure):
                repo, transport = fixture.Repository(), fixture.Transport()
                rows = [fixture.price(i,fixture.B) for i in range(1,102)]
                for row in rows:
                    stamp = start + timedelta(seconds=row['id'])
                    row['payload'].update(source_time=stamp.isoformat(),received_at=stamp.isoformat(),
                                          available_at=stamp.isoformat(),source_epoch=str(int(stamp.timestamp())))
                repo.rows = {fixture.A:[],fixture.B:deepcopy(rows)}
                transport.watch_profile = self.profile
                def run():
                    return drain_bounded(repo, lambda *a, **k:transport, execute=True, origin_id=DISPLAY_ORIGIN,
                                         limits=self.profile)
                real_read = transport.read_structured_authenticated
                def bad(records, **kwargs):
                    value = real_read(records, **kwargs)
                    if failure=='unavailable':
                        raise ArchiveUnavailable('local fixture refusal')
                    if failure=='corrupt':
                        value[99]['payload']['price']='altered'
                    elif failure=='missing':
                        value.pop(97)
                    else:
                        value[95:]=reversed(value[95:])
                    return value
                with patch.object(transport,'read_structured_authenticated',bad), self.assertRaises(
                        (ArchiveIntegrityError,ArchiveUnavailable)) as held:
                    run()
                self.assertEqual(failure_context(held.exception,100)['page_rows'],100)
                self.assertNotIn('page_rows',failure_context(held.exception,50))
                self.assertEqual(repo.acknowledged,[])
                self.assertEqual(transport.remote,rows[:100])
                self.assertEqual(run()['acknowledged'],100)
                self.assertEqual(run()['acknowledged'],1)
                self.assertEqual(repo.acknowledged,list(range(1,102)))
