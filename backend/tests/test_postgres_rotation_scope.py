"""Planning-only cycle checks on the same disposable PG17 foundation as lease qualification."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import unittest
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import test_postgres_trial07_permit as fixture
from postgres import rotation_scope as scope


class RotationScope(unittest.TestCase):
    setup = fixture.Trial07Permit
    setUpClass = setup.__dict__['setUpClass']
    tearDownClass = setup.__dict__['tearDownClass']
    admin = setup.__dict__['admin']

    def setUp(self):
        self.a, self.b, self.session, self.nonce = [str(uuid4()) for _ in range(4)]
        self.protected = [['generated-fixture-'+str(n), str(uuid4()), 'A'] for n in range(20)]
        self.protected += [[scope.DISPLAY_ORIGIN, str(uuid4()), slot] for slot in 'AB']
        self.manifest = dict(format=scope.FORMAT, origin=scope.CYCLE_ORIGIN, source_sha='a'*40,
                             anchor=self.a, nonce=self.nonce, protected=self.protected)
        self.raw = json.dumps(self.manifest).encode()
        self.sha = sha256(self.raw).hexdigest()
        self.args = dict(origin=scope.CYCLE_ORIGIN, sealed=self.a, collecting=self.b, epoch=3,
                         session=self.session)

    def test_protected_identity_and_anchor_refuse_before_sql(self):
        for _, protected, _ in self.protected:
            for field in ('sealed', 'collecting'):
                with self.subTest(field=field, generation=protected), self.assertRaises(ValueError):
                    scope.inspect_candidate(None, self.raw, self.sha, **(self.args | {field: protected}))
        for origin in (scope.DISPLAY_ORIGIN, scope.CYCLE_ORIGIN+'-copy'):
            with self.assertRaises(ValueError):
                scope.inspect_candidate(None, self.raw, self.sha, **(self.args | {'origin':origin}))
        for raw, digest in ((self.raw+b' ', self.sha), (self.raw, '0'*64)):
            with self.assertRaises(ValueError):
                scope.inspect_candidate(None, raw, digest, **self.args)
        for replacements in (dict(anchor=self.protected[0][1]), dict(protected=self.protected[:-1]),
                             dict(protected=[self.protected[0]]*20+self.protected[-2:]),
                             dict(nonce='absent'), dict(origin=scope.DISPLAY_ORIGIN)):
            raw = json.dumps(self.manifest | replacements).encode()
            with self.assertRaises(ValueError):
                scope.inspect_candidate(None, raw, sha256(raw).hexdigest(), **self.args)

    def test_actual_reader_planning_pair_and_failure_boundaries(self):
        origin = scope.CYCLE_ORIGIN
        parts = ['events_g_'+gid.replace('-','') for gid in (self.a,self.b)]
        lineage = dict(manifest_sha256=self.sha, nonce=self.nonce, source_sha='a'*40, anchor=self.a)
        with self.admin() as db, db.transaction():
            self.assertIsNone(db.execute('SELECT 1 FROM archive.generations WHERE origin_id=%s LIMIT 1',
                                         (origin,)).fetchone())
            for slot, gid, part in zip('AB',(self.a,self.b),parts):
                db.execute("""INSERT INTO archive.generations(origin_id,generation_id,slot,state,
                    partition_name,created_at) VALUES (%s,%s,%s,'prepared',%s,now())""",(origin,gid,slot,part))
                db.execute("SELECT archive.create_generation_partition(%s,%s)",(origin,gid))
                db.execute("""INSERT INTO archive.checkpoints(origin_id,generation_id,consumer,cursor,
                    acknowledged_at) VALUES(%s,%s,%s,%s,now())""",(origin,gid,scope.LINEAGE,Jsonb(lineage)))
            db.execute("""UPDATE archive.generations SET started_at=now()-interval '72 hours',
                sealed_at=now(),state='sealed',seal_count=1 WHERE generation_id=%s""",(self.a,))
            db.execute("""UPDATE archive.generations SET started_at=now(),state='collecting'
                WHERE generation_id=%s""",(self.b,))
            db.execute("""INSERT INTO ops.writer_state(origin_id,generation_id,epoch,collector_enabled,
                collector_session_id,collector_lease_expires_at,updated_at)
                VALUES(%s,%s,3,true,%s,now()+interval '15 minutes',now())""",(origin,self.b,self.session))
        self.addCleanup(self.cleanup_owned, parts)
        reader = (os.environ['TRADEBOT_TEST_READER_DSN'] if self.external
                  else f'host={self.socket} user=tradebot_reader dbname=tradebot_pp')

        def inspect(**changes):
            with psycopg.connect(reader) as db:
                db.read_only = True
                return scope.inspect_candidate(db,self.raw,self.sha,**(self.args | changes))

        with psycopg.connect(reader) as writable:
            writable.read_only = False
            with self.assertRaises(ValueError):
                scope.inspect_candidate(writable, self.raw, self.sha, **self.args)
        with psycopg.connect(reader) as stale_snapshot:
            stale_snapshot.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
            with self.assertRaises(ValueError):
                scope.inspect_candidate(stale_snapshot, self.raw, self.sha, **self.args)

        if self.external:
            # CI's generated foundation uses its normal NOCREATEROLE migrator.
            # The ordinary reader cannot assume a different operational role.
            with psycopg.connect(reader) as restricted:
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    restricted.execute('SET ROLE tradebot_app')
        else:
            # Only the self-created temporary PG17 cluster may install this
            # adversarial membership. Both roles have SELECT on the inputs.
            with self.admin() as db:
                db.execute('GRANT tradebot_app TO tradebot_reader WITH INHERIT FALSE, SET TRUE')
            try:
                with psycopg.connect(reader) as changed:
                    changed.read_only = True
                    changed.execute('SET LOCAL ROLE tradebot_app')
                    self.assertEqual(changed.execute('SELECT session_user,current_user').fetchone(),
                                     ('tradebot_reader', 'tradebot_app'))
                    with self.assertRaisesRegex(ValueError, 'cycle lineage'):
                        scope.inspect_candidate(changed,self.raw,self.sha,**self.args)
            finally:
                with self.admin() as db:
                    db.execute('REVOKE tradebot_app FROM tradebot_reader')

        result = inspect()
        self.assertTrue(result['planning_eligible'])
        self.assertIs(result['admission'],False)
        self.assertIs(result['retirement'],False)
        for arguments in (dict(session=str(uuid4())),dict(epoch=2),dict(collecting=self.a),
                          dict(sealed=self.b,collecting=self.a)):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                inspect(**arguments)

        def change(query, params):
            with self.admin() as db:
                db.execute(query, params)

        alterations = [
            ("UPDATE archive.generations SET started_at=started_at+interval '1us' WHERE generation_id=%s",
             (self.a,), "UPDATE archive.generations SET started_at=started_at-interval '1us' WHERE generation_id=%s",
             (self.a,)),
            ("UPDATE archive.checkpoints SET cursor='{}' WHERE generation_id=%s AND consumer=%s",(self.b,scope.LINEAGE),
             'UPDATE archive.checkpoints SET cursor=%s WHERE generation_id=%s AND consumer=%s',(Jsonb(lineage),self.b,scope.LINEAGE)),
            ("UPDATE archive.generations SET hold_reason='held' WHERE generation_id=%s",(self.a,),
             'UPDATE archive.generations SET hold_reason=NULL WHERE generation_id=%s',(self.a,)),
            ("UPDATE ops.writer_state SET collector_lease_expires_at=now() WHERE generation_id=%s",(self.b,),
             "UPDATE ops.writer_state SET collector_lease_expires_at=now()+interval '15 minutes' WHERE generation_id=%s",(self.b,))
        ]
        for mutation, params, undo, original in alterations:
            with self.subTest(change=mutation):
                change(mutation, params)
                try:
                    with self.assertRaises(ValueError):inspect()
                finally:
                    change(undo, original)
        change(sql.SQL('ALTER TABLE raw.events DETACH PARTITION raw.{}').format(sql.Identifier(parts[0])), ())
        with self.assertRaises(ValueError):inspect()

    def cleanup_owned(self, parts):
        with self.admin() as db, db.transaction():
            db.execute('DELETE FROM ops.writer_state WHERE origin_id=%s AND generation_id=%s',
                       (scope.CYCLE_ORIGIN,self.b))
            for gid, part in zip((self.a,self.b),parts):
                db.execute('DELETE FROM archive.checkpoints WHERE generation_id=%s AND consumer=%s',(gid,scope.LINEAGE))
                db.execute(sql.SQL('DROP TABLE raw.{}').format(sql.Identifier(part)))
                db.execute('DELETE FROM archive.generations WHERE origin_id=%s AND generation_id=%s',(scope.CYCLE_ORIGIN,gid))
