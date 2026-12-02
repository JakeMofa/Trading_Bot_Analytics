"""Build a deterministic self-contained PP controller; does not install it."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile

HERE=Path(__file__).resolve().parent
ENTRY='''import fcntl,hashlib,json,os,signal,stat,sys
from pathlib import Path
from controller import Controller,DeploymentHold,HostBinding,Request,RootAuthorization,_secure_file,require,deployment_budget_fields
from linux_actions import LinuxActions
from transition_control import ACTIVE,_read_active,session,transition,TransitionRequest
from structured_probe_control import PUBLIC_FAILURE_CODES,fence_recurring_sync,run as structured_probe_run
from raw_archive_probe_control import run as raw_archive_probe_run

def interrupted(signum,frame):
    raise DeploymentHold("operator_connection_interrupted")

def main():
    if os.geteuid()!=0 or len(sys.argv)!=2:
        raise DeploymentHold("fixed_root_entrypoint_required")
    binding=HostBinding.from_marker()
    parts=sys.argv[1].split(' ')
    if parts[0]=='identity-v1':
        require(len(parts)==4 and parts[1:3]==['preprod',binding.hostname],'invalid_identity_command')
        content,_=_secure_file(Path(sys.argv[0]).resolve(),private=False)
        digest=hashlib.sha256(content).hexdigest()
        require(parts[3]==digest,'controller_digest_mismatch')
        print(json.dumps({'gate':'IDENTITY_PASS','environment':'preprod','instance':binding.hostname,
                          'controller_sha256':digest,'runtime_qualified':False,'database_changed':False,
                          **deployment_budget_fields(binding.hostname)}),flush=True)
        return 0
    command=sys.argv[1]
    lock=os.open("/run/tradebot-pp-deploy/controller.lock",os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
    info=os.fstat(lock)
    if info.st_uid!=0 or not stat.S_ISREG(info.st_mode) or info.st_mode & 0o077:
        raise DeploymentHold("unsafe_controller_lock")
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    for name in ("SIGTERM","SIGINT","SIGHUP"):
        signal.signal(getattr(signal,name),interrupted)
    installed=Path(sys.argv[0]).resolve()
    from watch_service import INTENT
    if command.startswith(('transition-v1 ', 'deploy-v1 ')):
        require(not INTENT.exists() and not INTENT.is_symlink(),'benchmark_watch_armed')
    if command.startswith('transition-v1 '):
        fence_recurring_sync()
        result=transition(TransitionRequest.parse(command),installed)
        print(json.dumps(result,sort_keys=True),flush=True)
        return 0 if result.get('gate') in ('PP_LIVE_READY_OFF','PP_GENERATED_RESTORED') else 1
    if command.startswith('session-v1 '):
        result=session(command,installed)
        print(json.dumps(result,sort_keys=True),flush=True)
        return 0 if result.get('gate') in ('PP_LIVE_ON','PP_LIVE_OFF') else 1
    if command.startswith('structured-probe-v1 '):
        result=structured_probe_run(command,installed)
        print(json.dumps(result,sort_keys=True),flush=True)
        return 0 if result.get('gate') in ('PP_STRUCTURED_PREFLIGHT_PASS','PP_STRUCTURED_ONCE_PASS') else 1
    if command.startswith('raw-archive-probe-v1 '):
        result=raw_archive_probe_run(command,installed)
        print(json.dumps(result,sort_keys=True),flush=True)
        return 0 if result.get('gate') in ('PP_RAW_ARCHIVE_PREFLIGHT_PASS','PP_RAW_ARCHIVE_ONCE_PASS') else 1
    request=Request.parse(command)
    fence_recurring_sync()
    if ACTIVE.exists() or ACTIVE.is_symlink():
        require(_read_active()['state']=='generated_restored','unfinished_transition_blocks_deploy')
    controller=Controller(binding,RootAuthorization("/run/tradebot-pp-deploy/authorization.json"),
                          installed,"/var/lib/tradebot-pp/deployments")
    result=controller.deploy(request,sys.stdin.buffer,LinuxActions())
    print(json.dumps(result,sort_keys=True),flush=True)
    return 0 if result.get("gate")=="PASS" else 1

try:
    raise SystemExit(main())
except (DeploymentHold,OSError,ValueError) as error:
    # Publish only these fixed, non-sensitive leave-stage codes. All other
    # adapter/child diagnostics retain the existing generic public result.
    reason=str(error)
    if reason not in PUBLIC_FAILURE_CODES and reason not in (
                      'benchmark_watch_armed',
                      'invalid_postgres_memory_profile', 'postgres_memory_overlay_missing',
                      'postgres_profile_container_mismatch', 'postgres_memory_receipt_unsafe',
                      'postgres_memory_receipt_changed', 'postgres_memory_receipt_invalid',
                      'postgres_memory_wrong_host', 'postgres_memory_profile_changed',
                      'postgres_memory_evidence_invalid',
                      'invalid_container_mount_evidence',
                      'pp_filesystem_database_identity',
                      'pp_filesystem_volume_binding',
                      'pp_filesystem_source_binding',
                      'pp_filesystem_device_mismatch',
                      'pp_filesystem_container_identity',
                      'pp_filesystem_runtime_binding',
                      'pp_filesystem_reserve',
                      'invalid_pp_cycle_anchor', 'pp_cycle_session_binding_mismatch',
                      'pp_cycle_initial_generation_not_ready',
                      'invalid_pp_trial_origin', 'pp_trial_requires_anchor','invalid_pp_trial_origin','pp_trial_requires_anchor',
                      'pp_trial_archive_readiness_unqualified','trial_cloud_profile_not_yet_qualified',
                      'pp_trial_session_binding_mismatch','pp_trial_preparation_unproven',
                      'boundary_hosted_drain_proof_required','boundary_raw_archive_disabled',
                      'pp_filesystem_sample_unavailable','stop_recurring_structured_sync_first','stop_recurring_archive_first',
                      'generated_runtime_check_failed','trial_authority_rebind_pending',
                      'generated_api_readiness_timeout',
                      'generated_operator_readiness_timeout',
                      'generated_api_state_check_failed',
                      'generated_operator_state_check_failed'):
        reason='entrypoint_precondition_failed'
    print(json.dumps({"gate":"BLOCKED","environment":"preprod","reason":reason}),flush=True)
    raise SystemExit(1)
'''


def build(destination):
    target=Path(destination)
    files={'__main__.py':ENTRY.encode()}
    for name in ('controller.py','linux_actions.py','benchmark_pg_memory.py','benchmark_pg_memory_migrate.py','outbox_inventory.py','metadata_inventory.py','live_profile.py','live_transition.py',
                 'transition_control.py','structured_probe_profile.py','structured_probe_control.py',
                 'raw_archive_probe_profile.py','raw_archive_probe_control.py',
                 'trial_cloud_profile.py','trial_cloud_control.py','trial_history_reader.py',
                 'watch_service.py','install_controller.py'):
        files[name]=(HERE/name).read_bytes()
    with target.open('xb') as output:
        with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as bundle:
            for name,data in sorted(files.items()):
                item=zipfile.ZipInfo(name,(2026,1,1,0,0,0))
                item.compress_type=zipfile.ZIP_DEFLATED
                item.external_attr=0o100644<<16
                bundle.writestr(item,data)
    target.chmod(0o600)
    blob=target.read_bytes()
    if len(blob)>256*1024:raise ValueError('controller exceeds installed hash-check bound')
    return {'sha256':hashlib.sha256(blob).hexdigest(),'bytes':len(blob),'installed':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);args=parser.parse_args()
    print(json.dumps(build(args.output),sort_keys=True))
