"""CI phase ordering and fixture replacement without Docker, SQL or credentials."""
import ast
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
spec=importlib.util.spec_from_file_location('qualification_controller_first',HERE/'qualify_postgres.py')
q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)


class EarlyControllerFixture(unittest.TestCase):
    def exercise(self,*,same_cid=False,over_cap=False,memory_failure=False):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);events=[]
            def memory(path):
                events.append('memory')
                if memory_failure:raise RuntimeError('generated refusal')
                f=root/'fixture-pg-memory.json'
                f.write_text(json.dumps({'postgres_id':'old-cid','memory_bytes':1024**3}));f.chmod(0o600)
                return {'actual_benchmark_acceptance':False}
            import qualify_pg_memory
            def reset(*args):
                events.append('reset')
                if events.count('reset')==2:
                    self.assertTrue((root/'controller-fixture-pg-memory.receipt.json').is_file())
                    self.assertFalse((root/'fixture-pg-memory.json').exists())
            with patch.object(q,'phase',side_effect=lambda name:events.append('phase:'+name)), \
                 patch.object(q,'isolate_controller_fixture',side_effect=reset), \
                 patch.object(q,'qualify_controller',side_effect=lambda root:events.append('controller') or {'gate':'PASS'}), \
                 patch.object(q,'controller_fixture_owned',return_value=True), \
                 patch.object(qualify_pg_memory,'qualify',side_effect=memory), \
                 patch.object(q,'resource_accounting',side_effect=lambda:events.append('accounting') or {'generated_relation_bytes':65*1024**2 if over_cap else 1}), \
                 patch.object(q.f,'compose',side_effect=['old-cid','old-cid' if same_cid else 'new-cid']), \
                 patch.object(q.f,'run',return_value=json.dumps({'Memory':512*1024**2,'MemorySwap':512*1024**2})):
                try:result=q.qualify_controller_first(root,{},[])
                except RuntimeError as error:return events,error
                self.assertEqual(result[3]['controller_postgres_id'],'old-cid')
                self.assertEqual(result[3]['ordinary_postgres_id'],'new-cid')
                return events,result

    def test_controller_memory_and_accounting_precede_fresh_ordinary_reset(self):
        events,result=self.exercise()
        self.assertLess(events.index('controller'),events.index('memory'))
        self.assertLess(events.index('memory'),events.index('accounting'))
        self.assertEqual(events.count('reset'),2)
        self.assertLess(events.index('accounting'),len(events)-1)
        self.assertTrue(result[3]['fresh_default_512_fixture'])

    def test_failed_proof_or_existing_size_cap_cannot_continue_to_ordinary_tests(self):
        for options in ({'memory_failure':True},{'over_cap':True}):
            events,error=self.exercise(**options)
            self.assertIsInstance(error,RuntimeError)
            self.assertEqual(events.count('reset'),1)

    def test_reusing_mutated_container_is_refused(self):
        events,error=self.exercise(same_cid=True)
        self.assertIsInstance(error,RuntimeError)
        self.assertIn('fresh PostgreSQL',str(error))

    def test_old_ownership_reset_gate_still_precedes_every_destructive_action(self):
        with patch.dict(os.environ,{'GITHUB_ACTIONS':'false'}),patch.object(q,'runtime') as docker:
            with self.assertRaises(RuntimeError):q.isolate_controller_fixture({},[])
            docker.assert_not_called()


class BindingsAndCoverage(unittest.TestCase):
    def test_dsns_are_rebound_from_fresh_cid_and_endpoint_not_prior_environment(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(q.f,'compose',return_value='fresh-cid'), \
             patch.object(q.f,'run',return_value=json.dumps({'private':{'IPAddress':'172.30.0.9'}})), \
             patch.object(q,'qualify_watch_diagnostic_slot') as diagnostic,patch.object(q,'REDACTIONS',[]), \
             patch.dict(os.environ,{'TRADEBOT_TEST_APP_DSN':'stale-fixture'}):
            passwords={k:'generated-fixture' for k in (*q.f.ROLES,'lifecycle')}
            cid,address,dsns,env=q.bind_native_fixture(Path(folder),passwords)
            self.assertEqual((cid,address),('fresh-cid','172.30.0.9'));diagnostic.assert_called_once_with(cid)
            for key in ('APP','MIGRATOR','READER','LIFECYCLE'):
                dsn=env['TRADEBOT_TEST_'+key+'_DSN']
                self.assertIn('@172.30.0.9:5432/',dsn)
                self.assertEqual(Path(env['TRADEBOT_TEST_'+key+'_DSN_FILE']).read_text(),dsn)
            self.assertNotEqual(env['TRADEBOT_TEST_APP_DSN'],'stale-fixture')

    def test_all_original_native_discovery_and_limits_remain_after_early_qualification(self):
        text=(HERE/'qualify_postgres.py').read_text();main=text[text.index('def main():'):]
        self.assertLess(main.index('qualify_controller_first('),main.index('bind_native_fixture('))
        self.assertLess(main.index('bind_native_fixture('),main.index("phase('schema')"))
        self.assertIn('DEADLINE=time.monotonic()+600',main)
        self.assertEqual(q.APPLICATION_TEST_PHASES,(('application_lifecycle',180),('terminal_archive_recovery',90),('failed_trial_recovery',90)))
        for name in ('test_history_v2_transport_pg','test_lifetime_inventory_pg','test_metadata_fingerprint_order','test_pp20_forward_bootstrap_pg'):
            self.assertIn(name,main)
        for call in ('qualify_cloud_contract','qualify_pp_history_role','qualify_structured_receipts','qualify_pp_receipt_grants','qualify_pp_storage_policy'):
            self.assertEqual(main.count(call+'('),1)
        self.assertIn("not r.skipped and r.testsRun",main)
        self.assertIn('timeout=180',main);self.assertIn('env,timeout=90',main)
        self.assertIn("runtime_api_sse_acceptance",main)
        self.assertEqual(main.count("'docker','build'"),1)
        self.assertNotIn("phase('real_linux_controller')",main)

    def test_phase_records_are_fixed_bounded_and_do_not_modify_deadline(self):
        with patch.object(q,'DEADLINE',100),patch.object(q,'PHASE_STARTED',None), \
             patch.object(q.time,'monotonic',side_effect=[10,20,21]),patch('sys.stderr',new_callable=io.StringIO) as out:
            q.phase('schema');q.phase('runtime_services')
            self.assertEqual(q.DEADLINE,100)
            docs=[json.loads(s) for s in out.getvalue().splitlines()]
            self.assertEqual([x['event']for x in docs],['enter','exit','enter'])
            self.assertTrue(all(set(x)<= {'scope','phase','event','remaining_s','elapsed_s','result'} for x in docs))
            with self.assertRaises(ValueError):q.phase('private arbitrary input')

if __name__=='__main__':unittest.main()
