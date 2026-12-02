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
from controller import BENCHMARK_INSTANCE, Budget, Context, HostBinding, Request, require
from linux_actions import LinuxActions, PG_VOLUME, validate_config


def qualify(root):
    """Run only after the owned generated controller fixture's real recovery.

    Cleanup is the caller's existing owned-project/volume finally block. The
    live container is never shrunk, recreated, restarted or adopted here.
    """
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
        before = LinuxActions()
        before._postgres(context, budget)
        cid = before.pg_id
        original, = before._inspect(budget, [cid])
        require(before.pg_volume == PG_VOLUME and original['State']['Pid'] > 1,
                'memory_ci_postgres_identity_missing')
        kernel_before=_kernel(original['State']['Pid'],memory.DEFAULT_BYTES)
        old_config = before._json(before._compose(context, budget, ['config', '--format', 'json']))
        validate_config(old_config, context.source, context.image)
        full_before = before._inventory(budget, candidate)
        budget.run(['docker', 'update', '--memory', '1g', '--memory-swap', '1g', cid],
                   env=before._environment('unused'), timeout=15)
        doc = dict(version=1, profile_id=memory.BENCHMARK_PROFILE, instance=BENCHMARK_INSTANCE,
                   postgres_id=cid, postgres_volume=PG_VOLUME,
                   memory_bytes=memory.BENCHMARK_BYTES, memory_swap_bytes=memory.BENCHMARK_BYTES)
        fd = os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'w') as stream:
            json.dump(doc, stream); stream.flush(); os.fsync(stream.fileno())
        # The old Actions deliberately retains its original snapshot. Never reuse it.
        after = LinuxActions()
        after._postgres(context, budget)
        changed, = after._inspect(budget, [cid])
        limits = dict(changed['HostConfig'])
        limits['Memory'] = original['HostConfig']['Memory']
        limits['MemorySwap'] = original['HostConfig']['MemorySwap']
        require(limits == original['HostConfig'], 'memory_ci_unexpected_container_change')
        require(after.pg_id == cid and after.pg_volume == PG_VOLUME
                and changed['State']['Pid'] == original['State']['Pid']
                and changed['State']['StartedAt'] == original['State']['StartedAt']
                and changed['RestartCount'] == original['RestartCount']
                and changed['Config'] == original['Config'] and changed['Mounts'] == original['Mounts'],
                'memory_ci_postgres_recreated')
        require(_kernel(changed['State']['Pid'],memory.BENCHMARK_BYTES)==kernel_before,
                'memory_ci_kernel_identity_changed')
        new_config = after._json(after._compose(context, budget, ['config', '--format', 'json']))
        validate_config(new_config, context.source, context.image, postgres_memory_bytes=memory.BENCHMARK_BYTES)
        for key in ('mem_limit', 'memswap_limit'):
            new_config['services']['postgres'][key] = old_config['services']['postgres'][key]
        require(new_config == old_config, 'memory_ci_unexpected_compose_change')
        require(after._inventory(budget, candidate) == full_before, 'memory_ci_inventory_changed')
        recovery = after.recover(context, budget)
        require(recovery == {'strategy':'stop_candidate_keep_database','database_preserved':True,
                            'new_acknowledgements_preserved':True,'database_restored':False},
                'memory_ci_recovery_failed')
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
