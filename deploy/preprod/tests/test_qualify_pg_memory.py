"""Fixed-category native CI failure diagnostics; never contact Docker or PG."""
import io,json,os,tempfile
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import qualify_pg_memory as q
from controller import DeploymentHold


class MemoryQualificationDiagnostics(unittest.TestCase):
    def test_identity_diagnostics_distinguish_order_from_changed_mount_without_values(self):
        row=dict(State=dict(Pid=1,StartedAt='private'),RestartCount=0,
                 Config={'private':'value'},Mounts=[{'Destination':'/a'},{'Destination':'/b'}])
        changed=row|{'Mounts':list(reversed(row['Mounts']))}
        facts=q._identity_facts(row,changed,True,True)
        self.assertFalse(facts['mount_order_equal']);self.assertTrue(facts['mount_members_equal'])
        self.assertTrue(all(type(v) is bool for v in facts.values()))
        changed=row|{'Mounts':[{'Destination':'/a'},{'Destination':'/different'}]}
        self.assertFalse(q._identity_facts(row,changed,True,True)['mount_members_equal'])

    def call(self, work):
        with patch.object(q,'_qualify',side_effect=work),patch('sys.stderr',new_callable=io.StringIO) as output:
            try: result=q.qualify('/not-executed')
            except BaseException as error: result=error
            records=[json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(records),1)
        return result,records[0]

    def test_original_failure_is_preserved_with_stage_not_exception_payload(self):
        failure=DeploymentHold('child_deadline_exceeded')
        def work(root,diagnostic):
            diagnostic.stage('recovery');raise failure
        result,record=self.call(work)
        self.assertIs(result,failure)
        self.assertEqual((record['stage'],record['reason'],record['result']),
                         ('recovery','child_deadline_exceeded','FAIL'))

    def test_arbitrary_messages_and_private_arguments_never_enter_record(self):
        for failure in (RuntimeError('password=private /secret/path SELECT payload'),
                        DeploymentHold('password_private'),KeyError('private-key')):
            def work(root,diagnostic):
                diagnostic.stage('increased_compose');raise failure
            result,record=self.call(work)
            self.assertIs(result,failure)
            self.assertEqual(record['reason'],'unclassified_failure')
            self.assertNotIn('private',json.dumps(record))
            self.assertNotIn('SELECT',json.dumps(record))

    def test_success_keeps_actual_qualification_result_unchanged(self):
        proof={'actual_benchmark_acceptance':False}
        def work(root,diagnostic):diagnostic.stage('final_identity');return proof
        result,record=self.call(work)
        self.assertIs(result,proof);self.assertEqual(record['result'],'PASS')
        self.assertEqual(record['reason'],'none')

    def test_fixed_phase_clock_and_logging_failure_do_not_mask_refusal(self):
        times=iter((1.,2.,5.));d=q._Diagnostic(clock=lambda:next(times))
        d.stage('quota_update')
        with patch('sys.stderr',new_callable=io.StringIO) as out:d.report(DeploymentHold('child_failed'))
        r=json.loads(out.getvalue());self.assertEqual((r['elapsed_s'],r['stage_elapsed_s']),(4.,3.))
        with self.assertRaises(ValueError):d.stage('private-input')
        failure=DeploymentHold('child_failed')
        with patch.object(q,'_qualify',side_effect=failure),patch('builtins.print',side_effect=OSError('logging')):
            with self.assertRaises(DeploymentHold) as caught:q.qualify('unused')
        self.assertIs(caught.exception,failure)


class QualificationBoundary(unittest.TestCase):
    def test_non_ci_non_root_and_marked_hosts_refuse_before_docker(self):
        with tempfile.TemporaryDirectory() as folder:
            marker=Path(folder)/'host.json'
            for ci,uid,marked in (('false',0,False),('true',1000,False),('true',0,True)):
                if marked:marker.touch()
                with self.subTest(ci=ci,uid=uid,marked=marked), \
                     patch.dict(os.environ,{'GITHUB_ACTIONS':ci}), \
                     patch.object(q.os,'geteuid',return_value=uid), \
                     patch.object(q.foundation,'MARKER',marker), \
                     patch.object(q,'LinuxActions') as actions,patch.object(q,'Budget') as budget:
                    with self.assertRaisesRegex(DeploymentHold,'isolated_memory_ci_required'):
                        q.qualify(Path(folder)/'does-not-exist')
                    actions.assert_not_called();budget.assert_not_called()


if __name__=='__main__':unittest.main()
