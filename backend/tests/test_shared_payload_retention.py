"""Actual cleanup DML exists ONLY in an owned disposable PG17 fixture.

External DSNs are accepted only from the owned generated CI foundation; no Supabase calls. Native history_v2 is a provider stand-in,
not hosted retention qualification. Core inputs and protected generations stay. Remote fixture principal is the
privileged fixture admin in a read-only session, NOT a SELECT-only hosted role.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import os
import sys
import unittest
from unittest.mock import patch
from uuid import uuid4

sys.path[:0]=[str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from postgres.archive_codec import ArchiveIntegrityError, encoded, sha256
from postgres.history_v2_transport import HistoryV2PostgresTransport
from postgres.history_v2_envelope import TABLE_KEYS
from postgres.shared_payload_retention import inspect_page
from postgres.rotation_scope import CYCLE_ORIGIN, FORMAT
from postgres.calculation import calculate, baseline

ROOT=Path(__file__).resolve().parents[2]


class RetentionControls(unittest.TestCase):
    def setUp(self):
        from postgres.cloud_origin_binding import DISPLAY_ORIGIN
        self.protected=[[DISPLAY_ORIGIN,str(uuid4()),slot] for slot in ('A','B')]
        self.protected += [['generated-old-'+str(i),str(uuid4()),'A'] for i in range(20)]
        self.generation=str(uuid4())
        self.manifest=encoded(dict(format=FORMAT,origin=CYCLE_ORIGIN,source_sha='a'*40,
            nonce=str(uuid4()),anchor=str(uuid4()),protected=self.protected))
        from types import SimpleNamespace
        self.source=SimpleNamespace(origin_id=CYCLE_ORIGIN,generation_id=self.generation)

    def invoke(self,**changes):
        def no_connection(): self.fail('invalid input opened database')
        options=dict(generation=self.generation);options.update(changes)
        return inspect_page(no_connection,self.source,self.manifest,sha256(self.manifest),**options)

    def test_protected_and_invalid_page_refuse_before_connection(self):
        for options in ({'generation':self.protected[0][1]},{'limit':51},{'limit':True},
                {'after_id':True},{'after_id':-1},{'after_id':2**63}):
            with self.subTest(options=options),self.assertRaises(ArchiveIntegrityError):self.invoke(**options)

    def test_mandatory_late_native_registration_keeps_original_budget(self):
        import ast
        tree=ast.parse((ROOT/'deploy/preprod/qualify_postgres.py').read_text())
        matches=[]
        for node in ast.walk(tree):
            if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Name) or node.func.id!='command':continue
            if not node.args or not isinstance(node.args[0],ast.List):continue
            modules=[e.value for e in node.args[0].elts if isinstance(e,ast.Constant)]
            if 'backend.tests.test_shared_payload_retention' in modules:matches.append((node,modules))
        self.assertEqual(len(matches),1)
        node,modules=matches[0]
        self.assertIn('backend.tests.test_history_v2_transport_pg',modules)
        self.assertIn('deploy.preprod.tests.test_metadata_fingerprint_order',modules)
        self.assertEqual(next(k.value.value for k in node.keywords if k.arg=='timeout'),90)
        self.assertEqual(node.args[1].id,'env')
        self.assertFalse(Path(__file__).name.startswith('test_postgres'))

    def test_source_and_protected_manifest_fail_closed(self):
        self.source.origin_id='pp-live-pp'
        with self.assertRaises(ArchiveIntegrityError):self.invoke()
        self.source.origin_id=CYCLE_ORIGIN
        self.manifest=self.manifest+b' '
        with self.assertRaises(ValueError):
            inspect_page(lambda:self.fail('opened database'),self.source,self.manifest,'0'*64,generation=self.generation)


class RetentionNative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import psycopg
        from psycopg.rows import dict_row
        from types import SimpleNamespace
        cls.external = bool(os.getenv('TRADEBOT_TEST_HISTORY_V2_DSN'))
        if cls.external:
            if ((os.getenv('TRADEBOT_DATA_MODE'),os.getenv('TRADEBOT_ORIGIN_ID'))
                    != ('generated','generated-pp') or not os.getenv('TRADEBOT_TEST_READER_DSN')
                    or not os.getenv('TRADEBOT_TEST_MIGRATOR_DSN')):
                raise RuntimeError('owned generated late-native fixture required')
            cls.pg=SimpleNamespace(admin=lambda:psycopg.connect(os.environ['TRADEBOT_TEST_HISTORY_V2_DSN'],
                row_factory=dict_row,autocommit=True))
            identity_sql="""SELECT current_database() db,inet_server_addr()::text address,
                inet_server_port() port,pg_postmaster_start_time() birth,
                (SELECT environment||':'||foundation_version::text FROM ops.environment_identity WHERE singleton) foundation,
                session_user,current_user"""
            with cls.pg.admin() as db:
                archive_identity=db.execute(identity_sql).fetchone()
            with psycopg.connect(os.environ['TRADEBOT_TEST_READER_DSN'],row_factory=dict_row) as db:
                reader_identity=db.execute(identity_sql).fetchone()
            from postgres.connection import connect_migrator
            with connect_migrator(os.environ['TRADEBOT_TEST_MIGRATOR_DSN']) as db:
                migrator_identity=db.execute(identity_sql).fetchone()
            keys=('db','address','port','birth','foundation')
            if (archive_identity['db']!='tradebot_pp' or archive_identity['foundation']!='preprod:1'
                    or archive_identity['current_user']!='postgres'
                    or (reader_identity['session_user'],reader_identity['current_user'])!=('tradebot_reader','tradebot_reader')
                    or any(tuple(v[k] for k in keys)!=tuple(archive_identity[k] for k in keys)
                        for v in (reader_identity,migrator_identity))):
                raise RuntimeError('archive/local generated server identity mismatch')
            # No external CREATEROLE, grants, policies or schema installation.
            with cls.pg.admin() as db:
                for name in ('structured_revision_payloads','structured_receipts','generation_checkpoints'):
                    if db.execute('SELECT to_regclass(%s) relation',('history_v2.'+name,)).fetchone()['relation'] is None:
                        raise RuntimeError('late-native history setup absent')
            from postgres.connection import connect_migrator
            with connect_migrator(os.environ['TRADEBOT_TEST_MIGRATOR_DSN']) as db:
                row=db.execute('SELECT session_user,current_user,(SELECT rolcreaterole FROM pg_roles WHERE rolname=session_user) createrole').fetchone()
                if (row['session_user'],row['current_user'],row['createrole'])!=('tradebot_migrator','tradebot_owner',False):
                    raise RuntimeError('restricted foundation fixture required')
            return
        from test_pp_initial_trial_drain import InitialSealNative
        cls.pg=InitialSealNative
        cls.pg.setUpClass()
        try:
            with cls.pg.admin() as db:
                for role in ('anon','authenticated','service_role','tradebot_pp_history'):
                    if not db.execute('SELECT FROM pg_roles WHERE rolname=%s',(role,)).fetchone():
                        db.execute('CREATE ROLE '+role+' NOLOGIN')
                for path in ('backend/postgres/history_v2_contract.sql',
                        'supabase/migrations/20261118012340_structured_receipts_v2.sql',
                        'supabase/migrations/20261119020000_pp_structured_revision_payloads.sql'):
                    db.execute((ROOT/path).read_text())
        except BaseException:
            cls.pg.tearDownClass();raise

    @classmethod
    def tearDownClass(cls):
        if not cls.external: cls.pg.tearDownClass()

    def cleanup_owned(self, generations, protected_created, custody_table, before_counts):
        # Exact test-owned scope; never truncate shared history or alter policies.
        with self.pg.admin() as db,db.transaction():
            for table in ('structured_revision_payloads','structured_receipts','generation_checkpoints'):
                db.execute('DELETE FROM history_v2.'+table+' WHERE origin_id=%s AND generation_id=ANY(%s::text[])',
                    (CYCLE_ORIGIN,generations))
            db.execute('DELETE FROM history_v2.current_prices WHERE origin_id=%s AND generation_id=ANY(%s::text[])',(CYCLE_ORIGIN,generations))
            target=generations[0]
            db.execute("""DELETE FROM history_v2.candles WHERE origin_id=%s AND source='coinbase'
                AND symbol='BTC-USD' AND granularity=60 AND time=ANY(%s::bigint[])
                AND payload->>'fixture_generation'=%s""",(CYCLE_ORIGIN,self.owned_candle_times,target))
            db.execute('DELETE FROM core.snapshot_evidence WHERE origin_id=%s AND snapshot_id=%s AND evidence_id=%s',
                (CYCLE_ORIGIN,'keep-snapshot-'+target,'keep-evidence-'+target))
            db.execute('DELETE FROM core.feature_snapshots WHERE origin_id=%s AND snapshot_id=%s AND market_id=%s',
                (CYCLE_ORIGIN,'keep-snapshot-'+target,'fixture-market-'+target))
            db.execute('DELETE FROM core.protected_evidence WHERE origin_id=%s AND generation_id=%s AND evidence_id=%s',
                (CYCLE_ORIGIN,target,'keep-evidence-'+target))
            db.execute('DELETE FROM core.markets WHERE origin_id=%s AND market_id=%s',
                (CYCLE_ORIGIN,'fixture-market-'+target))
            db.execute('DELETE FROM ops.outbox WHERE origin_id=%s AND generation_id=ANY(%s::text[])',(CYCLE_ORIGIN,generations))
            db.execute('DELETE FROM archive.generations WHERE generation_id=ANY(%s::text[])',(generations+protected_created,))
            db.execute('DROP TABLE IF EXISTS '+custody_table)
            after={name:db.execute('SELECT count(*) n FROM history_v2.'+name).fetchone()['n'] for name in before_counts}
            self.assertEqual(after,before_counts)

    def test_native_cleanup_replay_and_all_refusal_paths(self):
        import psycopg
        from psycopg.rows import dict_row
        from psycopg.types.json import Jsonb
        target=str(uuid4()); protected=[];owned=[target];protected_created=[]
        custody_table='archive.fixture_retention_'+uuid4().hex
        self.owned_candle_times=[]
        market_key='fixture-market-'+target;evidence_key='keep-evidence-'+target;snapshot_key='keep-snapshot-'+target
        with self.pg.admin() as db:
            self.assertIsNone(db.execute('SELECT FROM archive.generations WHERE origin_id=%s LIMIT 1',(CYCLE_ORIGIN,)).fetchone())
            for table in ('structured_revision_payloads','structured_receipts','generation_checkpoints','candles','current_prices'):
                self.assertIsNone(db.execute('SELECT FROM history_v2.'+table+' WHERE origin_id=%s LIMIT 1',(CYCLE_ORIGIN,)).fetchone())
            for table in ('snapshot_evidence','feature_snapshots','protected_evidence','markets'):
                self.assertIsNone(db.execute('SELECT FROM core.'+table+' WHERE origin_id=%s LIMIT 1',(CYCLE_ORIGIN,)).fetchone())
            before_counts={name:db.execute('SELECT count(*) n FROM history_v2.'+name).fetchone()['n']
                for name in ('structured_revision_payloads','structured_receipts','generation_checkpoints','candles','current_prices')}
            ids=[r['id'] for r in db.execute("SELECT nextval(pg_get_serial_sequence('ops.outbox','id')) id FROM generate_series(1,20)").fetchall()]
            first_id,extra_id,newer_id=ids[0],ids[18],ids[19]
            db.execute('CREATE TABLE '+custody_table+'(id bigint PRIMARY KEY,custody jsonb NOT NULL)')
        self.addCleanup(self.cleanup_owned,owned,protected_created,custody_table,before_counts)
        with self.pg.admin() as db:
            for n in range(11):
                origin='unused' if n==0 else 'generated-retained-'+uuid4().hex
                # rotation_scope's existing DISPLAY_ORIGIN is the actual old watch.
                if n==0:
                    from postgres.cloud_origin_binding import DISPLAY_ORIGIN
                    origin=DISPLAY_ORIGIN
                for slot in ('A','B'):
                    existing=db.execute("SELECT generation_id FROM archive.generations WHERE origin_id=%s AND slot=%s AND state<>'retired'",(origin,slot)).fetchone()
                    if existing:
                        protected.append([origin,existing['generation_id'],slot]);continue
                    generation=str(uuid4());protected.append([origin,generation,slot]);protected_created.append(generation)
                    db.execute("""INSERT INTO archive.generations(origin_id,generation_id,slot,state,
                        partition_name,created_at,started_at,sealed_at)
                        VALUES(%s,%s,%s,'sealed',%s,now(),now()-interval '1 day',now())""",
                        (origin,generation,slot,'events_g_'+generation.replace('-','')))
            db.execute("""INSERT INTO archive.generations(origin_id,generation_id,slot,state,
                partition_name,created_at,started_at,sealed_at) VALUES(%s,%s,'A','sealed',%s,now(),now()-interval '1 day',now())""",
                (CYCLE_ORIGIN,target,'events_g_'+target.replace('-','')))
        manifest=encoded(dict(format=FORMAT,origin=CYCLE_ORIGIN,source_sha='a'*40,
            nonce=str(uuid4()),anchor=str(uuid4()),protected=protected))
        local=lambda:psycopg.connect(**({'conninfo':os.environ['TRADEBOT_TEST_READER_DSN']} if self.external else
            {'host':str(self.pg.socket),'user':'tradebot_reader','dbname':'tradebot_pp'}),row_factory=dict_row)
        @contextmanager
        def cloud_read(*,timeout_seconds):
            with psycopg.connect(**({'conninfo':os.environ['TRADEBOT_TEST_HISTORY_V2_DSN']} if self.external else
                    {'host':str(self.pg.socket),'user':'postgres','dbname':'tradebot_pp'}),
                    options='-c default_transaction_read_only=on',row_factory=dict_row) as db:
                self.assertEqual(db.execute("SELECT current_setting('transaction_read_only') ro").fetchone()['ro'],'on')
                db.rollback()
                yield db
        writer=lambda **_:self.pg.admin()
        stamp=datetime(2026,12,3,4,5,tzinfo=timezone.utc)
        records=[]
        def add(table,payload):
            payload['content_hash']=sha256(encoded(payload))
            row=dict(id=ids[len(records)],origin_id=CYCLE_ORIGIN,generation_id=target,entity_type=table,
                entity_id=encoded([payload[k] for k in TABLE_KEYS[table]]).decode(),
                content_hash=payload['content_hash'],payload=payload)
            records.append(row);return row
        for i in range(17):
            at=stamp-timedelta(minutes=17-i)
            self.owned_candle_times.append(int(at.timestamp()))
            add('core.candles',dict(origin_id=CYCLE_ORIGIN,source='coinbase',symbol='BTC-USD',
                granularity=60,time=int(at.timestamp()),low='99',high='103',open='100',
                close=str(100+(i%3)/10),volume='1E-8',first_seen=at.isoformat(),payload={'generated_only':True,'fixture_generation':target,'padding':'p'*2048}))
        add('core.current_prices',dict(origin_id=CYCLE_ORIGIN,source='coinbase',symbol='BTC-USD',
            event_id='old-asof-tick',generation_id=target,source_time=stamp.isoformat(),
            source_epoch=str(int(stamp.timestamp())),received_at=stamp.isoformat(),available_at=stamp.isoformat(),
            price='100.10000000000000001',size='0.00001',payload={'generated_only':True,'fixture_generation':target,'padding':'p'*2048}))
        with patch('postgres.history_v2_transport.PP_STRUCTURED_ORIGIN',CYCLE_ORIGIN):
            cloud_writer=HistoryV2PostgresTransport(writer,origin_id=CYCLE_ORIGIN,generation_id=target,
                expected_database='tradebot_pp',expected_role='postgres',retain_revisions=True)
            cloud=HistoryV2PostgresTransport(cloud_read,origin_id=CYCLE_ORIGIN,generation_id=target,
                expected_database='tradebot_pp',expected_role='postgres',retain_revisions=True)
        cloud_writer.put_structured(records,timeout_seconds=4)
        with self.pg.admin() as db:
            for r in records:
                db.execute("""INSERT INTO ops.outbox(id,origin_id,generation_id,entity_type,entity_id,
                    content_hash,payload,created_at,acknowledged_at) OVERRIDING SYSTEM VALUE VALUES(%s,%s,%s,%s,%s,%s,%s,now(),now())""",
                    (r['id'],CYCLE_ORIGIN,target,r['entity_type'],r['entity_id'],r['content_hash'],Jsonb(r['payload'])))
            retained_before=db.execute('SELECT to_jsonb(g) body FROM archive.generations g WHERE generation_id=ANY(%s::text[]) ORDER BY generation_id',([p[1] for p in protected],)).fetchall()
            core_before=db.execute('SELECT count(*) n FROM core.protected_evidence').fetchone()['n']
        def plan(): return inspect_page(local,cloud,manifest,sha256(manifest),generation=target)
        def replay(rows):
            market={'id':'fixture','start':(stamp-timedelta(minutes=5)).isoformat(),
                'end':(stamp+timedelta(minutes=10)).isoformat(),'first_seen':(stamp-timedelta(minutes=5)).isoformat(),'target_usd':'100'}
            candles=[];price=None
            for r in rows:
                p=r['payload']
                if r['entity_type']=='core.candles':
                    candles.append(dict(source=p['source'],symbol=p['symbol'],granularity=p['granularity'],
                        start=datetime.fromtimestamp(p['time'],timezone.utc).isoformat(),received_at=p['first_seen'],close=p['close'],volume=p['volume']))
                elif r['entity_type']=='core.current_prices':
                    price=dict(source=p['source'],source_time=p['source_time'],received_at=p['received_at'],
                        event_id=p['event_id'],origin=p['origin_id'],generation_id=p['generation_id'],content_hash=p['content_hash'],price_usd=p['price'])
            values,quality,evidence=calculate(market,price,candles,stamp)
            return encoded([values,quality,evidence,baseline(values,quality)])
        original_result=replay(records)
        self.assertIsNotNone(json.loads(original_result)[3][0]) # Actual baseline returns a probability.
        # Missing ACK: no hosted call can compensate for a missing local ACK.
        with self.pg.admin() as db:db.execute(f'UPDATE ops.outbox SET acknowledged_at=NULL WHERE id={first_id}')
        self.assertEqual(plan()['blockers'],[{'id':first_id,'reason':'unacknowledged'}])
        with self.pg.admin() as db:db.execute(f'UPDATE ops.outbox SET acknowledged_at=now() WHERE id={first_id}')
        # Missing receipt/revision and mismatched cached payload all refuse parity.
        with self.pg.admin() as db:db.execute(f'DELETE FROM history_v2.structured_revision_payloads WHERE origin_id=\'{CYCLE_ORIGIN}\' AND generation_id=\'{target}\' AND outbox_id={first_id}')
        with self.assertRaises(ArchiveIntegrityError):plan()
        with self.pg.admin() as db:db.execute(f'INSERT INTO history_v2.structured_revision_payloads VALUES(%s,%s,{first_id},%s)',(CYCLE_ORIGIN,target,encoded(records[0])))
        with self.pg.admin() as db:db.execute(f'UPDATE ops.outbox SET payload=jsonb_set(payload,\'{{close}}\',\'"102"\') WHERE id={first_id}')
        with self.assertRaises(ArchiveIntegrityError):plan()
        with self.pg.admin() as db:db.execute(f'UPDATE ops.outbox SET payload=%s WHERE id={first_id}',(Jsonb(records[0]['payload']),))
        # A forged checkpoint cannot bless a complete-looking revision set.
        with self.pg.admin() as db:db.execute("UPDATE history_v2.generation_checkpoints SET content_hash=repeat('0',64) WHERE origin_id=%s AND generation_id=%s",(CYCLE_ORIGIN,target))
        with self.assertRaises(ArchiveIntegrityError):plan()
        cloud_writer.put_structured(records,timeout_seconds=4)
        # Read-only planner cannot be aimed at any of the actual 22 protected IDs.
        with self.assertRaises(ArchiveIntegrityError):
            inspect_page(local,cloud,manifest,sha256(manifest),generation=protected[0][1])
        with self.pg.admin() as db:db.execute("UPDATE archive.generations SET state='collecting' WHERE generation_id=%s",(target,))
        with self.assertRaises(ArchiveIntegrityError):plan()
        with self.pg.admin() as db:db.execute("UPDATE archive.generations SET state='sealed' WHERE generation_id=%s",(target,))
        # A real deterministic FK edge blocks this page. Preserve the entire
        # referenced core graph; it is not assigned to a generation by timestamp.
        with self.pg.admin() as db:
            db.execute("""INSERT INTO core.markets(origin_id,market_id,source,slug,duration,start_time,end_time,
                start_epoch,end_epoch,status,first_seen,last_seen,payload,content_hash)
                VALUES(%s,%s,'polymarket',%s,900,
                '2026-12-03T04:00:00+00:00','2026-12-03T04:15:00+00:00',
                1796270400,1796271300,'active',now(),now(),'{}',repeat('a',64))""",(CYCLE_ORIGIN,market_key,market_key))
            db.execute("""INSERT INTO core.protected_evidence(origin_id,evidence_id,generation_id,source,event_id,kind,
                received_at,available_at,payload,content_hash) VALUES(%s,%s,%s,'coinbase','keep-event',
                'fixture',now(),now(),'{}',repeat('b',64))""",(CYCLE_ORIGIN,evidence_key,target))
            db.execute("""INSERT INTO core.feature_snapshots(origin_id,snapshot_id,market_id,as_of,version,
                values_json,quality_json,evidence_json,content_hash) VALUES(%s,%s,%s,now(),
                1,'{}','{}','{}',repeat('c',64))""",(CYCLE_ORIGIN,snapshot_key,market_key))
            db.execute('INSERT INTO core.snapshot_evidence VALUES(%s,%s,%s)',(CYCLE_ORIGIN,snapshot_key,evidence_key))
            db.execute(f"INSERT INTO ops.outbox(id,origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at,acknowledged_at)\n                OVERRIDING SYSTEM VALUE SELECT {extra_id},origin_id,generation_id,'core.protected_evidence','fixture',content_hash,\n                to_jsonb(e),now(),now() FROM core.protected_evidence e WHERE evidence_id='{evidence_key}' AND origin_id=\'{CYCLE_ORIGIN}\'")
        self.assertEqual(plan()['blockers'],[{'id':extra_id,'reason':'retirement_payload_dependency'},
            {'id':extra_id,'reason':'deterministic_reference'}])
        with self.pg.admin() as db:
            db.execute(f'DELETE FROM ops.outbox WHERE id={extra_id}') # Generated test-only setup row; keep all core.
            core_before=db.execute('SELECT count(*) n FROM core.protected_evidence').fetchone()['n']
            core_graph_before=db.execute("""SELECT to_jsonb(s) body FROM core.feature_snapshots s
                UNION ALL SELECT to_jsonb(s) FROM core.snapshot_evidence s
                UNION ALL SELECT to_jsonb(s) FROM core.protected_evidence s""").fetchall()
        # Advance the same hosted current-price projection in a newer revision;
        # exact as-of replay must still use the original sealed-generation input.
        from copy import deepcopy
        newer=deepcopy(records[-1]);newer['id']=newer_id;newer['generation_id']=str(uuid4());owned.append(newer['generation_id'])
        newer['payload'].update(event_id='future-tick',generation_id=newer['generation_id'],
            source_time=(stamp+timedelta(seconds=1)).isoformat(),
            source_epoch=str(int(stamp.timestamp())+1),received_at=(stamp+timedelta(seconds=1)).isoformat(),
            available_at=(stamp+timedelta(seconds=1)).isoformat(),price='102.01')
        del newer['payload']['content_hash']
        newer['content_hash']=newer['payload']['content_hash']=sha256(encoded(newer['payload']))
        with patch('postgres.history_v2_transport.PP_STRUCTURED_ORIGIN',CYCLE_ORIGIN):
            successor=HistoryV2PostgresTransport(writer,origin_id=CYCLE_ORIGIN,generation_id=newer['generation_id'],
                expected_database='tradebot_pp',expected_role='postgres',retain_revisions=True)
        successor.put_structured([newer],timeout_seconds=4)
        result=plan();self.assertTrue(result['exact_archive_replay_verified']);self.assertFalse(result['cleanup_authorized'])
        self.assertEqual(result['rows'],len(records))
        # GENERATED-ONLY experimental mutation. This helper lives only in this
        # unittest, cannot receive a DSN, and uses the owned fixture's admin.
        def fixture_cleanup():
            self.assertTrue(self.external or str(self.pg.socket).startswith(str(self.pg.root)))
            checked=plan()
            if checked['blockers'] or not checked['exact_archive_replay_verified']:
                raise ArchiveIntegrityError('fixture retention eligibility refused')
            archived,_=cloud.read_retirement_revisions(records,max_bytes=256*1024,timeout_seconds=4)
            if encoded(archived)!=encoded(records): raise ArchiveIntegrityError('fixture replay changed')
            with self.pg.admin() as db,db.transaction():
                rows=db.execute('SELECT * FROM ops.outbox WHERE origin_id=%s AND generation_id=%s ORDER BY id FOR UPDATE',
                    (CYCLE_ORIGIN,target)).fetchall()
                if ([r['id'] for r in rows]!=[r['id'] for r in records]
                        or not all(r['acknowledged_at'] for r in rows)):
                    raise ArchiveIntegrityError('fixture mutation-time ACK/identity changed')
                if db.execute("""SELECT EXISTS(SELECT FROM ops.outbox o JOIN core.snapshot_evidence s
                        ON s.origin_id=o.origin_id AND s.evidence_id=o.payload->>'evidence_id'
                        WHERE o.origin_id=%s AND o.generation_id=%s AND o.entity_type='core.protected_evidence')
                    OR EXISTS(SELECT FROM ops.outbox o JOIN core.outcomes s
                        ON s.origin_id=o.origin_id AND s.evidence_id=o.payload->>'evidence_id'
                        WHERE o.origin_id=%s AND o.generation_id=%s AND o.entity_type='core.protected_evidence') blocked""",
                        (CYCLE_ORIGIN,target,CYCLE_ORIGIN,target)).fetchone()['blocked']:
                    raise ArchiveIntegrityError('fixture mutation-time reference changed')
                from postgres.outbox_packing import envelope
                if encoded([envelope(r) for r in rows])!=encoded(archived):
                    raise ArchiveIntegrityError('fixture mutation-time bytes changed')
                for custody in checked['compact_custody']:
                    db.execute(f'INSERT INTO {custody_table} VALUES(%s,%s)',(custody['id'],Jsonb(custody)))
                    db.execute("UPDATE ops.outbox SET payload='{}'::jsonb WHERE id=%s AND origin_id=%s AND generation_id=%s AND acknowledged_at IS NOT NULL",
                        (custody['id'],CYCLE_ORIGIN,target))
        # Mutation helper itself refuses a newly missing ACK and writes no ledger.
        with self.pg.admin() as db:db.execute(f'UPDATE ops.outbox SET acknowledged_at=NULL WHERE id={first_id}')
        with self.assertRaises(ArchiveIntegrityError): fixture_cleanup()
        with self.pg.admin() as db:
            self.assertEqual(db.execute(f'SELECT count(*) n FROM {custody_table}').fetchone()['n'],0)
            self.assertEqual(db.execute(f'SELECT payload FROM ops.outbox WHERE id={first_id}').fetchone()['payload'],records[0]['payload'])
            db.execute(f'UPDATE ops.outbox SET acknowledged_at=now() WHERE id={first_id}')
        # Missing hosted revision and receipt also refuse the mutation helper.
        with self.pg.admin() as db:db.execute(f'DELETE FROM history_v2.structured_revision_payloads WHERE origin_id=\'{CYCLE_ORIGIN}\' AND generation_id=\'{target}\' AND outbox_id={first_id}')
        with self.assertRaises(ArchiveIntegrityError):fixture_cleanup()
        with self.pg.admin() as db:db.execute(f'INSERT INTO history_v2.structured_revision_payloads VALUES(%s,%s,{first_id},%s)',(CYCLE_ORIGIN,target,encoded(records[0])))
        with self.pg.admin() as db:db.execute(f"UPDATE history_v2.structured_receipts SET payload_hash=repeat('0',64) WHERE origin_id=\'{CYCLE_ORIGIN}\' AND generation_id=\'{target}\' AND outbox_id={first_id}")
        with self.assertRaises(ArchiveIntegrityError):fixture_cleanup()
        with self.pg.admin() as db:db.execute(f'UPDATE history_v2.structured_receipts SET payload_hash=%s WHERE origin_id=\'{CYCLE_ORIGIN}\' AND generation_id=\'{target}\' AND outbox_id={first_id}',(sha256(encoded(records[0]['payload'])),))
        with self.pg.admin() as db:
            db.execute(f"INSERT INTO ops.outbox(id,origin_id,generation_id,entity_type,entity_id,content_hash,payload,created_at,acknowledged_at)\n                OVERRIDING SYSTEM VALUE SELECT {extra_id},origin_id,generation_id,'core.protected_evidence','fixture',content_hash,\n                to_jsonb(e),now(),now() FROM core.protected_evidence e WHERE evidence_id='{evidence_key}' AND origin_id=\'{CYCLE_ORIGIN}\'")
        with self.assertRaises(ArchiveIntegrityError):fixture_cleanup()
        with self.pg.admin() as db:
            db.execute(f'DELETE FROM ops.outbox WHERE id={extra_id}')
            self.assertEqual(db.execute(f'SELECT count(*) n FROM {custody_table}').fetchone()['n'],0)
            before_payload_bytes=db.execute('SELECT sum(octet_length(payload::text)) n FROM ops.outbox WHERE generation_id=%s',(target,)).fetchone()['n']
        fixture_cleanup()
        recovered=cloud.read_revisions([r['id'] for r in records],max_bytes=256*1024,timeout_seconds=4)
        self.assertEqual(replay(recovered),original_result)
        with self.pg.admin() as db:
            self.assertTrue(all(r['payload']=={} for r in db.execute('SELECT payload FROM ops.outbox WHERE generation_id=%s',(target,)).fetchall()))
            self.assertEqual(core_before,db.execute('SELECT count(*) n FROM core.protected_evidence').fetchone()['n'])
            self.assertEqual(core_graph_before,db.execute("SELECT to_jsonb(s) body FROM core.feature_snapshots s UNION ALL SELECT to_jsonb(s) FROM core.snapshot_evidence s UNION ALL SELECT to_jsonb(s) FROM core.protected_evidence s").fetchall())
            self.assertEqual(retained_before,db.execute('SELECT to_jsonb(g) body FROM archive.generations g WHERE generation_id=ANY(%s::text[]) ORDER BY generation_id',([p[1] for p in protected],)).fetchall())
            compact=db.execute(f'SELECT custody FROM {custody_table} ORDER BY id').fetchall()
            self.assertEqual([r['custody'] for r in compact],result['compact_custody'])
            after_payload_bytes=db.execute('SELECT sum(octet_length(payload::text)) n FROM ops.outbox WHERE generation_id=%s',(target,)).fetchone()['n']
            custody_bytes=db.execute(f'SELECT sum(octet_length(custody::text)) n FROM {custody_table}').fetchone()['n']
            self.assertLess(after_payload_bytes+custody_bytes,before_payload_bytes)
            print('GENERATED_ONLY_RETENTION_BYTES',json.dumps(dict(rows=len(records),payload_before=int(before_payload_bytes),
                payload_after=int(after_payload_bytes),compact_custody=int(custody_bytes),
                logical_net_payload_reduction=int(before_payload_bytes-after_payload_bytes-custody_bytes),
                filesystem_reclaimed_proven=False,hosted_retention_qualified=False),sort_keys=True))
