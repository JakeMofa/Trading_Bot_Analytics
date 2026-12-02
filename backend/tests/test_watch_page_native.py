"""Prove a real committed 100-row import can replay safely after late readback failure."""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from postgres.archive_codec import ArchiveIntegrityError, encoded
from postgres.cloud_origin_binding import DISPLAY_ORIGIN as ORIGIN, WatchRecurringPage, cloud_binding
from postgres.connection import connect
from postgres.history_v2_transport import HistoryV2PostgresTransport
from postgres.lifecycle import LifecycleRepository
from postgres.pp_structured_drain import drain_bounded
from test_history_v2_transport_pg import envelope
import test_pp_initial_trial_drain as fixture

ROOT = Path(__file__).resolve().parents[2]
GENERATION = '00000000-0000-4000-8000-000000000001'


class WatchPageNative(unittest.TestCase):
    # This fixture creates a fresh temporary PG cluster, disables TCP, and applies
    # the real local migrations. Both databases disappear when the test ends.
    setUpClass = classmethod(fixture.InitialSealNative.setUpClass.__func__)
    tearDownClass = classmethod(fixture.InitialSealNative.tearDownClass.__func__)
    admin = classmethod(fixture.InitialSealNative.admin.__func__)

    def test_independently_committed_import_replays_after_98th_row_fails(self):
        import psycopg
        from decimal import Decimal
        from psycopg.rows import dict_row
        from psycopg.types.json import Jsonb
        role = cloud_binding(ORIGIN)
        with self.admin('postgres') as cloud:
            cloud.execute('CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role')
            for migration in sorted((ROOT/'supabase/migrations').glob('*.sql')):
                cloud.execute(migration.read_text())
            cloud.execute((ROOT/'supabase/review/pp_benchmark_watch_structured.sql').read_text())
            for login in (role.writer_role, role.reader_role):
                cloud.execute(psycopg.sql.SQL('ALTER ROLE {} LOGIN').format(psycopg.sql.Identifier(login)))

        base = datetime(2026,12,1,tzinfo=timezone.utc)
        rows = []
        for i in range(101):
            instant = base + timedelta(seconds=i)
            payload = dict(origin_id=ORIGIN,source='coinbase',symbol='BTC-USD',granularity=60,
                           time=int(base.timestamp())+60*i,low='99.0',high='101.0',open='100.0',
                           close='100.1000',volume='1.0',first_seen=instant.isoformat(),
                           payload={'generated':True},content_hash=f'{i+1:064x}')
            table = 'core.candles'
            if i in (48,97,99,100):
                # Same mutable key inside the widened first page and across the next page.
                table = 'core.current_prices'
                payload = dict(origin_id=ORIGIN,source='coinbase',symbol='BTC-USD',event_id=f'tick-{i+1}',
                               generation_id=GENERATION,source_time=instant.isoformat(),
                               source_epoch=str(int(instant.timestamp())),received_at=instant.isoformat(),
                               available_at=instant.isoformat(),price=f'100.{i+1:04d}',size=None,
                               payload={'generated':True},content_hash=f'{i+1:064x}')
            rows.append(envelope(i+1,table,payload,GENERATION))
        checkpoint = 'structured:verified-acks-v1'
        with self.admin() as local:
            local.execute("""INSERT INTO archive.generations(origin_id,generation_id,slot,state,
                partition_name,created_at,started_at) VALUES(%s,%s,'B','collecting',%s,now(),now())""",
                (ORIGIN,GENERATION,'events_g_'+GENERATION.replace('-','')))
            local.execute("""INSERT INTO archive.checkpoints VALUES(%s,%s,%s,'{"rows":0}',now())""",
                          (ORIGIN,GENERATION,checkpoint))
            local.cursor().executemany("""INSERT INTO ops.outbox(id,origin_id,generation_id,entity_type,entity_id,
                content_hash,payload,created_at) OVERRIDING SYSTEM VALUE VALUES(%s,%s,%s,%s,%s,%s,%s,now())""",
                [(r['id'],ORIGIN,GENERATION,r['entity_type'],r['entity_id'],r['content_hash'],Jsonb(r['payload']))
                 for r in rows])
        def assert_local_acks(n):
            with self.admin() as db:
                db.read_only = True
                self.assertEqual(db.execute("""SELECT count(*) AS n FROM ops.outbox
                    WHERE origin_id=%s AND generation_id=%s AND acknowledged_at IS NOT NULL""",
                    (ORIGIN,GENERATION)).fetchone()['n'],n)
                self.assertEqual(db.execute("""SELECT cursor FROM archive.checkpoints
                    WHERE origin_id=%s AND generation_id=%s AND consumer=%s""",
                    (ORIGIN,GENERATION,checkpoint)).fetchone()['cursor'],{'rows':n})
        def assert_hosted_rows(n):
            with psycopg.connect(host=str(self.socket), dbname='postgres',user=role.reader_role,row_factory=dict_row) as ro:
                ro.read_only=True
                found=ro.execute("""SELECT outbox_id,envelope FROM history_v2.structured_revision_payloads
                    WHERE origin_id=%s AND generation_id=%s ORDER BY outbox_id""",(ORIGIN,GENERATION)).fetchall()
                self.assertEqual([(r['outbox_id'],bytes(r['envelope'])) for r in found],
                                 [(r['id'],encoded(r)) for r in rows[:n]])
                price=ro.execute("""SELECT event_id,content_hash,price FROM history_v2.current_prices
                    WHERE origin_id=%s AND source='coinbase' AND symbol='BTC-USD'""",(ORIGIN,)).fetchone()
                expected=next(r['payload'] for r in reversed(rows[:n]) if r['entity_type']=='core.current_prices')
                self.assertEqual((price['event_id'],price['content_hash'],price['price']),
                                 (expected['event_id'],expected['content_hash'],Decimal(expected['price'])))
        repo = LifecycleRepository(lambda:connect(self.lifecycle_dsn))
        profile = WatchRecurringPage.UP_TO_100
        with psycopg.connect(host=str(self.socket),dbname='postgres',user=role.writer_role,
                             row_factory=dict_row,autocommit=True) as writer:
            @contextmanager
            def session(*,timeout_seconds):
                self.assertLessEqual(timeout_seconds,4)
                yield writer
            transport = HistoryV2PostgresTransport(session,origin_id=ORIGIN,generation_id=GENERATION,
                expected_database='postgres',expected_role=role.writer_role,retain_revisions=True,
                sync_barriers=True,watch_profile=profile)
            def run():
                return drain_bounded(repo,lambda *args,**kw:transport,
                                     execute=True,origin_id=ORIGIN,limits=profile)
            actual_read = transport.read_structured_authenticated
            def corrupt_tail(records,**kwargs):
                result = actual_read(records,**kwargs)
                self.assertEqual(len(result),100)
                result[97]['content_hash']='f'*64
                return result
            with patch.object(transport,'read_structured_authenticated',corrupt_tail), self.assertRaises(ArchiveIntegrityError):
                run()
            assert_hosted_rows(100)
            assert_local_acks(0)
            for expected in (100,1):
                acknowledged=run()
                self.assertEqual((acknowledged['acknowledged'],acknowledged['cloud_operations']),(expected,2))
            assert_hosted_rows(101)
            assert_local_acks(101)
