"""Real PG metadata paging beyond the old 128-object diagnostic ceiling."""
from datetime import datetime, timezone
from contextlib import contextmanager
import unittest
import os

import psycopg
from psycopg.rows import dict_row
import uuid

import test_postgres_trial07_permit as fixture
from postgres.archive_codec import (ArchiveIntegrityError, ArchiveLimit, encoded,
                                    manifest_set_hash, pack_chunk, ArchiveLimits, sha256)
from postgres.connection import connect
from postgres.lifecycle import LifecycleRepository
from postgres.sealed_manifest_reader import ManifestBinding, read_page
from postgres_lifecycle_fixtures import generated_rows


class Native(unittest.TestCase):
    setup = fixture.Trial07Permit
    setUpClass = setup.__dict__['setUpClass']
    tearDownClass = setup.__dict__['tearDownClass']
    admin = setup.__dict__['admin']
    cleanup_origin = setup.cleanup_origin

    def setUp(self):
        self.origin = 'generated-manifest-page-' + uuid.uuid4().hex
        self.repo = LifecycleRepository(lambda: connect(self.lifecycle_dsn))
        generation = self.repo.bootstrap(self.origin)
        self.generation = str(generation['generation_id'])
        self.generations = [self.generation]
        self.addCleanup(self.cleanup_origin, self.origin, self.generations)
        self.addCleanup(self.cleanup_manifests)
        self.manifests = []
        after = None
        for index, row in enumerate(generated_rows(self.generation, 260, self.origin)):
            _, manifest = pack_chunk([row], origin_id=self.origin,
                                     generation_id=self.generation, after=after,
                                     limits=ArchiveLimits())
            manifest.update(manifest_id=f'raw.events:{index:012d}', object_key=(
                f'raw-v1/{sha256(self.origin.encode())}/{self.generation}/'
                f'{manifest["sha256"]}.jsonl.gz'))
            self.manifests.append(manifest)
            after = manifest['coverage']['last']
        self.binding = ManifestBinding(self.origin, self.generation,
                                       manifest_set_hash(self.manifests), 260)
        with self.repo.transaction() as db:
            for m in self.manifests:
                db.execute('''INSERT INTO archive.manifests
                    (origin_id,generation_id,manifest_id,format_version,object_key,
                     sha256,row_count,byte_count,coverage,created_at,verified_at,verification)
                    VALUES(%s,%s,%s,1,%s,%s,%s,%s,%s::jsonb,now(),now(),'{}'::jsonb)''',
                    (self.origin, self.generation, m['manifest_id'], m['object_key'],
                     m['sha256'], m['row_count'], m['byte_count'], encoded(m['coverage']).decode()))
            db.execute('''UPDATE archive.generations SET state='verified',sealed_at=now(),
                verified_at=now(),seal_count=260,seal_hash=%s WHERE generation_id=%s''',
                (self.binding.seal_hash, self.generation))

    def cleanup_manifests(self):
        with self.admin() as db:
            db.execute('DELETE FROM archive.manifests WHERE origin_id=%s', (self.origin,))

    @contextmanager
    def reader(self):
        options = ({'conninfo': os.environ['TRADEBOT_TEST_READER_DSN']} if self.external
                   else {'host': str(self.socket), 'dbname': 'tradebot_pp', 'user': 'tradebot_reader'})
        with psycopg.connect(**options, row_factory=dict_row) as db:
            db.read_only = True
            with db.transaction():
                db.execute("SET LOCAL statement_timeout='5s'")
                yield db

    def page(self, **kwargs):
        with self.reader() as db:
            return read_page(db, self.binding, **kwargs)

    def test_260_metadata_objects_page_without_authorizing_removal(self):
        with self.admin() as db:
            with self.assertRaises(ArchiveLimit):
                self.repo._manifests(db, self.generation)
        seen, cursor, sizes = [], None, []
        while True:
            page = self.page(after=cursor)
            self.assertFalse(page.deletion_authorized)
            seen.extend(page.items)
            sizes.append(len(page.items))
            if page.complete:
                self.assertIsNone(page.next_after)
                break
            cursor = page.next_after
        self.assertEqual(sizes, [128, 128, 4])
        self.assertEqual(manifest_set_hash(seen), self.binding.seal_hash)

    def test_read_write_transaction_and_unbounded_cursor_are_refused(self):
        with self.admin() as db:
            with self.assertRaisesRegex(ArchiveIntegrityError, 'read-only'):
                read_page(db, self.binding)
        for cursor in ('raw.events:1', "x' OR true--", ''):
            with self.assertRaises(ValueError):
                self.page(after=cursor)
        for size in (True, 0, 129):
            with self.assertRaises(ValueError):
                self.page(page_rows=size)

    def test_changed_seal_and_missing_sequence_are_refused(self):
        first = self.page()
        with self.admin() as db:
            db.execute('UPDATE archive.generations SET seal_hash=%s WHERE generation_id=%s',
                       ('f' * 64, self.generation))
        with self.assertRaisesRegex(ArchiveIntegrityError, 'binding'):
            self.page(after=first.next_after)
        with self.admin() as db:
            db.execute('UPDATE archive.generations SET seal_hash=%s WHERE generation_id=%s',
                       (self.binding.seal_hash, self.generation))
            db.execute('DELETE FROM archive.manifests WHERE origin_id=%s AND manifest_id=%s',
                       (self.origin, 'raw.events:000000000128'))
        with self.assertRaisesRegex(ArchiveIntegrityError, 'discontinuous'):
            self.page(after=first.next_after)

    def test_wrong_origin_and_oversized_metadata_are_refused(self):
        wrong = ManifestBinding('generated-wrong-origin', self.generation,
                                self.binding.seal_hash, 260)
        with self.reader() as db:
            with self.assertRaisesRegex(ArchiveIntegrityError, 'binding'):
                read_page(db, wrong)
        with self.admin() as db:
            db.execute('UPDATE archive.manifests SET coverage=coverage || %s::jsonb '
                       'WHERE origin_id=%s AND manifest_id=%s',
                       (encoded({'excess': 'x' * 17000}).decode(), self.origin,
                        'raw.events:000000000000'))
        with self.assertRaisesRegex(ArchiveIntegrityError, 'metadata'):
            self.page()

    def test_oversized_manifest_identifier_is_not_returned_to_the_client(self):
        with self.admin() as db:
            db.execute('UPDATE archive.manifests SET manifest_id=%s '
                       'WHERE origin_id=%s AND manifest_id=%s',
                       ('raw.events:' + '0' * 4000, self.origin, 'raw.events:000000000000'))
        with self.assertRaisesRegex(ArchiveIntegrityError, 'metadata'):
            self.page()

    def test_successor_can_write_during_read_only_metadata_page(self):
        with self.repo.transaction() as db:
            successor = self.repo._create(db, self.origin, 'B', datetime.now(timezone.utc))
            successor_id = str(successor['generation_id'])
            self.generations.append(successor_id)
            db.execute("UPDATE archive.generations SET state='collecting',started_at=now() "
                       'WHERE generation_id=%s', (successor_id,))
            db.execute('UPDATE ops.writer_state SET generation_id=%s WHERE origin_id=%s',
                       (successor_id, self.origin))
        row = generated_rows(successor_id, 1, self.origin)[0]
        with self.reader() as reader:
            first = read_page(reader, self.binding)
            with connect(self.app_dsn) as writer:
                columns = list(row)
                values = [encoded(row[k]).decode() if k == 'payload' else row[k] for k in columns]
                placeholders = ['%s::jsonb' if k == 'payload' else '%s' for k in columns]
                writer.execute(f'INSERT INTO raw.events({",".join(columns)}) '
                               f'VALUES({",".join(placeholders)})', values)
            self.assertEqual(len(first.items), 128)
            self.assertEqual(reader.execute('SELECT count(*) AS n FROM raw.events '
                                           'WHERE generation_id=%s', (successor_id,)).fetchone()['n'], 1)


if __name__ == '__main__':
    unittest.main()
