"""Read-only paired first-Compose invocation diagnostic, no containers or tools installed."""
import argparse,hashlib,json,os,re,subprocess,sys,threading,time
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'deploy/preprod/tests'),str(ROOT/'deploy/preprod')]
import compose_render
import test_structured_probe_control as fixture


def sha(value):return hashlib.sha256(value).hexdigest()
def capture_fixture():
    captured={}
    def intercept(command,*,env,timeout):captured.update(command=command,env=env,timeout=timeout);return {}
    with patch.object(fixture,'render_config',side_effect=intercept):fixture.rendered('runtime.benchmark-pg-1g.compose.yaml')
    if captured['timeout']!=5 or captured['command'][-3:]!=['config','--format','json']:raise RuntimeError('wrong exact fixture')
    return captured

def group_snapshot(group):
    out=[]
    for path in Path('/proc').glob('[0-9]*'):
        try:
            raw=(path/'stat').read_text();fields=raw.rsplit(')',1)[1].split()
            if int(fields[2])!=group:continue
            io={}
            for line in (path/'io').read_text().splitlines():
                key,value=line.split(':');io[key]=int(value)
            comm=(path/'comm').read_text().strip()
            wchan=(path/'wchan').read_text().strip()
            out.append(dict(pid=int(path.name),ppid=int(fields[1]),pgrp=int(fields[2]),
                start_ticks=int(fields[19]),cpu_user_ticks=int(fields[11]),cpu_system_ticks=int(fields[12]),
                state=fields[0],comm=comm if re.fullmatch('[A-Za-z0-9_.-]{1,32}',comm) else 'other',
                wchan=wchan if re.fullmatch('[A-Za-z0-9_]{1,80}',wchan) else 'unavailable',io=io))
        except (OSError,ValueError,IndexError):pass
    return out[:32]

def observed_run(command,env,timeout):
    seen=[];stop=threading.Event();processes=[]
    original=compose_render.subprocess.Popen
    def spawn(*args,**kwargs):
        process=original(*args,**kwargs);processes.append(process)
        return process
    def observe():
        while not stop.wait(.1):
            if processes:
                seen.append({'monotonic':time.monotonic(),'members':group_snapshot(processes[0].pid)})
                if len(seen)>=80:return
    thread=threading.Thread(target=observe);thread.start();started=time.monotonic()
    try:
        with patch.object(compose_render.subprocess,'Popen',side_effect=spawn):
            code,stdout,stderr,timed_out=compose_render._run(command,env,timeout)
        valid=False
        try:valid=isinstance(json.loads(stdout),dict)
        except (ValueError,UnicodeError):pass
        return {'elapsed_s':time.monotonic()-started,'work_deadline_s':timeout,'exit_code':code,
                'timed_out':timed_out,'stdout_bytes':len(stdout),'stderr_bytes':len(stderr),
                'stdout_sha256':sha(stdout),'config_json_dict':valid,'process_samples':seen,
                'group_after_cleanup':group_snapshot(processes[0].pid) if processes else []}
    finally:stop.set();thread.join(1)

def version(env,timeout):
    started=time.monotonic();code,out,err,timed=compose_render._run(['docker','compose','version'],env,timeout)
    match=re.fullmatch(rb'Docker Compose version (v?[0-9][0-9A-Za-z.+_-]{0,63})\s*',out)
    return {'elapsed_s':time.monotonic()-started,'deadline_s':timeout,'exit_code':code,'timed_out':timed,
            'version':match.group(1).decode('ascii') if match else 'unrecognized',
            'stdout_bytes':len(out),'stderr_bytes':len(err)}

def main(mode,output):
    if os.environ.get('GITHUB_ACTIONS')!='true' or sys.platform!='linux' or os.path.lexists('/etc/tradebot/preprod-host.json'):raise RuntimeError('isolated Linux CI only')
    f=capture_fixture();env=f['env'];command=f['command']
    report={'mode':mode,'scope':'read_only_compose_config_no_daemon_mutation','cold_first_invocation_preserved':mode=='cold',
            'command_sha256':sha(json.dumps(command,separators=(',',':')).encode()),
            'whole_fixture_sha256':sha(json.dumps(f,sort_keys=True,separators=(',',':')).encode()),
            'source_fixture_sha256':sha((ROOT/'deploy/preprod/tests/test_structured_probe_control.py').read_bytes()),
            'config_helper_sha256':sha((ROOT/'deploy/preprod/tests/compose_render.py').read_bytes()),
            'nonsecret_config_inputs_sha256':sha(json.dumps({k:env[k] for k in ('PP_APP_IMAGE','PP_SECRET_DIR','PP_RUNTIME_SECRET_DIR')},sort_keys=True).encode()),
            'environment_recorded':False,'full_command_recorded':False}
    try:
        if mode=='preflight':report['preflight']=version(env,5)
        report['first_exact_config']=observed_run(command,env,5)
        # Never call Docker/Compose version before the cold trial.
        report['posttrial_version']=version(env,2)
        report['second_exact_config']=observed_run(command,env,5)
        report['complete']=True
        output.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:report[k] for k in ('mode','complete','command_sha256')}))
    except Exception:
        report['complete']=False;report['failure']='diagnostic_failed'
        output.write_text(json.dumps(report,indent=2)+'\n');raise

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['cold','preflight'],required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.mode,a.output)
