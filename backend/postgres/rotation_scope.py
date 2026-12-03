"""Read-only planning for a future Benchmark cycle. Neither a permit nor a runtime entrypoint."""
from hashlib import sha256
import json
import re
from uuid import UUID

from .cloud_origin_binding import DISPLAY_ORIGIN


CYCLE_ORIGIN = 'pp-live-pp-benchmark-cycle-01'
FORMAT = 'benchmark-cycle-planning-v1'
LINEAGE = 'rotation:cycle-planning-v1'


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _uuid(value):
    _require(isinstance(value, str) and len(value) == 36 and str(UUID(value)) == value,
             'canonical UUID required')
    return value


def _scope(raw, expected_digest):
    """The caller must independently authenticate the manifest and its digest."""
    _require(isinstance(raw, bytes) and 0 < len(raw) <= 8192 and
             sha256(raw).hexdigest() == expected_digest, 'protected manifest digest mismatch')
    scope = json.loads(raw)
    _require(isinstance(scope, dict) and set(scope) == {
        'format', 'origin', 'source_sha', 'nonce', 'anchor', 'protected'
    } and scope['format'] == FORMAT and scope['origin'] == CYCLE_ORIGIN,
             'wrong cycle scope')
    _require(isinstance(scope['source_sha'], str) and re.fullmatch('[a-f0-9]{40}', scope['source_sha']),
             'invalid release source')
    _uuid(scope['anchor'])
    _uuid(scope['nonce'])
    rows = scope['protected']
    _require(isinstance(rows, list) and len(rows) == 22, 'protected catalog size changed')
    ids = set()
    watch_slots = []
    for row in rows:
        _require(isinstance(row, list) and len(row) == 3, 'invalid protected identity')
        origin, generation, slot = row
        _require(isinstance(origin, str) and 0 < len(origin) <= 128 and
                 origin != CYCLE_ORIGIN and slot in ('A', 'B'), 'invalid protected origin or slot')
        ids.add(_uuid(generation))
        if origin == DISPLAY_ORIGIN:
            watch_slots.append(slot)
    _require(sorted(watch_slots) == ['A', 'B'] and len(ids) == 22 and scope['anchor'] not in ids,
             'protected generation registry inconsistent')
    return scope, ids


def inspect_candidate(db, manifest, manifest_sha256, *, origin, sealed, collecting, epoch, session):
    """Inspect exact local identities in one statement on a fresh read-only reader transaction.

    Eligibility only describes a sealed 72-hour generation with its observed successor.
    Cloud custody, history replay, shared payload retention and drop authority remain separate.
    The proposed per-generation lineage checkpoints must be issued by a qualified future switcher.
    """
    scope, protected = _scope(manifest, manifest_sha256)
    _require(origin == CYCLE_ORIGIN and _uuid(sealed) not in protected and
             _uuid(collecting) not in protected and sealed != collecting, 'protected or invalid target')
    _uuid(session)
    _require(type(epoch) is int and epoch > 0, 'invalid writer epoch')

    row = db.execute("""
        SELECT s.generation_id AS sealed, n.generation_id AS collecting, w.epoch
        FROM archive.generations s
        JOIN archive.generations n ON n.origin_id=s.origin_id AND n.generation_id=%(collecting)s
        JOIN archive.generations a ON a.origin_id=s.origin_id AND a.generation_id=%(anchor)s AND a.slot='A'
        JOIN ops.writer_state w ON w.origin_id=n.origin_id AND w.generation_id=n.generation_id
        JOIN archive.checkpoints cs ON (cs.origin_id,cs.generation_id)=(s.origin_id,s.generation_id)
            AND cs.consumer=%(consumer)s
        JOIN archive.checkpoints cn ON (cn.origin_id,cn.generation_id)=(n.origin_id,n.generation_id)
            AND cn.consumer=%(consumer)s
        WHERE current_database()='tradebot_pp' AND session_user='tradebot_reader' AND current_user='tradebot_reader'
            AND current_setting('transaction_read_only')='on'
            AND current_setting('transaction_isolation')='read committed'
            AND EXISTS (SELECT FROM ops.environment_identity WHERE environment='preprod' AND foundation_version=1)
            AND s.origin_id=%(origin)s AND s.generation_id=%(sealed)s
            AND cs.cursor=%(lineage)s::jsonb AND cn.cursor=%(lineage)s::jsonb
            AND s.slot<>n.slot AND s.state IN ('sealed','verified') AND s.hold_reason IS NULL
            AND s.seal_count IS NOT NULL AND s.started_at>=a.started_at
            AND s.sealed_at-s.started_at>=interval '72 hours' AND s.sealed_at=n.started_at
            AND n.started_at<=statement_timestamp() AND n.hold_reason IS NULL AND n.state='collecting'
            AND w.epoch=%(epoch)s AND w.collector_session_id=%(session)s AND w.collector_enabled
            AND w.collector_lease_expires_at>clock_timestamp()
            AND NOT EXISTS (SELECT FROM ops.writer_state other WHERE other.origin_id LIKE 'pp-live-%%'
                AND other.origin_id<>w.origin_id AND other.collector_enabled
                AND other.collector_lease_expires_at>clock_timestamp())
            AND NOT EXISTS (SELECT FROM (VALUES (s.generation_id,s.partition_name),
                        (n.generation_id,n.partition_name)) slot(id,name)
                WHERE NOT EXISTS (SELECT FROM pg_inherits i JOIN pg_class child ON child.oid=i.inhrelid
                    WHERE i.inhparent='raw.events'::regclass AND child.relnamespace='raw'::regnamespace
                    AND child.relname=slot.name
                    AND pg_get_expr(child.relpartbound,child.oid)=format('FOR VALUES IN (%%L)',slot.id)))
    """, dict(origin=origin, sealed=sealed, collecting=collecting, epoch=epoch, session=session,
              anchor=scope['anchor'], consumer=LINEAGE,
              lineage=json.dumps(dict(manifest_sha256=manifest_sha256, nonce=scope['nonce'],
                                      source_sha=scope['source_sha'], anchor=scope['anchor'])))).fetchone()
    _require(row is not None, 'cycle lineage, age, partition or live writer unverified')
    return dict(scope=FORMAT, origin=origin, sealed=sealed, collecting=collecting, epoch=epoch,
                manifest_sha256=manifest_sha256, planning_eligible=True, admission=False, retirement=False)
