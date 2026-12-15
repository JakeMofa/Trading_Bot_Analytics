"""Check the production fingerprint stream against PostgreSQL's original digest."""
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from controller import Budget, DeploymentHold
import metadata_inventory as inventory
from metadata_inventory import metadata_digest


ADMIN_DSN = os.getenv('TRADEBOT_TEST_HISTORY_V2_DSN')
IDENTITY = 'generation_id,origin_id,source,event_id,content_hash'
FIELDS = 'generation_id text,origin_id text,source text,event_id text,content_hash text'
FINGERPRINT = f"encode(sha256(convert_to(jsonb_build_array({IDENTITY})::text,'UTF8')),'hex')"
# Preserve the text comparator, ASCII hex encoding at both levels, and the
# placement of duplicate rows in the original *sorted* 1024-row groups.
ORIGINAL_SQL = f"""
    SELECT json_build_object('count',coalesce(sum(n),0),'digest',encode(sha256(
        convert_to(coalesce(string_agg(page_hash,'' ORDER BY page),''),'UTF8')),'hex'))
    FROM (
        SELECT page,count(*) n,encode(sha256(convert_to(
            string_agg(fingerprint,'' ORDER BY fingerprint),'UTF8')),'hex') page_hash
        FROM (
            SELECT fingerprint,(row_number() OVER (ORDER BY fingerprint)-1)/1024 AS page
            FROM (SELECT {FINGERPRINT} AS fingerprint FROM {{relation}}) hashes
        ) numbered GROUP BY page
    ) pages"""
HASH_LITERAL = re.compile(r'(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])')


def fixture_exchange(db, relation, comparisons, on_fetch=None):
    def exchange(statement):
        if on_fetch and statement.startswith('FETCH '):
            on_fetch()
        if 'WITH ORDINALITY' in statement.upper():
            comparisons.append(HASH_LITERAL.findall(statement))
        rows = db.execute(statement.replace('raw.events', relation))
        return [row[0] for row in rows] if rows.description else []
    return exchange


def fill_fixture(db, relation, count, distinct):
    db.execute(f"""INSERT INTO {relation}
        SELECT 'g','o','s',CASE WHEN n <= %s THEN n::text ELSE 'repeated' END,'digest'
        FROM generate_series(1,%s::integer) AS n""", (distinct, count))


