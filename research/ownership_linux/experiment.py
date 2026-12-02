"""Owned generated Linux containers only: CPU/working-set signatures, not incident attribution."""
import argparse,asyncio,hashlib,json,os,subprocess,sys,tempfile,threading,time,uuid
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
PG='postgres:17.12-bookworm@sha256:40865bc877a289da75963d97d72b59633f639fc5af7a4e856bfa3714cae5b536'
PYTHON='python:3.12-slim-bookworm@sha256:935c3c5b12357a7e10caa9c1e6ca5692344d97cf229832ef584be2cec9fc03df'
ORIGIN='pp-live-generated-linux-signatures'; SESSION='11111111-1111-4111-8111-111111111111'

def cmd(args,timeout=60):
    p=subprocess.run(args,capture_output=True,timeout=timeout)
    if p.returncode:raise RuntimeError('generated child failed')
    if len(p.stdout)>2*1024**2:raise RuntimeError('generated output bound')
    return p.stdout

def fixture_store(connection):
    from types import SimpleNamespace
    return SimpleNamespace(origin=ORIGIN,read_login='tradebot_reader',settings=SimpleNamespace(environment='preprod',data_mode='pp_live',origin_id=ORIGIN),connection=connection)

def self_counters():
    fields=('cpu.max','cpu.stat','cpu.pressure','memory.current','memory.max','memory.events.local','memory.stat','memory.pressure','io.stat','io.pressure')
    return {key:(Path('/sys/fs/cgroup')/key).read_text()[:16384] for key in fields}

