"""Bounded metadata reads for offline qualification of large sealed archives.

This is deliberately not wired into a live archive or retirement command. A page
cursor is not a verified checkpoint, and reading metadata grants no deletion
authority. Callers must independently authenticate object versions and bodies.
"""
from dataclasses import dataclass
import re
import uuid

from .archive_codec import ArchiveIntegrityError, ArchiveLimits, encoded, sha256


_HEX = re.compile(r"[0-9a-f]{64}")
_MANIFEST = re.compile(r"raw\.events:([0-9]{12})")
MAX_PAGE_ROWS = 128
MAX_PAGE_BYTES = 2 * 1024**2


@dataclass(frozen=True)
class ManifestBinding:
    origin_id: str
    generation_id: str
    seal_hash: str
    seal_count: int

    def __post_init__(self):
        if (not isinstance(self.origin_id, str) or not self.origin_id
                or len(self.origin_id.encode('utf8')) > 128 or '\0' in self.origin_id
                or not isinstance(self.generation_id, str)
                or str(uuid.UUID(self.generation_id)) != self.generation_id
                or not isinstance(self.seal_hash, str) or not _HEX.fullmatch(self.seal_hash)
                or type(self.seal_count) is not int or self.seal_count < 0):
            raise ValueError('exact origin, canonical generation and sealed inventory required')


@dataclass(frozen=True)
class ManifestPage:
    items: tuple
    next_after: str | None
    complete: bool
    # Metadata completion is not object verification or retirement authority.
    deletion_authorized: bool = False


def read_page(connection, binding, *, after=None, page_rows=MAX_PAGE_ROWS,
              limits=None):
    """Read at most one keyset page in the caller's read-only transaction.

    Every page rechecks the expected verified seal. The streaming compiler must
    still validate the complete ordered inventory against that seal; a caller
    cannot turn an arbitrary ``after`` into evidence of the skipped prefix.
    """
    if not isinstance(binding, ManifestBinding):
        raise TypeError('ManifestBinding required')
    if type(page_rows) is not int or not 1 <= page_rows <= MAX_PAGE_ROWS:
        raise ValueError('metadata page must contain 1..128 manifests')
    match = _MANIFEST.fullmatch(after) if isinstance(after, str) else None
    if after is not None and match is None:
        raise ValueError('canonical manifest cursor required')
    first_sequence = int(match[1]) + 1 if match else 0
    limits = ArchiveLimits() if limits is None else limits
    if not isinstance(limits, ArchiveLimits):
        raise TypeError('ArchiveLimits required')
    state = connection.execute(
        "SELECT current_setting('transaction_read_only') AS read_only"
    ).fetchone()
    if not state or state['read_only'] != 'on':
        raise ArchiveIntegrityError('manifest paging requires a read-only transaction')
    # A single statement binds the generation seal and page to one MVCC
    # snapshot even under READ COMMITTED. LEFT JOIN distinguishes a valid empty
    # page from an absent/changed binding without another racy SELECT.
    rows = connection.execute(
        """SELECT chunk.* FROM archive.generations g
           LEFT JOIN LATERAL (
             SELECT true AS item_exists,m.origin_id,m.generation_id,
                    CASE WHEN octet_length(m.manifest_id)=23 THEN m.manifest_id END AS manifest_id,
                    m.format_version,m.sha256,m.row_count,m.byte_count,m.verified_at,
                    CASE WHEN octet_length(m.object_key)<=1024 THEN m.object_key END AS object_key,
                    CASE WHEN octet_length(m.coverage::text)<=8192 THEN m.coverage END AS coverage
             FROM archive.manifests m
             WHERE m.origin_id=g.origin_id AND m.generation_id=g.generation_id
               AND m.manifest_id>%s
             ORDER BY m.manifest_id LIMIT %s
           ) chunk ON true
           WHERE g.origin_id=%s AND g.generation_id=%s AND g.state='verified'
             AND g.hold_reason IS NULL AND g.seal_hash=%s AND g.seal_count=%s
           ORDER BY chunk.manifest_id""",
        (after or '', page_rows + 1, binding.origin_id, binding.generation_id,
         binding.seal_hash, binding.seal_count),
    ).fetchall()
    if not rows:
        raise ArchiveIntegrityError('verified manifest binding changed or is absent')
    if len(rows) == 1 and rows[0]['item_exists'] is None:
        rows = []
    if len(rows) > page_rows + 1:
        raise ArchiveIntegrityError('manifest page exceeds SQL row bound')
    for offset, item in enumerate(rows):
        sequence = (_MANIFEST.fullmatch(item['manifest_id'])
                    if isinstance(item['manifest_id'], str) else None)
        coverage = item['coverage']
        if (not sequence or int(sequence[1]) != first_sequence + offset
                or item['origin_id'] != binding.origin_id
                or str(item['generation_id']) != binding.generation_id
                or type(item['format_version']) is not int or item['format_version'] != 1
                or item['verified_at'] is None
                or type(item['row_count']) is not int or not 0 <= item['row_count'] <= limits.max_rows
                or type(item['byte_count']) is not int or not 0 < item['byte_count'] <= limits.max_object_bytes
                or not isinstance(item['sha256'], str) or not _HEX.fullmatch(item['sha256'])
                or not isinstance(coverage, dict)
                or type(coverage.get('format_version')) is not int
                or coverage.get('format_version') != 1 or coverage.get('dataset') != 'raw.events'
                or coverage.get('origin_id') != binding.origin_id
                or coverage.get('generation_id') != binding.generation_id
                or type(coverage.get('decoded_bytes')) is not int
                or not 0 < coverage['decoded_bytes'] <= limits.max_decoded_bytes
                or item['object_key'] != (f'raw-v1/{sha256(binding.origin_id.encode())}/'
                                          f'{binding.generation_id}/{item["sha256"]}.jsonl.gz')):
            raise ArchiveIntegrityError('invalid or discontinuous manifest metadata')
    if len(encoded(rows)) > MAX_PAGE_BYTES:
        raise ArchiveIntegrityError('manifest metadata page exceeds byte bound')
    selected = tuple(rows[:page_rows])
    more = len(rows) > page_rows
    return ManifestPage(selected, selected[-1]['manifest_id'] if more else None, not more)
