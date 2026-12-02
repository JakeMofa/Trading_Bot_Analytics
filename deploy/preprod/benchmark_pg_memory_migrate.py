"""Apply the Benchmark 512 MiB -> 1 GiB PostgreSQL quota to an existing OFF stack.

The default prints the proposed action without opening Docker or PostgreSQL.
A persisted attempt with no accepted profile requires operator reconciliation.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import tempfile
import uuid

import benchmark_pg_memory as memory
from controller import BENCHMARK_INSTANCE, Budget, DeploymentHold, HostBinding, _secure_file, require
from install_controller import AUTHORITY, LIB, PROBE_AUTHORITY, RAW_ARCHIVE_AUTHORITY, STAGING
from linux_actions import LinuxActions, PG_COMMAND, PG_IMAGE, PROJECT, canonical_mounts
from structured_probe_control import ARCHIVE_STATE, SYNC_STATE
from transition_control import (DISPLAY_ORIGIN, ENTER_AUTHORITY, HEX64, ON_AUTHORITY, TransitionRequest,
                                _candidate, _read_active, require_no_trial_authority_rebind)
from watch_service import INTENT, LOCK

ATTEMPT = STAGING / 'benchmark-pg-memory-1g-attempt.json'
ANCHOR = '8b7c3058-c10c-4900-89c9-2d7569fca67d'
MAX_PROOF_AGE_SECONDS = 900


def _count(value):
    return type(value) is int and value >= 0


def _digest(value):
    return isinstance(value, str) and HEX64.fullmatch(value) is not None


def _fingerprint(value):
    return (type(value) is dict and _count(value.get('n')) and _digest(value.get('digest')))


def _fresh(proof):
    observed = datetime.fromisoformat(proof['observed_at_utc'])
    require(observed.tzinfo is not None and
            0 <= (datetime.now(timezone.utc) - observed).total_seconds() <= MAX_PROOF_AGE_SECONDS,
            'stale_postgres_preservation_proof')


def validate_proof(proof):
    require(type(proof['version']) is int and proof['version'] == 1
            and proof['instance'] == BENCHMARK_INSTANCE and proof['origin'] == DISPLAY_ORIGIN
            and proof['generation'] == ANCHOR and proof['postgres_volume'] == memory.POSTGRES_VOLUME
            and _digest(proof['postgres_id']) and _count(proof['epoch']), 'wrong_postgres_preservation_scope')
    _fresh(proof)
    retained = proof['retained']
    require(type(retained) is list and len(retained) == 20
            and len({r['id'] for r in retained}) == 20, 'retained_postgres_proof_incomplete')
    for row in retained:
        require(str(uuid.UUID(row['id'])) == row['id'] and row['id'] != ANCHOR
                and row['origin'].startswith('pp-live-') and row['origin'] != DISPLAY_ORIGIN
                and row['slot'] in ('A', 'B') and row['state'] in ('prepared','collecting','sealed','verified','retired')
                and _digest(row['catalog']) and _fingerprint(row['raw'])
                and _fingerprint(row['outbox']) and _count(row['outbox']['ack'])
                and row['outbox']['ack'] <= row['outbox']['n'], 'invalid_retained_postgres_proof')
    current = proof['current']
    box = current['outbox']
    require(_fingerprint(current['raw']) and current['raw']['n'] > 0 and _fingerprint(box)
            and _count(box['acks']) and box['n'] == box['acks'] and box['n'] > 0
            and _count(box['hi']) and box['hi'] > 0, 'invalid_current_postgres_proof')


@contextmanager
def controller_lock():
    meta = LOCK.parent.lstat()
    require(stat.S_ISDIR(meta.st_mode) and meta.st_uid == 0 and not meta.st_mode & 0o022, 'unsafe_controller_lock')
    fd = os.open(LOCK, os.O_RDWR | os.O_NOFOLLOW)
    try:
        meta = os.fstat(fd)
        require(stat.S_ISREG(meta.st_mode) and meta.st_uid == 0 and stat.S_IMODE(meta.st_mode) == 0o600
                and meta.st_nlink == 1, 'unsafe_controller_lock')
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def _new_file(path, value):
    """Publish an fsynced 0600 file without overwriting another observation."""
    info = path.parent.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022, 'unsafe_memory_receipt_directory')
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as scratch:
            name = scratch.name
            try:
                scratch.write((json.dumps(value, sort_keys=True) + '\n').encode())
                scratch.flush()
                os.fsync(scratch.fileno())
                os.link(name, path, follow_symlinks=False)
            finally:
                os.unlink(name)
        os.fsync(directory)
    finally:
        os.close(directory)


def no_authority(budget):
    require_no_trial_authority_rebind()
    for path in (INTENT, SYNC_STATE, ARCHIVE_STATE, AUTHORITY/'authorization.json', ENTER_AUTHORITY,
                 ON_AUTHORITY, PROBE_AUTHORITY, RAW_ARCHIVE_AUTHORITY, AUTHORITY/'forward-bootstrap.json'):
        require(not os.path.lexists(path), 'outstanding_postgres_migration_authority')
    ids = budget.run(['docker', 'ps', '--quiet', '--no-trunc', '--filter', 'label=com.docker.compose.project='+PROJECT,
                      '--filter', 'label=com.docker.compose.oneoff=True'],
                     env=LinuxActions._environment('unused'), timeout=5)
    require(not ids.strip(), 'running_postgres_migration_oneoff')


def _kernel(pid, expected):
    process = Path('/proc') / str(pid)
    fields = (process/'stat').read_text().rsplit(')', 1)[1].split()
    start_ticks = int(fields[19])
    groups = [s[3:] for s in (process/'cgroup').read_text().splitlines() if s.startswith('0::/')]
    require(len(groups) == 1 and '..' not in Path(groups[0]).parts, 'unknown_postgres_cgroup')
    group = Path('/sys/fs/cgroup') / groups[0].lstrip('/')
    require(int((group/'memory.max').read_text()) == expected and
            int((group/'memory.swap.max').read_text()) == 0 and int((group/'memory.swap.current').read_text()) == 0,
            'wrong_postgres_kernel_quota')
    return (Path('/proc/sys/kernel/random/boot_id').read_text().strip(), start_ticks, group.stat().st_ino,
            (group/'cpu.max').read_text().strip())


def _writer_check(actions, budget, proof):
    # The constants are fixed watch identities. Only current counts and the epoch come from the proof.
    query = f"""SELECT json_build_object(
        'global_off',NOT EXISTS (SELECT FROM ops.writer_state WHERE collector_enabled OR
            collector_session_id IS NOT NULL OR collector_lease_expires_at IS NOT NULL),
        'epoch',w.epoch,'current',w.generation_id,'slot',g.slot,'state',g.state,'hold',g.hold_reason,
        'pending',EXISTS(SELECT FROM ops.outbox WHERE origin_id=w.origin_id AND acknowledged_at IS NULL),
        'high',(SELECT id FROM ops.outbox WHERE origin_id=w.origin_id AND generation_id=w.generation_id ORDER BY id DESC LIMIT 1),
        'acks',(SELECT (cursor->>'rows')::bigint FROM archive.checkpoints WHERE origin_id=w.origin_id AND
                 generation_id=w.generation_id AND consumer='structured:verified-acks-v1'),
        'catalog',(SELECT json_object_agg(generation_id::text,encode(sha256(convert_to(to_jsonb(r)::text,'UTF8')),'hex'))
                   FROM archive.generations r WHERE origin_id LIKE 'pp-live-%' AND origin_id<>w.origin_id),
        'postmaster',pg_postmaster_start_time(),'role',session_user,'read_only',current_setting('transaction_read_only'),
        'durable',ARRAY[current_setting('fsync'),current_setting('full_page_writes'),current_setting('synchronous_commit'),
                        current_setting('autovacuum'),current_setting('data_checksums')])
        FROM ops.writer_state w JOIN archive.generations g USING(origin_id,generation_id)
        WHERE w.origin_id='{DISPLAY_ORIGIN}'"""
    row = json.loads(actions._reader_sql(budget, "SET LOCAL timezone='UTC'; "+query))
    box = proof['current']['outbox']
    require(row['global_off'] is True and row['epoch'] == proof['epoch'] and row['current'] == ANCHOR
            and row['slot'] == 'A' and row['state'] == 'collecting' and row['hold'] is None
            and row['pending'] is False and (row['high'],row['acks']) == (box['hi'],box['acks'])
            and row['catalog'] == {r['id']:r['catalog'] for r in proof['retained']}
            and row['role'] == 'tradebot_reader' and row['read_only'] == 'on'
            and row['durable'] == ['on'] * 5, 'postgres_frozen_state_changed')
    return row['postmaster']


def state(actions, budget, proof, expected):
    cid = proof['postgres_id']
    row, = actions._inspect(budget,[cid])
    limits = dict(row['HostConfig'])
    state = row['State']
    mounts = [m for m in row['Mounts'] if m['Destination'] == '/var/lib/postgresql/data']
    require(row['Id'] == cid and row['Name'] == '/'+PROJECT+'-postgres-1' and state['Running'] is True
            and state['OOMKilled'] is False and state['Pid'] > 1 and _count(row['RestartCount'])
            and row['Config']['Image'] == PG_IMAGE and row['Config']['Cmd'] == PG_COMMAND
            and limits['NanoCpus'] == 1_000_000_000 and limits.pop('Memory') == expected
            and limits.pop('MemorySwap') == expected and len(mounts) == 1 and mounts[0]['Type'] == 'volume'
            and mounts[0]['Name'] == memory.POSTGRES_VOLUME, 'postgres_migration_runtime_changed')
    bound = {k:row[k] for k in ('Id','Name','Image','Config','Mounts','RestartCount')}
    bound['Mounts'] = canonical_mounts(bound['Mounts'])
    bound['limits'] = limits
    bound['process'] = [state['Pid'], state['StartedAt'], _kernel(state['Pid'],expected)]
    bound['postmaster'] = _writer_check(actions,budget,proof)
    return hashlib.sha256(json.dumps(bound,sort_keys=True).encode()).hexdigest()


def host_headroom():
    # In addition to the existing 1 GiB host reserve, leave room for the
    # extra 512 MiB the database may actually consume after raising its limit.
    info = Path('/proc/meminfo').read_text()
    entry = re.search(r'^MemAvailable:\s+(\d+) kB$', info, re.MULTILINE)
    require(entry is not None and int(entry.group(1)) >= 1536 * 1024,
            'insufficient_postgres_migration_headroom')


def change(actions, budget, proof, proof_hash):
    old = memory.resolve_profile()
    require(old.profile_id == memory.DEFAULT_PROFILE and not os.path.lexists(ATTEMPT), 'postgres_migration_requires_reconciliation')
    no_authority(budget)
    before = state(actions,budget,proof,memory.DEFAULT_BYTES)
    _fresh(proof)
    host_headroom()
    old.assert_unchanged()
    _new_file(ATTEMPT,dict(from_profile=old.profile_id,to_profile=memory.BENCHMARK_PROFILE,
                            postgres_id=proof['postgres_id'],preservation_sha256=proof_hash,identity_sha256=before))
    cid = proof['postgres_id']
    budget.run(['docker','update','--memory','1g','--memory-swap','1g',cid],
               env=actions._environment('unused'),timeout=15)
    no_authority(budget)
    require(state(actions,budget,proof,memory.BENCHMARK_BYTES) == before, 'postgres_migration_identity_changed')
    old.assert_unchanged()
    doc = dict(version=1,profile_id=memory.BENCHMARK_PROFILE,instance=BENCHMARK_INSTANCE,postgres_id=cid,
               postgres_volume=memory.POSTGRES_VOLUME,memory_bytes=memory.BENCHMARK_BYTES,memory_swap_bytes=memory.BENCHMARK_BYTES)
    _new_file(memory.PROFILE_PATH,doc)
    accepted = memory.resolve_profile()
    require(accepted.profile_id == memory.BENCHMARK_PROFILE and accepted.postgres_id == cid, 'postgres_memory_publication_unproven')
    return dict(profile_id=accepted.profile_id,postgres_id=cid,receipt_sha256=accepted.receipt_sha256,
                preservation_sha256=proof_hash,unchanged_identity_sha256=before,collector_enabled=False)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--preservation',type=Path)
    parser.add_argument('--sha256')
    args = parser.parse_args(argv)
    if not args.apply:
        print(json.dumps(dict(dry_run=True,from_bytes=memory.DEFAULT_BYTES,to_bytes=memory.BENCHMARK_BYTES)))
        return 0
    try:
        binding = HostBinding.from_marker()
        require(binding.hostname == BENCHMARK_INSTANCE, 'postgres_memory_wrong_host')
        require(args.preservation is not None and _digest(args.sha256), 'missing_postgres_preservation_proof')
        raw, info = _secure_file(args.preservation)
        require(stat.S_IMODE(info.st_mode) == 0o600 and hashlib.sha256(raw).hexdigest() == args.sha256,
                'postgres_preservation_digest_mismatch')
        proof = json.loads(raw,object_pairs_hook=memory._unique_object)
        validate_proof(proof)
        with controller_lock():
            active = _read_active()
            require(active['state'] == 'generated_restored' and active['instance'] == BENCHMARK_INSTANCE
                    and active['source_sha'] == proof['source_sha'] and active.get('initial_a') == ANCHOR
                    and active.get('trial_origin') == DISPLAY_ORIGIN and hashlib.sha256(
                        _secure_file(LIB/'controller.pyz',private=False)[0]).hexdigest() == active['controller_sha256'],
                    'postgres_migration_requires_restored_watch')
            budget = Budget(90)
            request = TransitionRequest('leave',active['source_sha'],active['artifact_sha256'],
                                        active['controller_sha256'],active['image_id'],instance=active['instance'])
            context = _candidate(request)
            actions = LinuxActions(watch_diagnostics=True)
            actions._postgres(context,budget)
            require(actions.pg_id == proof['postgres_id'] and actions.pg_volume == memory.POSTGRES_VOLUME,
                    'postgres_migration_identity_changed')
            print(json.dumps(change(actions,budget,proof,args.sha256),sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, DeploymentHold) as error:
        # Only fixed controller failure codes are public. Child output can contain environment details.
        print(json.dumps(dict(gate='BLOCKED',reason=str(error) if isinstance(error,DeploymentHold)
                              else 'postgres_migration_unproven',inspect_attempt_before_retry=True)))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
