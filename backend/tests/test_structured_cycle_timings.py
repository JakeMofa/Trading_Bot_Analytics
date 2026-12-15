"""Optional archive diagnostics preserve the real cycle's ACK boundary."""
import unittest
from unittest.mock import patch,Mock
from test_active_structured import Repository,Transport,price,ORIGIN,GENERATION
from postgres.active_structured import ActiveStructuredWorker
from postgres.archive_codec import ArchiveIntegrityError
from postgres.pp_structured_service import measured_page,timing_context,supervise

class Timings(unittest.TestCase):
    def cycle(self,repo,transport):
        return ActiveStructuredWorker(repo,transport,origin_id=ORIGIN).cycle(GENERATION)

    def test_verified_cycle_has_disjoint_fixed_stages_and_bounded_identity(self):
        repo,transport=Repository([price(1,1)]),Transport()
        result=measured_page(lambda:self.cycle(repo,transport))
        self.assertEqual(transport.calls,['put','read'])
        self.assertEqual(repo.acknowledged,[1])
        fields=timing_context(result)
        self.assertEqual(set(fields['stage_timings']),{'local_prepare','cloud_import','cloud_readback','local_ack','after_local_ack'})
        self.assertEqual(fields['page_rows'],1)
        self.assertEqual(fields['first_outbox_id'],1)
        self.assertGreater(fields['logical_page_bytes'],0)
        for row in fields['stage_timings'].values():
            self.assertEqual(row['calls'],1)
            self.assertGreaterEqual(row['wall_seconds'],0)
            self.assertGreaterEqual(row['client_process_cpu_seconds'],0)

    def test_corrupt_readback_never_acks_and_keeps_same_exception(self):
        repo,transport=Repository([price(1,1)]),Transport();transport.corrupt=True
        with self.assertRaises(ArchiveIntegrityError) as caught:
            measured_page(lambda:self.cycle(repo,transport))
        self.assertEqual(repo.acknowledged,[])
        self.assertEqual(caught.exception.structured_phase,'cloud_readback')
        fields=timing_context(caught.exception)
        self.assertIn('cloud_readback',fields['stage_timings'])
        self.assertNotIn('local_ack',fields['stage_timings'])

    def test_clock_failure_does_not_change_verified_ack(self):
        repo,transport=Repository([price(1,1)]),Transport()
        with patch('postgres.active_structured.time.process_time',side_effect=RuntimeError('private text')):
            result=measured_page(lambda:self.cycle(repo,transport))
        self.assertEqual(repo.acknowledged,[1])
        self.assertEqual(timing_context(result),{})

    def test_measured_readback_unavailable_retries_without_masking_or_ack(self):
        repo,transport=Repository([price(1,1)]),Transport();transport.fail_read=True
        stop,emit=Mock(),Mock();stop.is_set.side_effect=[False,True]
        self.assertEqual(supervise(lambda:measured_page(lambda:self.cycle(repo,transport)),stop,emit),0)
        self.assertEqual(repo.acknowledged,[])
        stop.wait.assert_called_once_with(1)
        event=emit.call_args.args[0]
        self.assertEqual((event['status'],event['reason'],event['phase']),
                         ('retry','archive_unavailable','cloud_readback'))
        self.assertEqual((event['first_outbox_id'],event['last_outbox_id'],event['page_rows']),(1,1,1))
        self.assertIn('cloud_readback',event['stage_timings'])
        self.assertNotIn('local_ack',event['stage_timings'])

    def test_measured_integrity_failure_holds_without_masking_or_ack(self):
        repo,transport=Repository([price(1,1)]),Transport();transport.corrupt=True
        stop,emit=Mock(),Mock();stop.is_set.return_value=False
        self.assertEqual(supervise(lambda:measured_page(lambda:self.cycle(repo,transport)),stop,emit),1)
        self.assertEqual(repo.acknowledged,[])
        stop.wait.assert_not_called()
        event=emit.call_args.args[0]
        self.assertEqual((event['status'],event['reason'],event['phase']),
                         ('hold','archive_integrity','cloud_readback'))
        self.assertEqual((event['first_outbox_id'],event['last_outbox_id'],event['page_rows']),(1,1,1))
        self.assertIn('cloud_readback',event['stage_timings'])
        self.assertNotIn('local_ack',event['stage_timings'])

    def test_untrusted_diagnostics_are_numeric_allowlist_only(self):
        bad={'stage_timings':{'private':{'secret':'not emitted'},'cloud_import':{'calls':1,'wall_seconds':float('nan'),'client_process_cpu_seconds':0}}}
        self.assertEqual(timing_context(bad),{})
        self.assertEqual(timing_context({'stage_timings':{'private':'never emitted'}}),{})

if __name__=='__main__':unittest.main()