def worker(case):
    sys.path.insert(0,'/app/backend')
    import psycopg
    from types import SimpleNamespace
    from postgres.watch_connections import SessionBudget
    from postgres.shared_read_connection import SharedReadConnection
    from postgres.lifecycle import LifecycleRepository
    from postgres.operator_runtime import _owner_reader
    from postgres.live_diagnostics import LiveDiagnostic,OwnershipConnectionLimit
    from postgres.live_supervisor import run_bounded
    import postgres.live_supervisor as supervisor
    import postgres.ownership_probe as ownership
    from unittest.mock import patch
    from postgres.feed_controls import desired_feeds
    import postgres.feed_controls as feed_controls
    feed_controls.ORIGIN=ORIGIN  # generated fixture identity substitution only
    from postgres.ownership_probe import OwnershipProbe,submit_ownership
    reader=SharedReadConnection(SessionBudget('host=pg user=tradebot_reader dbname=tradebot_pp','tradebot_reader',1))
    repo=_owner_reader(None,watch_ownership=True,reader=reader)
    supervisor_mode=case.startswith('supervisor_')
    stress_case=case.removeprefix('supervisor_')
    store=fixture_store(lambda ro:reader.open(readonly=ro))
    initial=self_counters();stop=threading.Event();stress=[];scan=[];processes=[]
    def burn():
        value=0
        while not stop.is_set():
            for i in range(3000):value=(value+i*i)%100000003
    def scan_work():
        try:
            with psycopg.connect('host=pg user=postgres dbname=tradebot_pp',options='-c statement_timeout=19000') as db:
                for _ in range(2):
                    t=time.monotonic();db.execute('SELECT sum(octet_length(md5(payload))) FROM public.working_set').fetchone();scan.append({'elapsed_s':time.monotonic()-t,'complete':True})
        except Exception:scan.append({'complete':False,'category':'scan_failure'})
    if stress_case=='cpu_threads':
        for _ in range(3):
            t=threading.Thread(target=burn);t.start();stress.append(t)
    if stress_case=='cpu_processes':
        for _ in range(2):processes.append(subprocess.Popen([sys.executable,'-c','while True: sum(i*i for i in range(10000))'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
    if case.startswith('pg_pressure'):
        t=threading.Thread(target=scan_work);t.start();stress.append(t)
    async def run():
        rows=[]
        for i in range(12):
            probe=OwnershipProbe();cpu=[]
            def owns(cpu=cpu):
                start=time.thread_time_ns()
                try:return repo.owns_collector(ORIGIN,SESSION)
                finally:cpu.append((time.thread_time_ns()-start)/1e6)
            loop=asyncio.get_running_loop();start=loop.time();end=start+2;result='failure'
            deadline=asyncio.timeout_at(end)
            try:
                async with deadline:
                    found=await submit_ownership(owns,probe)
                    if loop.time()>=end:raise TimeoutError
                    result='true' if found is True else 'false'
            except TimeoutError:result='async_deadline' if deadline.expired() or loop.time()>=end else 'native_timeout'
            except Exception as error:
                from postgres.live_diagnostics import OwnershipConnectionLimit
                result=('capacity' if isinstance(error,OwnershipConnectionLimit) else 'sql_cancelled' if isinstance(error,psycopg.Error) and error.sqlstate=='57014' else 'transaction_timeout' if isinstance(error,psycopg.Error) and error.sqlstate=='25P04' else 'native_error')
            row={'index':i,'result':result,'elapsed_ms':1000*(loop.time()-start),'native_thread_cpu_ms':cpu,'attempts':probe.attempts}
            try:
                status,prefs=await asyncio.gather(asyncio.to_thread(repo.collector_state,ORIGIN),asyncio.to_thread(desired_feeds,store))
                row['status_owned']=status['collector_enabled'];row['preferences']=prefs
            except Exception:row['auxiliary']='bounded_read_failure'
            rows.append(row);await asyncio.sleep(.25)
        return {'case':case,'attempts':rows}
    async def run_supervisor():
        rows=[]
        for i in range(5):
            probes=[];native=[];source_opened=[];stop_trial=asyncio.Event()
            class TracedProbe(OwnershipProbe):
                def __init__(self):super().__init__();self.outcomes=[];probes.append(self)
                def report(self,outcome,*,late=False):
                    self.outcomes.append({'outcome':outcome,'late':late});return super().report(outcome,late=late)
            def exact_owner(native=native):
                entry={'callback':len(native),'started':time.monotonic()};native.append(entry)
                cpu=time.thread_time_ns()
                try:
                    value=repo.owns_collector(ORIGIN,SESSION);entry['result']='true' if value is True else 'false';return value
                except Exception as error:
                    state=getattr(error,'sqlstate',None)
                    entry['failure_category']=('capacity' if isinstance(error,OwnershipConnectionLimit) else 'postgres' if isinstance(error,psycopg.Error) else 'timeout' if isinstance(error,TimeoutError) else 'runtime' if isinstance(error,RuntimeError) else 'other')
                    entry['sqlstate']=state if isinstance(state,str) and len(state)==5 and state.isalnum() else None
                    current=ownership._current.get();entry['failure_phase']=current.phase if current else None
                    raise
                finally:entry['finished']=time.monotonic();entry['thread_cpu_ms']=(time.thread_time_ns()-cpu)/1e6
            async def stub_source(*args,**kwargs):
                source_opened.append(time.monotonic());stop_trial.set();await stop_trial.wait()
            start=time.monotonic();row={'trial':i,'native_callbacks':native,'would_open_sources':False}
            with patch.object(supervisor,'OwnershipProbe',TracedProbe):
                try:
                    row['result']=await run_bounded(store,None,stop_trial,owner_check=exact_owner,
                        disable_collector=lambda:{'collector_enabled':False},max_seconds=3,
                        coinbase=stub_source,market=stub_source,candles=stub_source)
                except LiveDiagnostic as error:row['result']=error.code
                except Exception as error:
                    row['result']='unclassified_supervisor_failure'
                    row['failure_category']='attribute_error' if isinstance(error,AttributeError) else 'invalid_value' if isinstance(error,ValueError) else 'other'
            row['elapsed_ms']=(time.monotonic()-start)*1000;row['would_open_sources']=bool(source_opened)
            row['probes']=[{'outcomes':probe.outcomes,'attempts':probe.attempts,'phase_ms':{k:v*1000 for k,v in probe.times.items()}} for probe in probes]
            try:
                status,prefs=await asyncio.gather(asyncio.to_thread(repo.collector_state,ORIGIN),asyncio.to_thread(desired_feeds,store))
                row['status_owned']=status['collector_enabled'];row['preferences']=prefs
            except Exception:row['auxiliary']='bounded_read_failure'
            rows.append(row);await asyncio.sleep(.25)
        return {'case':case,'trials':rows,'scope':'actual_run_bounded_stub_sources_no_ingest_no_durable_DB_mutation'}
    try:r=asyncio.run(run_supervisor() if supervisor_mode else run())
    finally:
        stop.set()
        for process in processes:process.terminate()
        for process in processes:
            try:process.wait(3)
            except subprocess.TimeoutExpired:process.kill();process.wait(3)
        for t in stress:t.join(40)
    async def wrong_uuid():
        from postgres.live_diagnostics import OwnershipConnectionLimit
        async with asyncio.timeout(2):
            for delay in (.1,.3,None):
                try:return await submit_ownership(lambda:repo.owns_collector(ORIGIN,'22222222-2222-4222-8222-222222222222'),OwnershipProbe())
                except OwnershipConnectionLimit:
                    if delay is None:raise
                    await asyncio.sleep(delay)
    try:
        actual=asyncio.run(wrong_uuid());r['poststress_ownership_result']=actual;r['wrong_uuid_false']=actual is False
    except Exception:r['poststress_ownership_result']=None;r['wrong_uuid_false']=None;r['poststress_check']='bounded_unavailable'
    finally:reader.close()
    r['self_before']=initial;r['self_after']=self_counters();r['scan']=scan;r['scope']='generated_linux_signature_not_historical_cause';print(json.dumps(r))



def validate_targeted(report):
    cases=report['cases']
    if len(cases)!=3:raise RuntimeError('generated experiment incomplete')
    baseline=cases[0]['result']
    for item in baseline['trials']:
        if not (item['result']=='stopped' and item['would_open_sources'] and
                any(call.get('result')=='true' for call in item['native_callbacks'])):
            raise RuntimeError('generated baseline invalid')
    for entry in cases:
        case=entry['result']
        if len(case['trials'])!=5:raise RuntimeError('generated trial count invalid')
        for item in case['trials']:
            allowed=item['result'] in ('stopped','ownership.timeout','ownership.database_connection_limit')
            if item['result']=='ownership.database_unavailable':
                allowed=any(call.get('sqlstate') in ('57014','25P04') for call in item['native_callbacks'])
            if not allowed:raise RuntimeError('unclassified generated outcome')
            if item['would_open_sources'] and not any(o['outcome']=='success' and not o['late'] for o in item['probes'][0]['outcomes']):
                raise RuntimeError('generated source lacked timely ownership')

def kernel(cid):
    pid=int(cmd(['docker','inspect','--format','{{.State.Pid}}',cid]).strip())
    proc=Path('/proc')/str(pid);group=next(x[3:] for x in (proc/'cgroup').read_text().splitlines() if x.startswith('0::/'))
    base=Path('/sys/fs/cgroup')/group.lstrip('/')
    fields=('cpu.max','cpu.stat','cpu.pressure','memory.current','memory.max','memory.events.local','memory.stat','memory.pressure','io.stat','io.pressure')
    return {'pid':pid,'start_ticks':(proc/'stat').read_text().rsplit(')',1)[1].split()[19], 'cgroup_inode':base.stat().st_ino,**{key:(base/key).read_text()[:16384] for key in fields}}

def orchestrate(output,targeted=False):
    if os.environ.get('GITHUB_ACTIONS')!='true' or sys.platform!='linux' or os.geteuid()!=0:raise RuntimeError('isolated root Linux CI required')
    if os.path.lexists('/etc/tradebot/preprod-host.json'):raise RuntimeError('real host forbidden')
    token='owner-signature-'+uuid.uuid4().hex[:12];network=token+'-network';pg=token+'-pg';client=token+'-client';image=token+':generated'
    out={'scope':'generated_Linux_signatures_only','historical_cause_proved':False,'cases':[],'owned_prefix':token}
    try:
        cmd(['docker','network','create','--internal','--label','generated.owner='+token,network]);cmd(['docker','pull',PG],120)
        dockerfile=f'FROM {PYTHON}\nLABEL generated.owner={token}\nWORKDIR /app\nCOPY backend/requirements.txt /app/backend/requirements.txt\nRUN pip install --no-cache-dir -r backend/requirements.txt\nCOPY backend /app/backend\nCOPY research/ownership_linux /app/research/ownership_linux\n'
        with tempfile.TemporaryDirectory() as folder:
            d=Path(folder)/'Dockerfile';d.write_text(dockerfile)
            cmd(['docker','build','-t',image,'-f',str(d),str(REPO)],180)
        cmd(['docker','run','-d','--name',pg,'--network',network,'--network-alias','pg','--memory','512m','--memory-swap','512m','--cpus','1','--pids-limit','128','--shm-size','128m','--label','generated.owner='+token,'-e','POSTGRES_HOST_AUTH_METHOD=trust','-e','POSTGRES_DB=tradebot_pp',PG,'-c','shared_buffers=128MB','-c','max_connections=20','-c','work_mem=2MB','-c','temp_file_limit=64MB'])
        for _ in range(60):
            try:cmd(['docker','exec',pg,'pg_isready','-U','postgres','-d','tradebot_pp'],3);break
            except Exception:time.sleep(1)
        sql=f"""CREATE SCHEMA ops; CREATE TABLE ops.environment_identity(singleton bool,environment text,database_name text,foundation_version int); INSERT INTO ops.environment_identity VALUES(true,'preprod','tradebot_pp',1);
CREATE TABLE ops.writer_state(origin_id text PRIMARY KEY,generation_id uuid,epoch bigint,updated_at timestamptz,collector_enabled bool,collector_session_id uuid,collector_lease_expires_at timestamptz);
INSERT INTO ops.writer_state VALUES('{ORIGIN}','33333333-3333-4333-8333-333333333333',1,now(),true,'{SESSION}',now()+interval '1 hour');
CREATE TABLE ops.worker_checkpoints(origin_id text,worker text,cursor jsonb); CREATE ROLE tradebot_reader LOGIN CONNECTION LIMIT 4; GRANT USAGE ON SCHEMA ops TO tradebot_reader; GRANT SELECT ON ALL TABLES IN SCHEMA ops TO tradebot_reader;
CREATE TABLE working_set(id int,payload text) WITH (autovacuum_enabled=false,toast.autovacuum_enabled=false); ALTER TABLE working_set ALTER COLUMN payload SET STORAGE EXTERNAL;
INSERT INTO working_set SELECT g,repeat(md5(g::text),256) FROM generate_series(1,60000)g; ANALYZE working_set; CHECKPOINT;"""
        if targeted:sql=sql.split('CREATE TABLE working_set')[0]
        cmd(['docker','exec',pg,'psql','-X','-v','ON_ERROR_STOP=1','-U','postgres','-d','tradebot_pp','-c',sql],90)
        cases=('supervisor_control_512','supervisor_cpu_processes','supervisor_cpu_threads') if targeted else ('control_512','cpu_processes','cpu_threads','pg_pressure_512','pg_pressure_1g')
        for case in cases:
            if case=='pg_pressure_1g':cmd(['docker','update','--memory','1g','--memory-swap','1g',pg])
            cmd(['docker','create','--name',client,'--network',network,'--memory','192m','--memory-swap','192m','--cpus','.25','--pids-limit','64','--label','generated.owner='+token,image,'python','research/ownership_linux/experiment.py','--worker',case])
            pg_before=kernel(pg);samples=[];done=threading.Event()
            def monitor():
                while not done.wait(.5):
                    try:
                        waits=cmd(['docker','exec',pg,'psql','-X','-qAt','-U','postgres','-d','tradebot_pp','-c',"SELECT coalesce(json_agg(json_build_object('state',state,'wait_type',wait_event_type,'wait',wait_event,'user',usename)),'[]') FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()"],3)
                        samples.append({'monotonic':time.monotonic(),'pg':kernel(pg),'client':kernel(client),'pg_waits':json.loads(waits)})
                        if len(samples)>300:raise RuntimeError('sample bound')
                    except Exception:samples.append({'observer':'unavailable'})
            cmd(['docker','start',client]);thread=threading.Thread(target=monitor);thread.start()
            try:
                status=cmd(['docker','wait',client],80).strip();raw=cmd(['docker','logs',client])
                if status!=b'0':
                    out['failed_case']=case;out['client_exit']=status.decode('ascii','replace')
                    try:out['worker_failure']=json.loads(raw)
                    except Exception:out['worker_failure']={'category':'missing_bounded_worker_report'}
                    raise RuntimeError('generated client failure')
                result=json.loads(raw)
            finally:done.set();thread.join(5)
            out['cases'].append({'result':result,'pg_before':pg_before,'pg_after':kernel(pg),'samples':samples,'postgres_same_pid':samples[0]['pg']['pid'] if samples and 'pg'in samples[0] else None})
            cmd(['docker','rm',client])
        if targeted:validate_targeted(out)
        output.write_text(json.dumps(out,indent=2)+'\n')
    except Exception as error:
        out['failure_category']='timeout' if isinstance(error,subprocess.TimeoutExpired) else 'generated_experiment_failure'
        output.write_text(json.dumps(out,indent=2)+'\n');raise
    finally:
        for name in (client,pg):
            observed=subprocess.run(['docker','inspect','--format','{{index .Config.Labels \"generated.owner\"}}',name],capture_output=True,text=True,timeout=5)
            if observed.returncode==0 and observed.stdout.strip()==token:subprocess.run(['docker','rm','-f','-v',name],capture_output=True,timeout=20)
        for kind,name in (('network',network),('image',image)):
            marker='{{index .Labels \"generated.owner\"}}' if kind=='network' else '{{index .Config.Labels \"generated.owner\"}}'
            observed=subprocess.run(['docker',kind,'inspect','--format',marker,name],capture_output=True,text=True,timeout=5)
            if observed.returncode==0 and observed.stdout.strip()==token:subprocess.run(['docker',kind,'rm',name],capture_output=True,timeout=15)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker');p.add_argument('--targeted',action='store_true');p.add_argument('--output',type=Path,default=Path('ownership-signatures.json'));a=p.parse_args()
    if a.worker:
        try:worker(a.worker)
        except BaseException as error:
            print(json.dumps({'case':a.worker,'worker_failure':'timeout' if isinstance(error,TimeoutError) else 'generated_worker_error'}));raise
    else:orchestrate(a.output,a.targeted)
