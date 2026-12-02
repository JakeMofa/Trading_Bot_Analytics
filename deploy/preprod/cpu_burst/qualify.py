"""Explicit owned-only Linux CI experiment. No deployment, remote DSN or host quota API."""
import argparse,hashlib,json,os,subprocess,sys,tempfile,time,uuid
from pathlib import Path
HERE=Path(__file__).resolve().parent
PG='postgres:17.12-bookworm@sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536'
PY='python:3.12-slim-bookworm@sha256:935c3c5b12357a7e10caa9c1e6ca5692344d97cf229832ef584be2cec9fc03df'
SOURCE='d5e188fa6a637baf8ba795651a8132bf03242fb5'
LABEL='generated.cpu-burst-owner'
def call(args,timeout=30):
 p=subprocess.run(args,capture_output=True,timeout=timeout)
 if p.returncode or len(p.stdout)>2*1024**2:raise RuntimeError('owned_fixture_child_failed')
 return p.stdout

def require_host():
 if (sys.platform!='linux' or os.geteuid()!=0 or os.getenv('GITHUB_ACTIONS')!='true'
     or os.getenv('RUNNER_ENVIRONMENT')!='github-hosted'):raise RuntimeError('disposable_root_linux_CI_required')
 if any(os.path.lexists(p) for p in ['/etc/tradebot','/var/lib/tradebot-pp','/etc/tradebot/preprod-host.json','/etc/tradebot/production-host.json']):raise RuntimeError('real_host_forbidden')
 if any(k in os.environ for k in ['DOCKER_HOST','DOCKER_CONTEXT','DOCKER_CONFIG']):raise RuntimeError('external_docker_context_forbidden')
 endpoint=json.loads(call(['docker','context','inspect','--format','{{json .Endpoints.docker.Host}}']))
 if endpoint not in ('unix:///var/run/docker.sock','unix:///run/docker.sock'):raise RuntimeError('local_docker_unix_endpoint_required')
 if json.loads(call(['docker','info','--format','{{json .OSType}}']))!='linux':raise RuntimeError('linux_daemon_required')
 cpus=sorted(os.sched_getaffinity(0))[:2]
 if len(cpus)!=2:raise RuntimeError('two_CPUs_required')
 return ','.join(map(str,cpus))
def owned(kind,name,token):
 args=['docker']+([] if kind=='container' else [kind])+['inspect',name]
 p=subprocess.run(args,capture_output=True,timeout=5)
 if p.returncode:
  if any(v in p.stderr.decode('utf8','replace') for v in ['No such object','No such container','No such network','No such image']):return False
  raise RuntimeError('fixture_cleanup_identity_unavailable')
 data=json.loads(p.stdout)[0];labels=data.get('Config',{}).get('Labels',{}) if kind!='network' else data.get('Labels',{})
 if labels.get(LABEL)!=token:raise RuntimeError('fixture_ownership_mismatch')
 return True

def remove(kind,name,token):
 if owned(kind,name,token):call(['docker']+(['rm','-f','-v'] if kind=='container' else [kind,'rm'])+[name],20)
def kernel(name):
 c=json.loads(call(['docker','inspect',name]))[0];pid=c['State']['Pid'];assert pid>0
 p=Path('/proc')/str(pid);g=next(l[3:].lstrip('/') for l in (p/'cgroup').read_text().splitlines() if l.startswith('0::'))
 cg=Path('/sys/fs/cgroup')/g
 return {'at_monotonic':time.monotonic(),'pid':pid,'id':c['Id'],'cgroup_inode':cg.stat().st_ino,'start':(p/'stat').read_text().split(') ')[1].split()[19],**{f:(cg/f).read_text()[:16384] for f in ['cpu.max','cpu.stat','cpu.pressure','memory.current','memory.max','memory.swap.max','memory.swap.current','memory.events.local','memory.pressure','io.stat','io.pressure']}}

