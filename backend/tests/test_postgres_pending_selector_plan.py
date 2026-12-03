"""Native generated-scope proof of bounded watch backlog metadata selection.

The real watch-origin guard test is separate. Here only the watch constant is
bound to an owned generated origin to inspect the identical native SQL/index
without borrowing an existing watch generation or changing runtime settings.
"""
from contextlib import contextmanager
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
import test_postgres_trial07_permit as fixture
from postgres.connection import connect
from postgres.lifecycle import LifecycleHold,LifecycleRepository


class PendingSelectorPlan(unittest.TestCase):
    setup=fixture.Trial07Permit
    setUpClass=setup.__dict__['setUpClass']
    tearDownClass=setup.__dict__['tearDownClass']
    admin=setup.__dict__['admin']

    def test_native_seek_scale_order_and_corrupt_group_refusals(self):
        origin='generated-selector-'+uuid4().hex
        neighbor='generated-selector-neighbor-'+uuid4().hex
        sealed,active,foreign=[str(uuid4()) for _ in range(3)]
        self.addCleanup(self.cleanup_owned,(origin,neighbor),(sealed,active,foreign))
        with self.admin() as db:
            for owner,generation,slot,state in ((origin,sealed,'A','sealed'),
                    (origin,active,'B','collecting'),(neighbor,foreign,'A','collecting')):
                db.execute("""INSERT INTO archive.generations(origin_id,generation_id,slot,state,partition_name,
                    created_at,started_at,sealed_at) VALUES(%s,%s,%s,%s,%s,now(),now()-interval '1 day',
                    CASE WHEN %s='sealed' THEN now() END)""",
                    (owner,generation,slot,state,'events_g_'+generation.replace('-',''),state))
            # Active's lower ID must not make it outrank sealed evidence.
            active_id=db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,
                payload,created_at) VALUES(%s,%s,'generated.fixture','active',repeat('a',64),'{}',now()) RETURNING id""",
                (origin,active)).fetchone()['id']
            db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at)
                SELECT %s,%s,'generated.fixture',n::text,repeat('b',64),jsonb_build_object('generated',true),now()
                FROM generate_series(1,50000) n""",(origin,sealed))
            db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,
                payload,created_at,acknowledged_at) SELECT %s,%s,'generated.fixture',n::text,repeat('c',64),
                jsonb_build_object('unrelated',true),now(),now() FROM generate_series(1,50000) n""",(neighbor,foreign))
            db.execute("""UPDATE ops.outbox SET payload=jsonb_build_object('large_generated',repeat('x',1048576))
                WHERE id=(SELECT min(id) FROM ops.outbox WHERE origin_id=%s AND generation_id=%s)""",(origin,sealed))
            # A foreign NULL backlog must not make the empty scoped NULL probe
            # walk the primary key or filter the entire relation.
            db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at)
                SELECT %s,NULL,'generated.fixture','foreign-null-'||n::text,repeat('e',64),'{}',now()
                FROM generate_series(1,50000) n""",(neighbor,))
            db.execute('ANALYZE ops.outbox')
        dsn=self.lifecycle_dsn
        captured=[]
        @contextmanager
        def opened():
            with connect(dsn,readonly=True) as db:
                class Trace:
                    def __getattr__(self,key):return getattr(db,key)
                    def execute(self,statement,parameters=None):
                        if isinstance(statement,str) and statement.startswith('WITH RECURSIVE groups AS'):
                            captured.append((statement,parameters))
                        return db.execute(statement,parameters)
                yield Trace()
        repository=LifecycleRepository(opened)
        def selected():
            with patch('postgres.cloud_origin_binding.DISPLAY_ORIGIN',origin):
                return repository.structured_pending_generations(origin)
        rows=selected()
        self.assertEqual([(r['generation_id'],r['state']) for r in rows],[(sealed,'sealed'),(active,'collecting')])
        self.assertGreater(rows[0]['first_id'],active_id)
        self.assertEqual(set(rows[0]),{'generation_id','state','first_id'})
        self.assertEqual(len(captured),1)
        query,parameters=captured[0]
        self.assertNotIn('payload',query.lower())
        self.assertNotIn('group by',query.lower())
        nodes=[]
        def visit(node):
            nodes.append(node)
            for child in node.get('Plans',[]):visit(child)
        with connect(dsn,readonly=True) as db,db.transaction():
            db.execute("SET LOCAL statement_timeout='4s'; SET LOCAL work_mem='2MB'")
            plan=db.execute('EXPLAIN (ANALYZE,BUFFERS,TIMING OFF,FORMAT JSON) '+query,parameters).fetchone()['QUERY PLAN'][0]
            visit(plan['Plan'])
            scans=[n for n in nodes if n.get('Relation Name')=='outbox']
            names=sorted({n['Index Name'] for n in scans if 'Index Name' in n})
            catalog=db.execute("""SELECT ix.relname AS name,am.amname AS method,
                i.indisvalid AS valid,i.indisready AS ready,i.indislive AS live,
                pg_get_indexdef(i.indexrelid) AS definition
                FROM pg_index i JOIN pg_class ix ON ix.oid=i.indexrelid
                JOIN pg_am am ON am.oid=ix.relam
                WHERE i.indrelid='ops.outbox'::regclass AND ix.relname=ANY(%s::text[])
                ORDER BY ix.relname""",(names,)).fetchall()
        # PostgreSQL may use another native index for an empty NULL branch.
        # Qualify the real relation/index and measured bounded work, not its name.
        # Diagnostics precede assertions, omit variable SQL predicates/payloads,
        # and expose only fixed numeric plan fields and bounded index DDL.
        fields=('Node Type','Index Name','Actual Rows','Actual Loops',
            'Rows Removed by Filter','Rows Removed by Index Recheck',
            'Shared Hit Blocks','Shared Read Blocks','Temp Read Blocks','Temp Written Blocks')
        diagnostic=dict(execution_ms=plan['Execution Time'],metadata_rows=plan['Plan']['Actual Rows'],
            scans=[{k:n[k] for k in fields if k in n} for n in scans],
            indexes=[{**{k:r[k] for k in ('name','method','valid','ready','live')},
                'definition':r['definition'] if len(r['definition'])<=2048 else 'oversized_index_definition'}
                for r in catalog])
        print('GENERATED_PENDING_SEEK_DIAGNOSTIC',json.dumps(diagnostic,sort_keys=True),file=sys.stderr,flush=True)
        self.assertTrue(scans)
        self.assertTrue(all(n['Node Type'] in ('Index Scan','Index Only Scan') for n in scans))
        self.assertTrue(names)
        self.assertEqual({r['name'] for r in catalog},set(names))
        self.assertTrue(all(n.get('Index Name') in names for n in scans))
        self.assertTrue(all(r['method']=='btree' and r['valid'] is True and r['ready'] is True
                            and r['live'] is True and len(r['definition'])<=2048 for r in catalog))
        self.assertLessEqual(sum(n.get('Shared Hit Blocks',0)+n.get('Shared Read Blocks',0) for n in scans),64)
        self.assertEqual(sum(n.get('Temp Read Blocks',0)+n.get('Temp Written Blocks',0) for n in scans),0)
        # PostgreSQL rounds per-loop Actual Rows; this is its reported product,
        # not an exact physical tuples-visited counter. Filtered scans may not
        # hide a large backlog behind a small returned-row figure.
        examined=sum((n['Actual Rows']+n.get('Rows Removed by Filter',0)
                      +n.get('Rows Removed by Index Recheck',0))*n['Actual Loops'] for n in scans)
        self.assertLessEqual(examined,8,json.dumps(diagnostic,sort_keys=True))
        self.assertEqual(plan['Plan']['Actual Rows'],2)
        # The same accepted backlog still blocks non-watch admission/drain scope.
        with self.assertRaisesRegex(LifecycleHold,'pending structured outbox bound exceeded'):
            repository.structured_pending_generations(origin)
        def insert_corrupt(generation):
            with self.admin() as db:
                return db.execute("""INSERT INTO ops.outbox(origin_id,generation_id,entity_type,entity_id,
                    content_hash,payload,created_at) VALUES(%s,%s,'generated.fixture',%s,repeat('d',64),'{}',now()) RETURNING id""",
                    (origin,generation,uuid4().hex)).fetchone()['id']
        for corrupt in (None,str(uuid4()),foreign):
            identity=insert_corrupt(corrupt)
            try:
                with self.subTest(corrupt=corrupt),self.assertRaisesRegex(LifecycleHold,'unqualified structured'):
                    selected()
            finally:
                with self.admin() as db:db.execute('DELETE FROM ops.outbox WHERE origin_id=%s AND id=%s',(origin,identity))
        # Three/four groups must not hide a bad group behind the two valid slots.
        more=[insert_corrupt(str(uuid4())) for _ in range(2)]
        try:
            with self.assertRaisesRegex(LifecycleHold,'unqualified structured'):selected()
        finally:
            with self.admin() as db:db.execute('DELETE FROM ops.outbox WHERE origin_id=%s AND id=ANY(%s)',(origin,more))
        with self.admin() as db:db.execute("UPDATE archive.generations SET state='prepared' WHERE generation_id=%s",(sealed,))
        try:
            with self.assertRaisesRegex(LifecycleHold,'unqualified structured'):selected()
        finally:
            with self.admin() as db:db.execute("UPDATE archive.generations SET state='sealed' WHERE generation_id=%s",(sealed,))
        self.assertEqual(selected(),rows)
        print('GENERATED_PENDING_SEEK_PLAN',json.dumps(dict(pending_rows_seeded=50001,
            unrelated_acked_rows_seeded=50000,metadata_rows=2,reported_scan_rows_times_loops=examined,
            indexes=sorted(set(n['Index Name'] for n in scans)),execution_ms=plan['Execution Time'],
            actual_watch_admission_qualification=False),sort_keys=True))

    def cleanup_owned(self,origins,generations):
        with self.admin() as db:
            db.execute('DELETE FROM ops.outbox WHERE origin_id=ANY(%s::text[])',(list(origins),))
            db.execute('DELETE FROM archive.generations WHERE generation_id=ANY(%s::text[])',(list(generations),))
