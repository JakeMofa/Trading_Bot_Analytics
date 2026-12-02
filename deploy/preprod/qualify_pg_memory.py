"""Disposable generated-CI Docker quota proof, never actual Benchmark acceptance."""
import json
import os
from pathlib import Path
import stat
import sys
import time
from unittest.mock import patch

import foundation
import benchmark_pg_memory as memory
from benchmark_pg_memory_migrate import _kernel
from controller import BENCHMARK_INSTANCE, Budget, Context, DeploymentHold, HostBinding, Request, require
from linux_actions import LinuxActions, PG_VOLUME, validate_config


def _qualify(root, diagnostic):
    """Run only after the owned generated controller fixture's real recovery.

    Cleanup is the caller's existing owned-project/volume finally block. The
    live container is never shrunk, recreated, restarted or adopted here.
    """
    diagnostic.stage("guard")
    root = Path(root)
    require(os.environ.get('GITHUB_ACTIONS') == 'true' and os.geteuid() == 0
            and not os.path.lexists(foundation.MARKER), 'isolated_memory_ci_required')
    info = root.lstat()
    require(root.parent.resolve() == Path('/tmp') and root.name.startswith('tradebot-pg-qualified-')
            and stat.S_ISDIR(info.st_mode) and info.st_uid == 0
            and stat.S_IMODE(info.st_mode) == 0o700, 'owned_memory_ci_directory_required')
    for folder in (Path('/etc/tradebot/pp-postgres'), Path('/etc/tradebot/pp-runtime')):
        meta = folder.lstat()
        require(stat.S_ISDIR(meta.st_mode) and meta.st_uid == 0
                and stat.S_IMODE(meta.st_mode) == 0o700, 'owned_memory_ci_secrets_required')
    # Reuse the enclosing 600-second deadline, not an extra integration budget.
    driver = next((m for m in (sys.modules.get('__main__'), sys.modules.get('qualify_postgres'))
                   if m is not None and Path(getattr(m, '__file__', '')).resolve()
                   == Path(__file__).with_name('qualify_postgres.py').resolve()), None)
    remaining = getattr(driver, 'DEADLINE', 0) - time.monotonic()
    require(remaining > 10, 'memory_ci_deadline_unavailable')
    budget = Budget(min(90, remaining))
    diagnostic.stage("candidate_binding")
    candidates = list((root/'controller-staging').glob('candidate-*'))
    require(len(candidates) == 1, 'memory_ci_candidate_ambiguous')
    candidate = candidates[0]
    journal = json.loads((candidate/'controller-journal.json').read_text())
    require(journal.get('stage') == 'complete' and journal.get('gate') == 'PASS'
            and journal.get('instance') == 'tradebot-preprod-01'
            and journal.get('environment') == 'preprod', 'memory_ci_generated_proof_missing')
    request = Request(journal['source_sha'], journal['artifact_sha256'], journal['controller_sha256'],
                      instance=BENCHMARK_INSTANCE)
    request.validate()
    context = Context(request, candidate/'source', candidate, journal['image'],
                      failed_stage='smoke', migration_started=True)
    receipt = root/'fixture-pg-memory.json'
    require(not os.path.lexists(receipt), 'memory_ci_profile_already_exists')
    binding = HostBinding(BENCHMARK_INSTANCE, 'preprod', 'Tradebot', False, False, False)
    binding.validate()
    with patch.object(memory, 'PROFILE_PATH', receipt), patch.object(HostBinding, 'from_marker', return_value=binding):
        diagnostic.stage("original_postgres")
        before = LinuxActions()
        before._postgres(context, budget)
        cid = before.pg_id
        original, = before._inspect(budget, [cid])
        require(before.pg_volume == PG_VOLUME and original['State']['Pid'] > 1,
                'memory_ci_postgres_identity_missing')
        diagnostic.stage("original_kernel")
        kernel_before=_kernel(original['State']['Pid'],memory.DEFAULT_BYTES)
        diagnostic.stage("original_compose")
        old_config = before._json(before._compose(context, budget, ['config', '--format', 'json']))
        validate_config(old_config, context.source, context.image)
        diagnostic.stage("original_inventory")
        full_before = before._inventory(budget, candidate)
        diagnostic.stage("quota_update")
        budget.run(['docker', 'update', '--memory', '1g', '--memory-swap', '1g', cid],
                   env=before._environment('unused'), timeout=15)
        diagnostic.stage("profile_publication")
        doc = dict(version=1, profile_id=memory.BENCHMARK_PROFILE, instance=BENCHMARK_INSTANCE,
                   postgres_id=cid, postgres_volume=PG_VOLUME,
                   memory_bytes=memory.BENCHMARK_BYTES, memory_swap_bytes=memory.BENCHMARK_BYTES)
        fd = os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'w') as stream:
            json.dump(doc, stream); stream.flush(); os.fsync(stream.fileno())
        # The old Actions deliberately retains its original snapshot. Never reuse it.
        diagnostic.stage("increased_postgres")
        after = LinuxActions()
        after._postgres(context, budget)
        changed, = after._inspect(budget, [cid])
        limits = dict(changed['HostConfig'])
        limits['Memory'] = original['HostConfig']['Memory']
        limits['MemorySwap'] = original['HostConfig']['MemorySwap']
        require(limits == original['HostConfig'], 'memory_ci_unexpected_container_change')
        identity = _identity_facts(original, changed, after.pg_id == cid, after.pg_volume == PG_VOLUME)
        diagnostic.identity = identity
        require(all(value for key,value in identity.items() if key != 'mount_members_equal'),
                'memory_ci_postgres_recreated')
        diagnostic.stage("increased_kernel")
        require(_kernel(changed['State']['Pid'],memory.BENCHMARK_BYTES)==kernel_before,
                'memory_ci_kernel_identity_changed')
        diagnostic.stage("increased_compose")
        new_config = after._json(after._compose(context, budget, ['config', '--format', 'json']))
        validate_config(new_config, context.source, context.image, postgres_memory_bytes=memory.BENCHMARK_BYTES)
        for key in ('mem_limit', 'memswap_limit'):
            new_config['services']['postgres'][key] = old_config['services']['postgres'][key]
        require(new_config == old_config, 'memory_ci_unexpected_compose_change')
        diagnostic.stage("increased_inventory")
        require(after._inventory(budget, candidate) == full_before, 'memory_ci_inventory_changed')
        diagnostic.stage("recovery")
        recovery = after.recover(context, budget)
        require(recovery == {'strategy':'stop_candidate_keep_database','database_preserved':True,
                            'new_acknowledgements_preserved':True,'database_restored':False},
                'memory_ci_recovery_failed')
        diagnostic.stage("final_identity")
        final, = after._inspect(budget, [cid])
        require(final['State']['Pid'] == original['State']['Pid']
                and final['State']['StartedAt'] == original['State']['StartedAt']
                and final['RestartCount'] == original['RestartCount'], 'memory_ci_postgres_restarted')
        return {'qualification_scope':'generated_ci_host_identity_substituted',
                'actual_benchmark_acceptance':False, 'same_postgres_container':True,
                'same_postgres_process':True, 'full_inventory_equal':True,
                'only_postgres_compose_memory_changed':True, 'profile_id':memory.BENCHMARK_PROFILE,
                'memory_bytes':memory.BENCHMARK_BYTES, 'recovery':recovery,
                'cleanup':'caller_owned_generated_project_and_volume_finally', 'live_shrink_performed':False}


