"""Read-only candidate page assessment; no cleanup SQL, permission or runtime hook.

Core rows remain required locally. ACK alone never establishes remote custody.
Connection/source factories must enforce their own native checkout deadlines;
the aggregate clock refuses late results, not arbitrary blocking Python hooks.
The authenticated protected registry and history source are external inputs;
this diagnostic cannot replace a mutation fence or qualify hosted retention.
"""
import time

from .archive_codec import ArchiveIntegrityError, ArchiveLimit, encoded, sha256
from .outbox_packing import envelope
from .rotation_scope import CYCLE_ORIGIN, _scope, _uuid

MAX_ROWS = 50
MAX_BYTES = 256 * 1024
MAX_SECONDS = 20
REQUEST_SECONDS = 4


def inspect_page(connection_factory, source, manifest, manifest_sha256, *, generation,
                 after_id=0, limit=MAX_ROWS, clock=time.monotonic):
    scope, protected = _scope(manifest, manifest_sha256)
    if (_uuid(generation) in protected or type(after_id) is not int or not 0 <= after_id < 2**63
            or type(limit) is not int or not 1 <= limit <= MAX_ROWS):
        raise ArchiveIntegrityError('invalid or protected retention page')
    if (getattr(source, 'origin_id', None) != CYCLE_ORIGIN
            or getattr(source, 'generation_id', None) != generation):
        raise ArchiveIntegrityError('exact scoped history reader required')
    deadline = clock() + MAX_SECONDS
    with connection_factory() as db, db.transaction():
        db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
        db.execute("SET LOCAL statement_timeout='4s'; SET LOCAL lock_timeout='75ms'; SET LOCAL transaction_timeout='20s'")
        identity = db.execute("""SELECT current_database()='tradebot_pp'
            AND session_user='tradebot_reader' AND current_user='tradebot_reader'
            AND current_setting('transaction_read_only')='on'
            AND EXISTS (SELECT FROM ops.environment_identity WHERE environment='preprod') AS valid""").fetchone()
        if not identity or identity['valid'] is not True:
            raise ArchiveIntegrityError('restricted local reader required')
        registry = db.execute("""SELECT origin_id,generation_id,slot FROM archive.generations
            WHERE generation_id=ANY(%s::text[]) ORDER BY generation_id""", (list(protected),)).fetchall()
        if sorted([[row['origin_id'],row['generation_id'],row['slot']] for row in registry]) != sorted(scope['protected']):
            raise ArchiveIntegrityError('protected registry changed')
        target = db.execute("""SELECT state,hold_reason,
            EXISTS (SELECT FROM ops.writer_state w WHERE w.generation_id=g.generation_id
                AND (w.collector_enabled OR w.collector_session_id IS NOT NULL
                     OR w.collector_lease_expires_at IS NOT NULL)) AS writer
            FROM archive.generations g WHERE origin_id=%s AND generation_id=%s""",
            (CYCLE_ORIGIN,generation)).fetchone()
        if not target or target['state'] not in ('sealed','verified') or target['hold_reason'] or target['writer']:
            raise ArchiveIntegrityError('target is not sealed and ownership-free')
        rows = db.execute("""WITH selected AS MATERIALIZED (
            SELECT o.*,sum(octet_length(payload::text)+octet_length(entity_id)+octet_length(entity_type)+256) OVER () total_bytes
            FROM (SELECT * FROM ops.outbox WHERE origin_id=%s AND generation_id=%s AND id>%s
                  ORDER BY id LIMIT %s) o)
            SELECT id,origin_id,generation_id,
                CASE WHEN total_bytes<=%s THEN entity_type END entity_type,
                CASE WHEN total_bytes<=%s THEN entity_id END entity_id,content_hash,acknowledged_at,
                CASE WHEN total_bytes<=%s THEN payload END payload,
                total_bytes>%s AS oversized,
                CASE WHEN entity_type='core.protected_evidence' THEN
                    EXISTS (SELECT FROM core.snapshot_evidence s WHERE s.origin_id=o.origin_id
                        AND s.evidence_id=o.payload->>'evidence_id') OR
                    EXISTS (SELECT FROM core.outcomes s WHERE s.origin_id=o.origin_id
                        AND s.evidence_id=o.payload->>'evidence_id') ELSE false END referenced
            FROM selected o ORDER BY id""", (CYCLE_ORIGIN,generation,after_id,limit,MAX_BYTES,MAX_BYTES,MAX_BYTES,MAX_BYTES)).fetchall()
        if any(row['oversized'] for row in rows):
            raise ArchiveLimit('retention page byte limit')
        records = [envelope(row) for row in rows]
        if len(encoded(records)) > MAX_BYTES:
            raise ArchiveLimit('retention canonical page byte limit')
        blockers = []
        for row in rows:
            if row['acknowledged_at'] is None: blockers.append({'id':row['id'],'reason':'unacknowledged'})
            # Existing raw-retirement predicates still require the local full
            # protected-evidence envelope. A future custody-aware finalizer is
            # necessary before even an unreferenced copy can be compacted.
            if row['entity_type']=='core.protected_evidence':
                blockers.append({'id':row['id'],'reason':'retirement_payload_dependency'})
            if row['referenced']: blockers.append({'id':row['id'],'reason':'deterministic_reference'})
        verified = False
        if records and not blockers:
            remaining = min(REQUEST_SECONDS, deadline-clock())
            if remaining <= 0: raise ArchiveLimit('retention page deadline')
            archived, _ = source.read_retirement_revisions(records,max_bytes=MAX_BYTES,timeout_seconds=remaining)
            if encoded(archived) != encoded(records):
                raise ArchiveIntegrityError('retention exact hosted replay mismatch')
            verified = True
        if clock() >= deadline: raise ArchiveLimit('retention page deadline')
        custody = [dict(id=r['id'],generation_id=r['generation_id'],entity_type=r['entity_type'],
            origin_id=CYCLE_ORIGIN,revision_key=[CYCLE_ORIGIN,generation,r['id']],
            entity_id=r['entity_id'],content_hash=r['content_hash'],payload_sha256=sha256(encoded(r['payload'])),
            envelope_sha256=sha256(encoded(r)),envelope_bytes=len(encoded(r))) for r in records]
    return dict(format='shared-payload-retention-page-v1',origin=CYCLE_ORIGIN,generation=generation,
        after_id=after_id,last_id=records[-1]['id'] if records else after_id,rows=len(records),
        scope='exact bounded ID page only, not complete generation',blockers=blockers,
        exact_archive_replay_verified=verified,compact_custody=custody,
        compact_custody_sha256=sha256(encoded(custody)),core_cleanup='unsupported_keep_all_core_rows',
        provider_authority='supabase-unqualified',cleanup_authorized=False,retirement_authorized=False,
        missing_gates=['fresh mutation-time fence and protected/reference recheck',
            'real immutable hosted revision and policy qualification',
            'durable custody plus archive-only query/replay routing before local cleanup'])
