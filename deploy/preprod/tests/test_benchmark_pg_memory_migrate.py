"""No Docker mutation in these tests; emulate the single in-place update."""
import copy
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
import sys
import unittest
import uuid
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import benchmark_pg_memory_migrate as m


def evidence():
    fp = dict(n=17, digest='a'*64)
    return dict(version=1,instance=m.BENCHMARK_INSTANCE,observed_at_utc=datetime.now(timezone.utc).isoformat(),
                postgres_id='a'*64,postgres_volume=m.memory.POSTGRES_VOLUME,source_sha='b'*40,
                origin=m.DISPLAY_ORIGIN,generation=m.ANCHOR,epoch=11,
                current=dict(raw=fp,outbox=dict(fp,acks=17,hi=123)),
                retained=[dict(id=str(uuid.uuid4()),origin='pp-live-fixture',slot='A',state='sealed',
                               catalog='a'*64,raw=fp,outbox=dict(fp,ack=17)) for _ in range(20)])


class MemoryMigration(unittest.TestCase):
    def setUp(self):
        self.proof=evidence()
        self.cid=self.proof['postgres_id']
        self.quota=m.memory.DEFAULT_BYTES
        self.old=Mock(spec=m.memory.MemoryProfile,profile_id=m.memory.DEFAULT_PROFILE)
        self.new=Mock(profile_id=m.memory.BENCHMARK_PROFILE,postgres_id=self.cid)
        self.budget=Mock()
        self.budget.run.side_effect=self.docker
        self.actions=Mock()
        self.actions._environment.return_value={}
        self.actions._inspect.side_effect=lambda b,ids:[self.inspect()]
        self.files={}
        self.published=self.patch(m,'_new_file',side_effect=lambda path,document:self.files.setdefault(path,document))
        self.profile=self.patch(m.memory,'resolve_profile',side_effect=lambda:self.new if m.memory.PROFILE_PATH in self.files else self.old)
        self.patch(m,'no_authority')
        self.headroom=self.patch(m,'host_headroom')
        self.patch(m,'_kernel',return_value=('boot',123,4,'100000 100000'))
        self.patch(m,'_writer_check',return_value='unchanged DB start')
        self.patch(m.os.path,'lexists',side_effect=lambda name:name in self.files)
        self.row_mutator=lambda row:row

    def patch(self, on, name, **kw):
        p=patch.object(on,name,**kw)
        self.addCleanup(p.stop)
        return p.start()

    def docker(self,args,**kwargs):
        self.assertEqual(args,['docker','update','--memory','1g','--memory-swap','1g',self.cid])
        self.assertIn(m.ATTEMPT,self.files)
        self.assertNotIn(m.memory.PROFILE_PATH,self.files)
        self.quota=m.memory.BENCHMARK_BYTES
        return b'updated'

    def inspect(self):
        row=dict(Id=self.cid,Name='/'+m.PROJECT+'-postgres-1',State=dict(Running=True,OOMKilled=False,Pid=404,
                 StartedAt='started'),Image='sha256:'+'b'*64,Config=dict(Image=m.PG_IMAGE,Cmd=m.PG_COMMAND),
                 HostConfig=dict(Memory=self.quota,MemorySwap=self.quota,NanoCpus=10**9,PidsLimit=128),
                 Mounts=[dict(Type='volume',Name=m.memory.POSTGRES_VOLUME,Destination='/var/lib/postgresql/data')],
                 RestartCount=0)
        return self.row_mutator(row)

    def perform(self):
        return m.change(self.actions,self.budget,self.proof,'f'*64)

    def test_dry_default_no_marker_docker_or_sql(self):
        with patch.object(m.HostBinding,'from_marker') as marker,patch.object(m,'Budget') as budget,patch('sys.stdout',new_callable=io.StringIO) as stream:
            self.assertEqual(m.main([]),0)
            self.assertTrue(json.loads(stream.getvalue())['dry_run'])
            marker.assert_not_called();budget.assert_not_called()

    def test_low_host_headroom_refuses_before_attempt_or_update(self):
        self.headroom.side_effect=CHECK_HEADROOM
        for size in (0,1536*1024-1):
            with self.subTest(kib=size), patch.object(Path,'read_text',return_value=f'MemAvailable: {size} kB\n'):
                with self.assertRaisesRegex(m.DeploymentHold,'insufficient_postgres_migration_headroom'):
                    self.perform()
        self.assertFalse(self.files)
        self.budget.run.assert_not_called()
        with patch.object(Path,'read_text',return_value='MemAvailable: 1572864 kB\n'):
            CHECK_HEADROOM()

    def test_wrong_host_refuses_before_any_action(self):
        with patch.object(m.HostBinding,'from_marker',return_value=Mock(hostname='tradebot-preprod-01')),patch.object(m,'controller_lock') as lock, patch('sys.stdout',new_callable=io.StringIO) as stream:
            self.assertEqual(m.main(['--apply']),1)
            self.assertEqual(json.loads(stream.getvalue())['reason'],'postgres_memory_wrong_host')
            lock.assert_not_called()

    def test_success_keeps_all_nonmemory_fields_and_publishes_once(self):
        result=self.perform()
        self.assertEqual(result['profile_id'],m.memory.BENCHMARK_PROFILE)
        self.assertEqual(list(self.files),[m.ATTEMPT,m.memory.PROFILE_PATH])
        self.assertEqual(self.files[m.memory.PROFILE_PATH],dict(version=1,profile_id=m.memory.BENCHMARK_PROFILE,
                         instance=m.BENCHMARK_INSTANCE,postgres_id=self.cid,postgres_volume=m.memory.POSTGRES_VOLUME,
                         memory_bytes=1024**3,memory_swap_bytes=1024**3))
        self.budget.run.assert_called_once()
        with self.assertRaises(m.DeploymentHold):self.perform()
        self.budget.run.assert_called_once()

    def test_reordered_identical_mounts_keep_migration_identity(self):
        def mounts(row):
            secret=dict(Type='bind',Source='/secret',Destination='/run/secret',RW=False)
            row['Mounts'].append(secret)
            if self.quota==m.memory.BENCHMARK_BYTES:row['Mounts'].reverse()
            return row
        self.row_mutator=mounts
        self.assertEqual(self.perform()['profile_id'],m.memory.BENCHMARK_PROFILE)

    def test_unexpected_old_quota_cpu_or_volume_cannot_create_attempt(self):
        for key,value in [('Memory',m.memory.BENCHMARK_BYTES),('MemorySwap',-1),('NanoCpus',500000000)]:
            with self.subTest(field=key):
                def mutate(row):
                    row['HostConfig'][key]=value
                    return row
                self.row_mutator=mutate
                with self.assertRaises(m.DeploymentHold):self.perform()
        def wrong_volume(row):
            row['Mounts'][0]['Name']='other'
            return row
        self.row_mutator=wrong_volume
        with self.assertRaises(m.DeploymentHold):self.perform()
        self.assertFalse(self.files)
        self.budget.run.assert_not_called()

    def test_changed_pid_config_or_postgres_start_after_update_stays_unaccepted(self):
        def changed_pid(row):
            if self.quota==m.memory.BENCHMARK_BYTES:row['State']['Pid']+=1
            return row
        self.row_mutator=changed_pid
        with self.assertRaisesRegex(m.DeploymentHold,'identity_changed'):self.perform()
        self.assertEqual(list(self.files),[m.ATTEMPT])
        with self.assertRaisesRegex(m.DeploymentHold,'reconciliation'):self.perform()
        self.budget.run.assert_called_once()

    def test_timeout_after_side_effect_has_no_automatic_retry_shrink_or_profile(self):
        def timeout(args,**kw):
            self.docker(args,**kw)
            raise m.DeploymentHold('child_deadline_exceeded')
        self.budget.run.side_effect=timeout
        with self.assertRaisesRegex(m.DeploymentHold,'child_deadline'):self.perform()
        self.assertEqual(self.quota,m.memory.BENCHMARK_BYTES)
        self.assertEqual(list(self.files),[m.ATTEMPT])
        with self.assertRaisesRegex(m.DeploymentHold,'requires_reconciliation'):self.perform()
        self.budget.run.assert_called_once()

    def test_refuses_incomplete_changed_scope_or_stale_fingerprint(self):
        m.validate_proof(self.proof)
        for update in (dict(observed_at_utc=(datetime.now(timezone.utc)-timedelta(hours=1)).isoformat()),
                       dict(retained=self.proof['retained'][:-1]),dict(generation=str(uuid.uuid4())),
                       dict(instance='tradebot-preprod-01'),dict(postgres_volume='other')):
            with self.subTest(keys=list(update)),self.assertRaises(m.DeploymentHold):
                m.validate_proof(self.proof|update)
        bad=copy.deepcopy(self.proof)
        bad['current']['outbox']['acks']-=1
        with self.assertRaises(m.DeploymentHold):m.validate_proof(bad)

    def test_live_sql_must_bind_global_off_catalog_counts_and_readonly_mode(self):
        # The real reader produces this single JSON result, not a local boolean override.
        proof=self.proof
        expected=dict(global_off=True,epoch=11,current=m.ANCHOR,slot='A',state='collecting',hold=None,pending=False,
                      high=123,acks=17,catalog={r['id']:r['catalog'] for r in proof['retained']},postmaster='start',
                      role='tradebot_reader',read_only='on',durable=['on']*5)
        actual=self.actions._reader_sql
        actual.return_value=json.dumps(expected)
        self.assertEqual(WRITER_CHECK(self.actions,self.budget,proof),'start')
        self.assertIn('collector_session_id IS NOT NULL',actual.call_args.args[1])
        for diff in (dict(global_off=False),dict(hold='disk'),dict(epoch=12),dict(catalog={}),dict(high=124),
                     dict(acks=16),dict(pending=True),dict(role='tradebot_app'),dict(durable=['off']*5)):
            actual.return_value=json.dumps(expected|diff)
            with self.subTest(keys=list(diff)),self.assertRaises(m.DeploymentHold):
                WRITER_CHECK(self.actions,self.budget,proof)

WRITER_CHECK=m._writer_check
CHECK_HEADROOM=m.host_headroom

if __name__=='__main__':
    unittest.main()