# No arbitrary exception messages, child stdout/stderr, paths, SQL or identities.
_SAFE_REASONS = frozenset({
    'isolated_memory_ci_required', 'owned_memory_ci_directory_required',
    'owned_memory_ci_secrets_required', 'memory_ci_deadline_unavailable',
    'memory_ci_candidate_ambiguous', 'memory_ci_generated_proof_missing',
    'memory_ci_profile_already_exists', 'memory_ci_postgres_identity_missing',
    'memory_ci_unexpected_container_change', 'memory_ci_postgres_recreated',
    'memory_ci_kernel_identity_changed', 'memory_ci_unexpected_compose_change',
    'memory_ci_inventory_changed', 'memory_ci_recovery_failed', 'memory_ci_postgres_restarted',
    'deadline_exceeded', 'child_deadline_exceeded', 'child_failed', 'child_output_bound',
    'outbox_query_failed', 'outbox_response_timeout', 'outbox_response_bound',
    'postgres_identity_mismatch', 'postgres_resource_mismatch', 'postgres_durability_disabled',
    'postgres_memory_receipt_invalid', 'postgres_memory_profile_changed',
    'postgres_memory_overlay_missing', 'postgres_memory_receipt_unsafe',
    'wrong_postgres_kernel_quota', 'unknown_postgres_cgroup',
})
_STAGES = frozenset({'guard', 'candidate_binding', 'original_postgres', 'original_kernel',
    'original_compose', 'original_inventory', 'quota_update', 'profile_publication',
    'increased_postgres', 'increased_kernel', 'increased_compose', 'increased_inventory',
    'recovery', 'final_identity'})


def _identity_facts(original, changed, container_equal, volume_equal):
    """Only fixed booleans; retain full identity checks without emitting inspect data."""
    return dict(container_equal=container_equal,volume_equal=volume_equal,
        pid_equal=changed['State']['Pid']==original['State']['Pid'],
        started_equal=changed['State']['StartedAt']==original['State']['StartedAt'],
        restart_count_equal=changed['RestartCount']==original['RestartCount'],
        config_equal=changed['Config']==original['Config'],
        mount_order_equal=changed['Mounts']==original['Mounts'],
        mount_members_equal=sorted(json.dumps(m,sort_keys=True) for m in changed['Mounts'])==
                            sorted(json.dumps(m,sort_keys=True) for m in original['Mounts']))


class _Diagnostic:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.started = self.changed = clock()
        self.current = 'guard'
        self.completed = {}
        self.identity = None

    def stage(self, name):
        if name not in _STAGES:
            raise ValueError('unknown memory CI diagnostic stage')
        now = self.clock()
        self.completed[self.current] = round(now-self.changed, 6)
        self.current, self.changed = name, now

    def report(self, error=None):
        now = self.clock()
        reason = str(error) if isinstance(error, DeploymentHold) else ''
        category = next((label for cls, label in ((DeploymentHold,'controller_hold'),
            (TimeoutError,'timeout'),(OSError,'os_error'),(KeyError,'missing_key'),
            (ValueError,'invalid_value'),(RuntimeError,'runtime_error'))
            if isinstance(error,cls)), 'none' if error is None else 'other')
        value = {'scope':'generated_ci_memory_profile', 'stage':self.current,
                 'error_category':category,
                 'result':'PASS' if error is None else 'FAIL',
                 'reason':'none' if error is None else reason if reason in _SAFE_REASONS else 'unclassified_failure',
                 'elapsed_s':round(now-self.started,6), 'stage_elapsed_s':round(now-self.changed,6),
                 'completed_stage_s':dict(self.completed)}
        if self.identity is not None:
            value['identity_equal'] = self.identity
        try:
            print(json.dumps(value,sort_keys=True),file=sys.stderr,flush=True)
        except Exception:
            pass  # Diagnostics never convert a refusal into a success.


def qualify(root):
    diagnostic = _Diagnostic()
    try:
        result = _qualify(root, diagnostic)
    except BaseException as error:
        diagnostic.report(error)
        raise
    diagnostic.report()
    return result