@unittest.skipUnless(ADMIN_DSN, 'isolated PostgreSQL qualification database required')
class MetadataOrderTests(unittest.TestCase):
    def setUp(self):
        import psycopg
        self.db = self.enterContext(psycopg.connect(ADMIN_DSN, autocommit=True))
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.db.execute(f'CREATE TEMP TABLE fingerprint_rows ({FIELDS})')
        self.relation = 'pg_temp.fingerprint_rows'

    def digest(self, db=None, relation=None, on_fetch=None):
        self.comparisons = []
        exchange = fixture_exchange(db or self.db, relation or self.relation, self.comparisons, on_fetch)
        return metadata_digest(exchange, 'raw.events', IDENTITY, Budget(120), self.directory)

    def test_million_raw_identities_fit_unchanged_native_sort_limits(self):
        import psycopg
        from psycopg.conninfo import make_conninfo
        from psycopg.sql import Identifier, SQL

        # A byte-order oracle for this C fixture only. Numeric ICU coverage
        # below uses the independent native SQL oracle instead.
        name = 'fingerprint_large_' + uuid.uuid4().hex
        db_name = Identifier(name)
        self.db.execute(SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8' "
                            "LOCALE_PROVIDER libc LC_COLLATE 'C' LC_CTYPE 'C'").format(db_name))
        self.addCleanup(self.db.execute, SQL('DROP DATABASE {}').format(db_name))
        with psycopg.connect(make_conninfo(ADMIN_DSN, dbname=name), autocommit=True) as db:
            db.execute("SET work_mem='2MB'; SET temp_file_limit='64MB'; SET statement_timeout='19s'; "
                       "SET max_parallel_workers_per_gather=0")
            db.execute("""CREATE TEMP TABLE fingerprint_rows AS SELECT
                'generated-qualification'::text AS generation_id, 'pp-live-generated-fixture'::text AS origin_id,
                'fixture'::text AS source, n::text AS event_id, md5(n::text)||md5(('x'||n)::text) AS content_hash
                FROM generate_series(1,1050000) n""")
            declares = []
            native = fixture_exchange(db, 'pg_temp.fingerprint_rows', [])
            def exchange(q):
                if q.startswith('DECLARE '):
                    declares.append(q)
                return native(q)
            actual = metadata_digest(exchange, 'raw.events', IDENTITY, Budget(90), self.directory)
            self.assertEqual(len(declares), 1)
            self.assertIn('lag(k) OVER (ORDER BY k)', declares[0])
            self.assertIn('checked ORDER BY k', declares[0])
            declares.clear()
            with patch('metadata_inventory._compact', return_value=None):
                ranged = metadata_digest(exchange, 'raw.events', IDENTITY, Budget(90), self.directory)
            self.assertGreater(len(declares), 1)
            self.assertTrue(all('lag(k)' not in sql for sql in declares))
            self.assertEqual(ranged, actual)
            self.assertEqual(actual, {
                'count': 1050000,
                'digest': '3b494717655259e384d989a606150732f693cfff40242c5ac6c57db4aa8bfd73',
            })

    def test_original_digest_at_each_page_boundary_with_repeated_rows(self):
        for count in (0, 1, 1023, 1024, 1025, 2051):
            with self.subTest(count=count):
                self.db.execute('TRUNCATE fingerprint_rows')
                fill_fixture(self.db, self.relation, count, 0)
                expected = self.db.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
                self.assertEqual(self.digest(), expected)
                self.assertFalse(any(len(group) > 1 for group in self.comparisons))
                self.assertEqual(list(self.directory.iterdir()), [])

    def test_native_sorted_cursor_matches_distinct_and_duplicate_page_carry(self):
        fill_fixture(self.db, self.relation, 2173, 113)
        expected = self.db.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
        hashes = [r[0] for r in self.db.execute(
            f'SELECT DISTINCT {FINGERPRINT} AS fingerprint FROM {self.relation} ORDER BY fingerprint')]
        self.assertEqual(len(hashes), 114)
        self.assertEqual(self.digest(), expected)
        self.assertEqual(self.comparisons, [], 'native cursor needs no adjacent-pair round trips')
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_interleaved_duplicates_across_many_fetches(self):
        self.db.execute(f"""INSERT INTO {self.relation}
            SELECT 'g','o','s',(n%311)::text,'digest'
            FROM generate_series(1,16453) AS n""")
        expected = self.db.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
        self.assertEqual(self.digest(), expected)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_ranged_sort_preserves_duplicates_empty_ranges_and_page_carry(self):
        # The sample is deliberately skewed: only the first 512 rows choose
        # the pivots. Correctness must not depend on their distribution.
        self.db.execute(f"""INSERT INTO {self.relation} SELECT 'g','o','s',
            CASE WHEN n<420 THEN 'repeated' ELSE (n%3031)::text END,'digest'
            FROM generate_series(1,12011) n""")
        expected = self.db.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
        statements = []
        native = fixture_exchange(self.db, self.relation, [])
        def exchange(q):
            statements.append(q)
            return native(q)
        with patch('metadata_inventory.ROWS_PER_SORT', 2500), patch('metadata_inventory._compact', return_value=None):
            actual = metadata_digest(exchange, 'raw.events', IDENTITY, Budget(120), self.directory)
        self.assertEqual(actual, expected)
        self.assertGreater(sum(q.startswith('DECLARE ') for q in statements), 1)
        self.assertFalse(any(len(q.encode()) > 4096 for q in statements))

    @patch("metadata_inventory._compact", return_value=None)
    @patch("metadata_inventory.ROWS_PER_SORT", 225)
    def test_cursor_sees_one_snapshot_and_next_scan_sees_changed_identity(self, skipped_compact):
        import psycopg
        relation = 'public.fingerprint_test_' + uuid.uuid4().hex
        writer = self.enterContext(psycopg.connect(ADMIN_DSN, autocommit=True))
        writer.execute(f'CREATE TABLE {relation} ({FIELDS})')
        self.addCleanup(writer.execute, 'DROP TABLE ' + relation)
        fill_fixture(writer, relation, 1081, 83)
        expected = writer.execute(ORIGINAL_SQL.format(relation=relation)).fetchone()[0]
        changed = False

        def change_one_row():
            nonlocal changed
            if not changed:
                writer.execute(f"UPDATE {relation} SET content_hash='changed' WHERE event_id='77'")
                changed = True

        self.assertEqual(self.digest(relation=relation, on_fetch=change_one_row), expected)
        self.assertTrue(changed)
        after = writer.execute(ORIGINAL_SQL.format(relation=relation)).fetchone()[0]
        self.assertNotEqual(after['digest'], expected['digest'])
        self.assertEqual(self.digest(relation=relation), after)
        self.assertEqual(list(self.directory.iterdir()), [])

    @patch("metadata_inventory.ROWS_PER_SORT", 55)
    def test_actual_icu_numeric_database_uses_native_order_without_byte_assumption(self):
        import psycopg
        from psycopg.conninfo import make_conninfo
        from psycopg.sql import Identifier, SQL

        name = 'fingerprint_icu_' + uuid.uuid4().hex
        db_name = Identifier(name)
        self.db.execute(SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8' "
                            "LOCALE_PROVIDER icu ICU_LOCALE 'en-u-kn-true'").format(db_name))
        self.addCleanup(self.db.execute, SQL('DROP DATABASE {}').format(db_name))
        with psycopg.connect(make_conninfo(ADMIN_DSN, dbname=name), autocommit=True) as numeric:
            numeric.execute(f'CREATE TEMP TABLE fingerprint_rows ({FIELDS})')
            fill_fixture(numeric, self.relation, 211, 211)
            rows = [r[0] for r in numeric.execute(
                f'SELECT {FINGERPRINT} AS fingerprint FROM {self.relation} ORDER BY fingerprint')]
            self.assertNotEqual(rows, sorted(rows), 'fixture must exercise real numeric collation')
            expected = numeric.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
            statements = []
            witnessed = []
            native = fixture_exchange(numeric, self.relation, [])
            def exchange(sql):
                statements.append(sql)
                batch = native(sql)
                if sql.startswith('FETCH '):
                    witnessed.extend(item[1] for item in batch if isinstance(item, list))
                return batch
            actual = metadata_digest(exchange, 'raw.events', IDENTITY, Budget(90), self.directory)
            self.assertIn(False, witnessed)
            self.assertTrue(any('lag(k)' in sql for sql in statements))
            self.assertTrue(any('WHERE fingerprint' in sql for sql in statements))
            self.assertEqual(sum(sql.startswith('BEGIN ') for sql in statements), 1)
            self.assertEqual(sum('COMMIT' in sql for sql in statements), 1)
            self.assertEqual(actual, expected)
            self.assertEqual(list(self.directory.iterdir()), [])


    def test_binary_ranges_duplicates_and_page_carry_match_original_sql(self):
        self.db.execute(f"""INSERT INTO {self.relation} SELECT 'g','o','s',
            (n%173)::text,'digest' FROM generate_series(1,3000) n""")
        expected=self.db.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
        native=fixture_exchange(self.db,self.relation,[])
        native('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;')
        self.assertEqual(inventory._compact_ranges(native,'raw.events',IDENTITY,3000,Budget(30)),expected)
        self.assertEqual(list(self.directory.iterdir()),[])

    def test_binary_ranges_native_numeric_fallback_and_cross_range_boundary(self):
        import psycopg
        from psycopg.conninfo import make_conninfo
        from psycopg.sql import Identifier, SQL
        name='fingerprint_range_icu_'+uuid.uuid4().hex
        self.db.execute(SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8' "
            "LOCALE_PROVIDER icu ICU_LOCALE 'en-u-kn-true'").format(Identifier(name)))
        self.addCleanup(self.db.execute,SQL('DROP DATABASE {}').format(Identifier(name)))
        with psycopg.connect(make_conninfo(ADMIN_DSN,dbname=name),autocommit=True) as numeric:
            numeric.execute(f'CREATE TEMP TABLE fingerprint_rows ({FIELDS})')
            fill_fixture(numeric,self.relation,3000,173)
            expected=numeric.execute(ORIGINAL_SQL.format(relation=self.relation)).fetchone()[0]
            statements=[]
            native=fixture_exchange(numeric,self.relation,[])
            def exchange(sql):
                statements.append(sql)
                return native(sql)
            with patch.object(inventory,'ROWS_PER_SORT',400),patch.object(inventory,'_compact',inventory._compact_ranges):
                self.assertEqual(metadata_digest(exchange,'raw.events',IDENTITY,Budget(30),self.directory),expected)
            self.assertTrue(any('lag(k,1,' in sql for sql in statements))
            self.assertTrue(any('WHERE fingerprint' in sql for sql in statements))
            self.assertEqual(sum(sql.startswith('BEGIN ') for sql in statements),1)
            self.assertEqual(sum('COMMIT' in sql for sql in statements),1)
            numeric.execute('TRUNCATE fingerprint_rows')
            keys=('39'+'a'*62,'4'+'b'*63)
            numeric.execute(f"INSERT INTO {self.relation} VALUES ('g','o','s',%s,'digest'),('g','o','s',%s,'digest')",keys)
            self.assertFalse(numeric.execute('SELECT %s::text<%s::text',keys).fetchone()[0])
            def crafted(sql):
                return native(sql.replace(f"sha256(convert_to(jsonb_build_array({IDENTITY})::text,'UTF8'))","decode(event_id,'hex')"))
            native('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;')
            try:
                self.assertIsNone(inventory._compact_ranges(crafted,'raw.events',IDENTITY,2,Budget(30)))
            finally:
                native('ROLLBACK;')
            self.assertEqual(list(self.directory.iterdir()),[])