def verify_profile(value,profile):
 if (not isinstance(value,dict) or any(type(value.get(k)) is not str for k in ['cpu.max','memory.max','memory.swap.max','memory.swap.current'])):raise RuntimeError('invalid_generated_profile_observation')
 if profile not in ('postgres','quarter','half'):raise RuntimeError('unknown_generated_profile')
 parts=value['cpu.max'].split()
 if len(parts)!=2 or not all(p.isdigit() for p in parts):raise RuntimeError('actual_cpu_profile_mismatch')
 quota,period=map(int,parts);divisor={'postgres':1,'quarter':4,'half':2}[profile]
 if not 0<quota<=period or quota*divisor!=period:raise RuntimeError('actual_cpu_profile_mismatch')
 memory=1073741824 if profile=='postgres' else 100663296
 if value['memory.max'].strip()!=str(memory):raise RuntimeError('actual_memory_profile_mismatch')
 if value['memory.swap.max'].strip()!='0' or value['memory.swap.current'].strip()!='0':raise RuntimeError('actual_no_swap_profile_mismatch')
 return True

def host_counters():
 vm={p[0]:int(p[1]) for l in Path('/proc/vmstat').read_text().splitlines() if len(p:=l.split())==2 and p[1].isdigit()}
 available=next(int(l.split()[1]) for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))
 return {'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'mem_available_kib':available,**{k:vm[k] for k in ['pswpin','pswpout','oom_kill']}}

def inspect_client(name,expected_id):
 c=json.loads(call(['docker','inspect',name]))[0]
 if c['Id']!=expected_id or c['RestartCount']!=0:raise RuntimeError('fixture_client_identity_changed')
 return c

def normal_exit(c):
 state=c['State']
 return (state['Status']=='exited' and state['Running'] is False and state['ExitCode']==0
         and state['OOMKilled'] is False and state['Dead'] is False)

def client_sample(name,expected_id):
 c=inspect_client(name,expected_id)
 if not c['State']['Running']:
  if normal_exit(c):return None,c['State']
  raise RuntimeError('generated_worker_non_normal_exit')
 try:
  value=kernel(name)
 except (FileNotFoundError,ProcessLookupError,AssertionError):
  fresh=inspect_client(name,expected_id)
  if normal_exit(fresh):return None,fresh['State']
  raise RuntimeError('fixture_client_sample_unavailable') from None
 if value['id']!=expected_id:raise RuntimeError('fixture_client_identity_changed')
 return value,c['State']

def failed_client_evidence(name,token):
 """Preserve only allowlisted fixture diagnostics before owned cleanup."""
 if not owned('container',name,token):return {'available':False}
 c=json.loads(call(['docker','inspect',name]))[0];s=c['State']
 result={'available':True,'status':s['Status'],'exit_code':s['ExitCode'],
         'oom_killed':s['OOMKilled'],'restart_count':c['RestartCount']}
 try:
  log=json.loads(call(['docker','logs',name]))
  value=log.get('worker_error') if isinstance(log,dict) else None
  if isinstance(value,str) and value.isascii() and value.isidentifier() and len(value)<=80:
   result['worker_error']=value
 except (RuntimeError,ValueError):pass
 return result

def run(output):
 cpuset=require_host();token='cpu-burst-'+uuid.uuid4().hex[:16];network=token+'-net';image=token+':fixture';pg=token+'-pg';client=token+'-client'
 report={'scope':'isolated_generated_comparison_only','source':SOURCE,'quota_order':[.25,.5,.5,.25],'cases':[],'completed':False}
 source=HERE/'source';manifest=json.loads((HERE/'source-hashes.json').read_text())
 assert manifest['source']==SOURCE
 for name,digest in manifest['files'].items():assert hashlib.sha256((source/name).read_bytes()).hexdigest()==digest
 try:
  call(['docker','network','create','--internal','--label',LABEL+'='+token,network]);call(['docker','pull',PG],120)
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)/'Dockerfile';d.write_text(f'FROM {PY}\nLABEL {LABEL}={token}\nWORKDIR /app\nENV PYTHONPATH=/app/backend PYTHONDONTWRITEBYTECODE=1\nCOPY source/backend/requirements.txt backend/requirements.txt\nRUN pip install --no-cache-dir -r backend/requirements.txt\nCOPY source/backend backend\nCOPY source/deploy/preprod/init.sh deploy/preprod/init.sh\nCOPY worker.py worker.py\n')
   call(['docker','build','-t',image,'-f',str(d),str(HERE)],180)
  for quota in [.25,.5,.5,.25]:
   call(['docker','run','-d','--name',pg,'--network',network,'--network-alias','pg','--cpuset-cpus',cpuset,'--cpus','1','--memory','1g','--memory-swap','1g','--pids-limit','128','--shm-size','128m','--label',LABEL+'='+token,'-e','POSTGRES_HOST_AUTH_METHOD=trust','-e','POSTGRES_DB=tradebot_pp',PG,'-c','shared_buffers=128MB','-c','max_connections=20','-c','work_mem=2MB','-c','maintenance_work_mem=32MB','-c','temp_file_limit=64MB','-c','statement_timeout=15s','-c','lock_timeout=2s','-c','idle_in_transaction_session_timeout=15s','-c','max_wal_size=256MB','-c','min_wal_size=80MB'])
   ready=False
   for _ in range(30):
    try:call(['docker','exec',pg,'pg_isready','-h','127.0.0.1','-U','postgres','-d','tradebot_pp'],2);ready=True;break
    except RuntimeError:time.sleep(.5)
   assert ready,'fixture_postgres_not_ready'
   client_id=call(['docker','create','--name',client,'--network',network,'--cpuset-cpus',cpuset,'--cpus',str(quota),'--memory','96m','--memory-swap','96m','--pids-limit','64','--label',LABEL+'='+token,image,'python','worker.py']).decode().strip()
   assert len(client_id)==64 and all(c in '0123456789abcdef' for c in client_id)
   before=kernel(pg);verify_profile(before,'postgres');host_before=host_counters();samples=[];call(['docker','start',client]);start=time.monotonic()
   while True:
    sample,state=client_sample(client,client_id)
    if sample is None:break
    if time.monotonic()-start>75:raise RuntimeError('bounded_fixture_deadline')
    pg_sample=kernel(pg);verify_profile(pg_sample,'postgres');verify_profile(sample,'quarter' if quota==.25 else 'half')
    samples.append({'pg':pg_sample,'operator':sample});assert len(samples)<=155
    time.sleep(.5)
   if state['ExitCode']!=0:
    report['worker_failure']=json.loads(call(['docker','logs',client]));raise RuntimeError('generated_worker_failed')
   result=json.loads(call(['docker','logs',client]));assert result['rows']==200 and result['physical_pids']==3 and all(x['result'] is True and x['elapsed_ms']<2000 for x in result['owner_checks'])
   assert samples and all(all(s['pg'][k]==before[k] for k in ['id','pid','start','cgroup_inode']) for s in samples)
   assert len({(s['operator']['id'],s['operator']['pid'],s['operator']['start'],s['operator']['cgroup_inode']) for s in samples})==1
   result['trace_kernel_samples']=[s for s in samples if result['trace_window']['start_monotonic']<=s['operator']['at_monotonic']<=result['trace_window']['end_monotonic']]
   for endpoint in ['counters_before','counters_after']:verify_profile(result['trace_window'][endpoint],'quarter' if quota==.25 else 'half')
   after=kernel(pg);verify_profile(after,'postgres');assert all(after[k]==before[k] for k in ['id','pid','start','cgroup_inode'])
   host_after=host_counters();assert host_after['boot_id']==host_before['boot_id']
   report['cases'].append({'host_before':host_before,'host_after':host_after,'quota':quota,'cpuset':cpuset,'pg_before':before,'pg_after':after,'samples':samples,'result':result})
   remove('container',client,token);remove('container',pg,token)
  for key in ['trace_hash','raw_hash','outbox_hash','outbox_rows']:
   assert len({c['result'][key] for c in report['cases']})==1,'paired_content_mismatch'
  report['completed']=True
 except BaseException:
  try:report['failed_client']=failed_client_evidence(client,token)
  except Exception:report['failed_client']={'available':False}
  raise
 finally:
  errors=[]
  for kind,name in [('container',client),('container',pg),('network',network),('image',image)]:
   try:remove(kind,name,token)
   except Exception:errors.append(kind)
  report['cleanup_proven']=not errors;report['cleanup_error_kinds']=errors
  body=json.dumps(report,indent=2);assert len(body.encode())<32*1024**2,'artifact_size_bound'
  output.write_text(body)
  if errors:raise RuntimeError('fixture_cleanup_unproven')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--execute-disposable-linux',action='store_true');a.add_argument('--output',type=Path,default=HERE/'result.json');x=a.parse_args()
 if x.execute_disposable_linux:run(x.output)
 else:print(json.dumps({'dry':True,'source':SOURCE,'quota_order':[.25,.5,.5,.25],'scope':'no_docker_or_host_calls'}))
