"""Preserve the original metadata digest using bounded native text-ordered ranges."""
import hashlib
import re

from controller import require
from outbox_inventory import work_time

# Preserve the previous qualification's cardinality bound. PostgreSQL's
# unchanged19s statement/64MiB temporary-file guards can refuse earlier.
MAX_ROWS = 64 * 1024**2 // 32
FETCH_ROWS = 512
HEX = re.compile(r'[0-9a-f]{64}')
ROWS_PER_SORT = 400_000


def _range_filters(exchange, table, fingerprint, expected):
    # A pivot is a real hex value sampled and ordered by PostgreSQL, not a
    # lexical prefix. The predicates and ORDER BY use the original collation.
    parts = (expected + ROWS_PER_SORT - 1) // ROWS_PER_SORT
    if table != 'raw.events' or parts <= 1:
        return ['']
    sample = exchange(f"""SELECT to_json(fingerprint) FROM
        (SELECT {fingerprint} AS fingerprint FROM {table} LIMIT {FETCH_ROWS}) sampled
        ORDER BY fingerprint;""")
    require(isinstance(sample, list) and len(sample) == min(FETCH_ROWS, expected)
            and all(isinstance(value, str) and HEX.fullmatch(value) for value in sample),
            'metadata_snapshot_invalid')
    candidates = (sample[len(sample) * index // parts] for index in range(1, parts))
    pivots = list(dict.fromkeys(candidates))
    predicates = []
    lower = None
    for upper in [*pivots, None]:
        comparisons = []
        if lower is not None:
            comparisons.append(f"fingerprint >= '{lower}'")
        if upper is not None:
            comparisons.append(f"fingerprint < '{upper}'")
        predicates.append('WHERE ' + ' AND '.join(comparisons))
        lower = upper
    return predicates


def metadata_digest(exchange, table, identity, budget, directory):
    # table/identity are the fixed controller inventory map. directory remains
    # an interface argument; this path creates no host scratch or extra files.
    work_time(budget)
    require(exchange("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; SET LOCAL statement_timeout='19s';") == [],
            'metadata_snapshot_invalid')
    manifest = exchange(f'SELECT to_json(count(*)) FROM {table};')
    require(isinstance(manifest,list) and len(manifest)==1 and type(manifest[0]) is int
            and manifest[0]>=0,'metadata_snapshot_invalid')
    expected = manifest[0]
    require(expected <= MAX_ROWS, 'metadata_inventory_limit')
    # ORDER BY retains PostgreSQL's actual text collation, including ICU
    # numeric order. OFFSET0 keeps JSON wire projection above the single sort
    # so it stores one text fingerprint instead of both JSON and text copies.
    fingerprint = f"encode(sha256(convert_to(jsonb_build_array({identity})::text,'UTF8')),'hex')"
    outer = hashlib.sha256()
    page = hashlib.sha256()
    count = 0
    for index, predicate in enumerate(_range_filters(exchange, table, fingerprint, expected)):
        if index:
            require(exchange('CLOSE metadata_hashes;') == [], 'metadata_snapshot_invalid')
        work_time(budget)
        # OFFSET 0 keeps the narrow fingerprint projected before its range
        # comparisons; JSON is formed only after the native range sort.
        if predicate:
            ordered = f"""SELECT fingerprint FROM (
                SELECT {fingerprint} AS fingerprint FROM {table} OFFSET 0
            ) inputs {predicate} ORDER BY fingerprint OFFSET 0"""
        else:
            ordered = f"SELECT {fingerprint} AS fingerprint FROM {table} ORDER BY fingerprint OFFSET 0"
        require(exchange(f"""DECLARE metadata_hashes NO SCROLL CURSOR FOR
            SELECT to_json(fingerprint) FROM ({ordered}) ordered_hashes;""") == [],
                'metadata_snapshot_invalid')
        while True:
            work_time(budget)
            batch = exchange(f'FETCH FORWARD {FETCH_ROWS} FROM metadata_hashes;')
            require(isinstance(batch,list) and len(batch)<=FETCH_ROWS,'metadata_snapshot_invalid')
            if not batch:
                break
            require(count + len(batch) <= expected, 'metadata_snapshot_invalid')
            for digest in batch:
                require(isinstance(digest,str) and HEX.fullmatch(digest), 'metadata_invalid_hash')
                page.update(digest.encode('ascii'))
                count += 1
                if count % 1024 == 0:
                    outer.update(page.hexdigest().encode('ascii'))
                    page = hashlib.sha256()
    require(count == expected, 'metadata_snapshot_invalid')
    if count % 1024:
        outer.update(page.hexdigest().encode('ascii'))
    work_time(budget)
    require(exchange('CLOSE metadata_hashes; COMMIT;') == [], 'metadata_snapshot_invalid')
    return {'count':count,'digest':outer.hexdigest()}
