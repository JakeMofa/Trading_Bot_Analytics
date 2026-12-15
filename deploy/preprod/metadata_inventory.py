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
    # A 32-byte binary sort fits the qualified temporary-file budget here.
    # Accept it only when PostgreSQL verifies every native text-order neighbor.
    if table == 'raw.events' and ROWS_PER_SORT < expected:
        compact = (_compact if expected <= 1_250_000 else _compact_ranges)(
            exchange, table, identity, expected, budget)
        if compact is not None:
            return compact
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


def _compact(exchange, table, identity, expected, budget):
    # Binary ordering is cheaper, but can differ from the database's text
    # collation. PostgreSQL checks each neighboring pair in the same order
    # we consume it. Equal binary keys represent identical hex fingerprints.
    declare = f"""DECLARE metadata_hashes NO SCROLL CURSOR FOR
        SELECT json_build_array(encode(k,'hex'),p IS NULL OR p=k OR encode(p,'hex')<encode(k,'hex'))
        FROM (SELECT k,lag(k) OVER (ORDER BY k) AS p FROM (
            SELECT sha256(convert_to(jsonb_build_array({identity})::text,'UTF8')) AS k
            FROM {table} OFFSET 0) hashes) checked ORDER BY k;"""
    require(exchange(declare) == [], 'metadata_snapshot_invalid')
    outer = hashlib.sha256()
    page = hashlib.sha256()
    count = 0
    while True:
        work_time(budget)
        batch = exchange(f'FETCH FORWARD {FETCH_ROWS} FROM metadata_hashes;')
        require(isinstance(batch, list) and len(batch) <= FETCH_ROWS
                and count + len(batch) <= expected, 'metadata_snapshot_invalid')
        if not batch:
            break
        require(all(isinstance(row, list) and len(row) == 2 and isinstance(row[0], str)
                    and HEX.fullmatch(row[0]) and type(row[1]) is bool for row in batch),
                'metadata_snapshot_invalid')
        if any(not row[1] for row in batch):
            # Discard this partial fold and restart native ranges within the
            # open repeatable-read transaction. SQL/protocol errors propagate.
            require(exchange('CLOSE metadata_hashes;') == [], 'metadata_snapshot_invalid')
            return None
        for fingerprint, _ in batch:
            page.update(fingerprint.encode('ascii'))
            count += 1
            if count % 1024 == 0:
                outer.update(page.hexdigest().encode('ascii'))
                page = hashlib.sha256()
    require(count == expected, 'metadata_snapshot_invalid')
    if count % 1024:
        outer.update(page.hexdigest().encode('ascii'))
    work_time(budget)
    require(exchange('CLOSE metadata_hashes; COMMIT;') == [], 'metadata_snapshot_invalid')
    return {'count': count, 'digest': outer.hexdigest()}


def _compact_ranges(exchange, table, identity, expected, budget):
    # Preserve the compact fast path's complete native-order witness, but
    # bound each binary Sort/WindowAgg with disjoint 32-byte hash ranges.
    # No assumption about uniform distribution weakens the server's own
    # unchanged statement/temp-file guards. Skew and SQL errors still HOLD.
    outer, page = hashlib.sha256(), hashlib.sha256()
    count, previous = 0, None
    for index in range(4):
        work_time(budget)
        lower = f'{index*64:02x}' + '00'*31
        upper = f'{(index+1)*64:02x}' + '00'*31 if index < 3 else None
        conditions = [f"k >= decode('{lower}','hex')"]
        if upper is not None:
            conditions.append(f"k < decode('{upper}','hex')")
        # Carry the prior range's final key into lag: checking only within
        # ranges would silently miss an incompatible native-order boundary.
        default = f"decode('{previous}','hex')" if previous else 'NULL::bytea'
        declare = f"""DECLARE metadata_hashes NO SCROLL CURSOR FOR
            SELECT json_build_array(encode(k,'hex'),p IS NULL OR p=k OR encode(p,'hex')<encode(k,'hex'))
            FROM (SELECT k,lag(k,1,{default}) OVER (ORDER BY k) AS p FROM (
                SELECT k FROM (
                    SELECT sha256(convert_to(jsonb_build_array({identity})::text,'UTF8')) AS k
                    FROM {table} OFFSET 0
                ) inputs WHERE {' AND '.join(conditions)} OFFSET 0
            ) hashes) checked ORDER BY k;"""
        require(exchange(declare) == [], 'metadata_snapshot_invalid')
        while True:
            work_time(budget)
            batch = exchange(f'FETCH FORWARD {FETCH_ROWS} FROM metadata_hashes;')
            require(isinstance(batch,list) and len(batch)<=FETCH_ROWS
                    and count+len(batch)<=expected,'metadata_snapshot_invalid')
            if not batch:
                break
            require(all(isinstance(row,list) and len(row)==2 and isinstance(row[0],str)
                        and HEX.fullmatch(row[0]) and type(row[1]) is bool for row in batch),
                    'metadata_snapshot_invalid')
            if any(not row[1] for row in batch):
                require(exchange('CLOSE metadata_hashes;') == [], 'metadata_snapshot_invalid')
                return None
            for fingerprint, _ in batch:
                page.update(fingerprint.encode('ascii'))
                count += 1
                previous = fingerprint
                if count % 1024 == 0:
                    outer.update(page.hexdigest().encode('ascii'))
                    page = hashlib.sha256()
        require(exchange('CLOSE metadata_hashes;') == [], 'metadata_snapshot_invalid')
    require(count == expected, 'metadata_snapshot_invalid')
    if count % 1024:
        outer.update(page.hexdigest().encode('ascii'))
    work_time(budget)
    require(exchange('COMMIT;') == [], 'metadata_snapshot_invalid')
    return {'count':count,'digest':outer.hexdigest()}