class CompactFaultTests(unittest.TestCase):
    def test_false_order_check_discards_partial_fold_and_reuses_snapshot(self):
        hashes = [letter * 64 for letter in 'abc']
        calls = []
        cursors = 0
        fetched = False

        def exchange(sql):
            nonlocal cursors, fetched
            calls.append(sql)
            if sql.startswith('SELECT to_json(count'):
                return [3]
            if sql.startswith('SELECT to_json(fingerprint)'):
                return hashes
            if sql.startswith('DECLARE '):
                cursors += 1
                fetched = False
            if sql.startswith('FETCH ') and not fetched:
                fetched = True
                if cursors == 1:
                    return [[hashes[0], True], [hashes[1], False], [hashes[2], True]]
                return hashes[:1] if cursors == 2 else hashes[1:]
            return []

        with patch.object(inventory, 'ROWS_PER_SORT', 2):
            result = inventory.metadata_digest(exchange, 'raw.events', 'identity', Budget(30), None)
        inner = hashlib.sha256(''.join(hashes).encode()).hexdigest()
        self.assertEqual(result, {'count': 3, 'digest': hashlib.sha256(inner.encode()).hexdigest()})
        self.assertEqual(sum(sql.startswith('BEGIN ') for sql in calls), 1)
        self.assertEqual(sum('COMMIT' in sql for sql in calls), 1)
        self.assertEqual(cursors, 3)

    def test_bad_batches_and_premature_eof_refuse_even_after_false_order_check(self):
        good = ['a' * 64, True]
        mismatch = ['b' * 64, False]
        for batch in ([[good[0], 1]], [good], [mismatch, ['z' * 64, True]],
                      [mismatch, good, good], [mismatch, [good[0], 1]]):
            with self.subTest(batch=batch):
                responses = iter([batch, []])
                calls = []

                def exchange(sql):
                    calls.append(sql)
                    return next(responses) if sql.startswith('FETCH ') else []

                with self.assertRaisesRegex(DeploymentHold, 'metadata_snapshot_invalid'):
                    inventory._compact(exchange, 'raw.events', 'identity', 2, Budget(30))
                self.assertFalse(any(sql.startswith('CLOSE ') for sql in calls))

    def test_database_error_never_selects_alternative_sort(self):
        def fail(sql):
            if sql.startswith('FETCH '):
                raise DeploymentHold('outbox_psql_failed')
            return []

        with self.assertRaisesRegex(DeploymentHold, 'outbox_psql_failed'):
            inventory._compact(fail, 'raw.events', 'identity', 2, Budget(30))

    def test_other_tables_and_unqualified_cardinalities_use_existing_sort(self):
        for table, count in [('raw.events', 400000), ('core.markets', 500000)]:
            with self.subTest(table=table, count=count):
                def exchange(sql):
                    return [count] if sql.startswith('SELECT to_json(count') else []

                with patch.object(inventory, '_compact') as compact, \
                     patch.object(inventory, '_range_filters', side_effect=RuntimeError('native sort')):
                    with self.assertRaisesRegex(RuntimeError, 'native sort'):
                        inventory.metadata_digest(exchange, table, 'identity', Budget(30), None)
                    compact.assert_not_called()
