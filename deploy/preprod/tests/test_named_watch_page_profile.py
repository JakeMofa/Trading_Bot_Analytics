import importlib.util,json,os,sys,unittest,uuid
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch,MagicMock
from contextlib import nullcontext
from types import SimpleNamespace
import tempfile
HERE=Path(__file__).resolve().parents[1]
REPO=HERE.parent.parent
sys.path[:0]=[str(HERE),str(HERE/'tests')]
import trial_cloud_profile as p
import trial_cloud_control as c
import linux_actions as a
from controller import DeploymentHold
from compose_render import render_config
from test_linux_actions import configuration,IMAGE
ANCHOR=str(uuid.uuid4())
class Tests(unittest.TestCase):
 def test_only_named_watch_profile_adds_exact_one_environment_flag(self):
  base=configuration(REPO)
  small=p.child_service(base,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN)
  large=p.child_service(base,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN,page_profile=p.WATCH_100)
  self.assertNotIn('TRADEBOT_PP_WATCH_PAGE_100',small['environment'])
  self.assertEqual(large['environment'].pop('TRADEBOT_PP_WATCH_PAGE_100'),'true')
  self.assertEqual(large,small)
  for origin,archive,profile in [(a.BOUNDARY_ORIGIN,False,p.WATCH_100),(a.TRIAL_ORIGIN,False,p.WATCH_100),(None,False,p.WATCH_100),(a.DISPLAY_ORIGIN,True,p.WATCH_100),(a.DISPLAY_ORIGIN,False,100),(a.DISPLAY_ORIGIN,False,'100')]:
   with self.subTest(origin=origin,profile=profile),self.assertRaises(DeploymentHold):
    p.child_service(base,ANCHOR,boundary_origin=origin,archive=archive,page_profile=profile)
 def test_worker_requires_both_named_owner_and_exact_environment(self):
  base=configuration(REPO);owner=dict(origin_id=a.DISPLAY_ORIGIN,initial_a=ANCHOR,page_profile=p.WATCH_100)
  expected=p.child_service(base,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN,page_profile=p.WATCH_100)
  files=p.boundary_files(a.DISPLAY_ORIGIN);sources={'/run/secrets/'+k:v for k,v in files.items()};sources['/run/secrets/lifecycle_dsn']=p.LOCAL_STAGED
  row=dict(State=dict(Running=True,OOMKilled=False),Config=dict(Cmd=expected['command'],User='0:0',Env=[k+'='+v for k,v in expected['environment'].items()]),HostConfig=dict(ReadonlyRootfs=True,Privileged=False,CapDrop=['ALL'],Memory=128*1024**2,MemorySwap=128*1024**2,NanoCpus=250000000,PidsLimit=64),Mounts=[dict(Destination=k,Source=v,RW=False) for k,v in sources.items()],NetworkSettings=dict(Networks={a.PROJECT+'_database':{},a.PROJECT+'_structured_probe_egress':{}}))
  with patch('structured_probe_control._sync_container',return_value=row):
   self.assertEqual(c._inspect_worker(owner,MagicMock(),base),row)
   with self.assertRaises(DeploymentHold):c._inspect_worker({k:v for k,v in owner.items() if k!='page_profile'},MagicMock(),base)
   row['Config']['Env'].append('TRADEBOT_PP_WATCH_PAGE_100_OTHER=true')
   with self.assertRaises(DeploymentHold):c._inspect_worker(owner,MagicMock(),base)
 def test_named_start_records_profile_and_passes_it_to_validated_composition(self):
  base=configuration(REPO);context=SimpleNamespace(request=SimpleNamespace(source_sha='a'*40),image=IMAGE)
  actions=MagicMock();actions.attempt_id='b'*32
  with tempfile.TemporaryDirectory() as directory:
   owner_path=Path(directory)/'owner.json'
   with patch('structured_probe_control.SYNC_STATE',owner_path),patch.object(c,'preflight',return_value=(context,actions,ANCHOR,'c'*64,base,a.DISPLAY_ORIGIN)) as preflight,patch('structured_probe_control._stage_local_secret',return_value=nullcontext()),patch.object(c,'_compose') as compose,patch.object(c,'_inspect_worker',return_value={'Id':'d'*64}),patch.object(c.Budget,'run',return_value=b'{"status": "structured_worker_ready"}\n'):
    result=c.start(Path('qualified-bundle'),page_profile=p.WATCH_100)
   owner=json.loads(owner_path.read_text());self.assertEqual(owner['page_profile'],p.WATCH_100)
   self.assertEqual(owner['origin_id'],a.DISPLAY_ORIGIN);self.assertEqual(result['page_profile'],p.WATCH_100)
   self.assertEqual(preflight.call_args.kwargs['page_profile'],p.WATCH_100)
   self.assertEqual(compose.call_args.kwargs['page_profile'],p.WATCH_100)
 def test_unknown_name_refuses_before_context_or_hosted_proof(self):
  host=SimpleNamespace(hostname='fixture-host',validate=lambda:None)
  active=dict(instance='fixture-host',state='ready_off',trial_origin=a.DISPLAY_ORIGIN)
  with patch.object(c.HostBinding,'from_marker',return_value=host),patch('transition_control._read_active',return_value=active),patch('transition_control._candidate') as candidate,patch.object(c,'boundary_writer_proof') as proof:
   with self.assertRaises(DeploymentHold):c.preflight(Path('bundle'),MagicMock(),page_profile='100')
   candidate.assert_not_called();proof.assert_not_called()
 def test_actual_rendered_profile_is_opt_in_and_keeps_all_other_limits(self):
  folder=REPO/'deploy/preprod';env={**os.environ,'PP_APP_IMAGE':IMAGE,'PP_SECRET_DIR':str(a.SECRETS),'PP_RUNTIME_SECRET_DIR':str(a.RUNTIME_SECRETS),**a.cycle_environment(ANCHOR,a.DISPLAY_ORIGIN)}
  def render(files):
   cmd=['docker','compose','--env-file','/dev/null','--profile','migration','--profile','trial_structured','--project-directory',str(folder)]
   for name in files:cmd+=['-f',str(folder/name)]
   return render_config(cmd+['config','--format','json'],env=env,timeout=15)
  basefiles=['compose.yaml','runtime.compose.yaml'];livefiles=basefiles+['runtime.live.compose.yaml','runtime.live-boundary.compose.yaml','runtime.quote-display.compose.yaml']
  base=render(basefiles);live=render(livefiles)
  child=render(livefiles+['runtime.display-structured.compose.yaml','runtime.watch-structured-100.compose.yaml'])
  p.validate_profile(base,live,child,REPO,IMAGE,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN,page_profile=p.WATCH_100)
  with self.assertRaises(DeploymentHold):p.validate_profile(base,live,child,REPO,IMAGE,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN)
  changed=deepcopy(child);changed['services']['structured_probe']['mem_limit']=str(256*1024**2)
  with self.assertRaises(DeploymentHold):p.validate_profile(base,live,changed,REPO,IMAGE,ANCHOR,boundary_origin=a.DISPLAY_ORIGIN,page_profile=p.WATCH_100)
if __name__=='__main__':unittest.main()
