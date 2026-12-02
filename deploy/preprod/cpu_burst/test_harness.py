import json,os,sys,unittest
from pathlib import Path
from unittest.mock import patch
import qualify as q
import worker as w
class Safety(unittest.TestCase):
 def test_trace_is_identical_three_source_and_bounded(self):
  rows=w.trace();self.assertEqual(len(rows),200);self.assertEqual(rows,w.trace())
  self.assertEqual({r['event']['source'] for r in rows},{'coinbase','polymarket_us','robinhood_crypto'})
  self.assertEqual(len({r['event']['event_id'] for r in rows}),200)
  self.assertEqual(sorted(r['due_seconds'] for r in rows),[r['due_seconds'] for r in rows]);self.assertLess(rows[-1]['due_seconds'],8)
 def test_non_CI_and_real_host_cannot_touch_docker(self):
  with patch.object(q.sys,'platform','darwin'),patch.object(q,'call') as call,self.assertRaises(RuntimeError):q.require_host()
  call.assert_not_called()
  with patch.object(q.sys,'platform','linux'),patch.object(q.os,'geteuid',return_value=0),patch.dict(os.environ,{'GITHUB_ACTIONS':'true'}),patch.object(q.os.path,'lexists',return_value=True),patch.object(q,'call') as call,self.assertRaises(RuntimeError):q.require_host()
  call.assert_not_called()
 def test_only_github_hosted_local_unix_docker_is_allowed(self):
  from contextlib import ExitStack
  for endpoint,accepted in [('unix:///var/run/docker.sock',True),('unix:///run/docker.sock',True),('ssh://remote',False),('tcp://127.0.0.1:2375',False),('unix:///tmp/unreviewed.sock',False)]:
   with self.subTest(endpoint=endpoint),ExitStack() as st:
    st.enter_context(patch.object(q.sys,'platform','linux'));st.enter_context(patch.object(q.os,'geteuid',return_value=0));st.enter_context(patch.dict(os.environ,{'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted'},clear=True));st.enter_context(patch.object(q.os.path,'lexists',return_value=False));st.enter_context(patch.object(q.os,'sched_getaffinity',return_value={0,1},create=True));run=st.enter_context(patch.object(q,'call',side_effect=[json.dumps(endpoint).encode(),b'"linux"']))
    if accepted:self.assertEqual(q.require_host(),'0,1')
    else:
     with self.assertRaisesRegex(RuntimeError,'local_docker'):q.require_host()
     self.assertEqual(run.call_count,1)
 def test_environment_override_or_selfhosted_refuses_before_docker(self):
  for extra in [{'RUNNER_ENVIRONMENT':'self-hosted'},{'DOCKER_CONFIG':'/tmp/elsewhere'},{'DOCKER_HOST':''},{'DOCKER_CONTEXT':'default'}]:
   with self.subTest(extra=extra),patch.object(q.sys,'platform','linux'),patch.object(q.os,'geteuid',return_value=0),patch.dict(os.environ,{'GITHUB_ACTIONS':'true','RUNNER_ENVIRONMENT':'github-hosted',**extra},clear=True),patch.object(q.os.path,'lexists',return_value=False),patch.object(q,'call') as call:
    with self.assertRaises(RuntimeError):q.require_host()
    call.assert_not_called()
 def test_client_exit_race_accepts_only_proven_normal_exit(self):
  from copy import deepcopy
  ident='a'*64
  running={'Id':ident,'RestartCount':0,'State':{'Status':'running','Running':True,'ExitCode':0,'OOMKilled':False,'Dead':False}}
  finished=deepcopy(running);finished['State'].update(Status='exited',Running=False)
  with patch.object(q,'call',side_effect=[json.dumps([running]).encode(),json.dumps([finished]).encode()]),patch.object(q,'kernel',side_effect=FileNotFoundError):
   sample,state=q.client_sample('generated',ident);self.assertIsNone(sample);self.assertEqual(state['Status'],'exited')
  for changed in ['alive','restart','failed','oom','identity']:
   bad=deepcopy(finished)
   if changed=='alive':bad=deepcopy(running)
   elif changed=='restart':bad['RestartCount']=1
   elif changed=='failed':bad['State']['ExitCode']=1
   elif changed=='oom':bad['State']['OOMKilled']=True
   else:bad['Id']='b'*64
   with self.subTest(changed=changed),patch.object(q,'call',side_effect=[json.dumps([running]).encode(),json.dumps([bad]).encode()]),patch.object(q,'kernel',side_effect=FileNotFoundError),self.assertRaises(RuntimeError):q.client_sample('generated',ident)
 def test_actual_CPU_memory_and_no_swap_are_enforced(self):
  quarter={'cpu.max':'25000 100000','memory.max':'100663296','memory.swap.max':'0','memory.swap.current':'0'}
  self.assertTrue(q.verify_profile(quarter,'quarter'))
  self.assertTrue(q.verify_profile(quarter|{'cpu.max':'50000 100000'},'half'))
  self.assertTrue(q.verify_profile(quarter|{'cpu.max':'100000 100000','memory.max':'1073741824'},'postgres'))
  for update in [{'cpu.max':'max 100000'},{'cpu.max':'50000 100000'},{'cpu.max':'24999 100000'},{'cpu.max':'25000 0'},{'cpu.max':'0 100000'},{'cpu.max':'25000.0 100000'},{'memory.max':'max'},{'memory.max':'1073741824'},{'memory.swap.max':'max'},{'memory.swap.max':'1024'},{'memory.swap.current':'1'},{'cpu.max':True}]:
   with self.subTest(update=update),self.assertRaises(RuntimeError):q.verify_profile(quarter|update,'quarter')
  with self.assertRaises(RuntimeError):q.verify_profile({},'quarter')
  with self.assertRaises(RuntimeError):q.verify_profile(quarter,'unknown')
 def test_cleanup_refuses_foreign_resource(self):
  import subprocess
  fake=subprocess.CompletedProcess([],0,b'[{"Config":{"Labels":{"generated.cpu-burst-owner":"foreign"}}}]')
  with patch.object(q.subprocess,'run',return_value=fake),patch.object(q,'call') as call,self.assertRaises(RuntimeError):q.remove('container','generated-name','mine')
  call.assert_not_called()
 def test_failure_evidence_keeps_typed_outcome_without_arbitrary_logs(self):
  data=[{'RestartCount':0,'State':{'Status':'exited','ExitCode':2,'OOMKilled':False}}]
  with patch.object(q,'owned',return_value=True),patch.object(q,'call',side_effect=[json.dumps(data).encode(),b'{"worker_error":"AssertionError","other":"not copied"}']):
   self.assertEqual(q.failed_client_evidence('generated','token'),{'available':True,'status':'exited','exit_code':2,'oom_killed':False,'restart_count':0,'worker_error':'AssertionError'})
  with patch.object(q,'owned',return_value=True),patch.object(q,'call',side_effect=[json.dumps(data).encode(),b'{"worker_error":"unreviewed message with spaces"}']):
   self.assertNotIn('worker_error',q.failed_client_evidence('generated','token'))
 def test_source_manifest_is_exact_frozen_export(self):
  import hashlib
  data=json.loads((q.HERE/'source-hashes.json').read_text());self.assertEqual(data['source'],w.SOURCE)
  for f,h in data['files'].items():self.assertEqual(hashlib.sha256((q.HERE/'source'/f).read_bytes()).hexdigest(),h)
 @unittest.skipUnless(os.getenv('CPU_BURST_NATIVE')=='1','explicit disposable native smoke only')
 def test_actual_three_source_store_trace_native_smoke_no_CPU_claim(self):
  sys.path[:0]=[str(q.HERE/'source/backend/tests'),str(q.HERE/'source/backend')]
  from test_pp_initial_trial_drain import InitialSealNative as Pg
  from postgres.lifecycle import LifecycleRepository
  from postgres.connection import connect
  import psycopg,uuid
  Pg.setUpClass()
  try:
   def seed():
    repo=LifecycleRepository(lambda:connect(Pg.lifecycle_dsn))
    with patch('postgres.lifecycle.uuid.uuid4',return_value=uuid.UUID(w.GEN)):repo.bootstrap(w.ORIGIN)
    with Pg.admin() as db:
     db.execute("UPDATE ops.writer_state SET collector_enabled=true,collector_session_id=%s,collector_lease_expires_at=clock_timestamp()+interval '10 minutes' WHERE origin_id=%s",(w.OWNER,w.ORIGIN))
     db.execute("INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at) SELECT %s,%s,'generated.fixture',n::text,repeat('a',64),jsonb_build_object('generated',true),%s FROM generate_series(1,1951)n",(w.ORIGIN,w.GEN,w.T0))
   with patch.object(w,'prepare',seed),patch.object(w,'_dsn',side_effect=lambda role:f'host={Pg.socket} user={role} dbname=tradebot_pp'):result=w.run()
   self.assertEqual(result['rows'],200);self.assertEqual(result['physical_pids'],3)
   (q.HERE/'native-worker-smoke.json').write_text(json.dumps(result,indent=2))
  finally:Pg.tearDownClass()
if __name__=='__main__':unittest.main()
