"""Resource profile integration: exact quota selection and foreign runtime refusal."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_linux_actions import configuration, RecordingBudget, IMAGE, CID
import controller as c
import linux_actions as a


class MemoryActions(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.source=Path(self.temp.name)/'source'
        self.stage=Path(self.temp.name)/'stage'
        self.stage.mkdir(mode=0o700)
        self.folder=self.source/'deploy/preprod'
        self.folder.mkdir(parents=True)
        self.context=c.Context(c.Request('a'*40,'b'*64,'c'*64,instance=c.BENCHMARK_INSTANCE),
                               self.source,self.stage,IMAGE)
        self.profile=SimpleNamespace(memory_bytes=1024**3,postgres_id=CID,
            profile_id='benchmark-pg-1g-v1',postgres_volume=a.PG_VOLUME,
            receipt_sha256='d'*64,assert_unchanged=Mock())
        self.actions=a.LinuxActions()
        self.actions._pg_memory_profile=self.profile
        self.budget=RecordingBudget()

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_selected_quota_does_not_widen_default_or_other_services(self):
        config=configuration(self.source)
        pg=config['services']['postgres']
        pg['mem_limit']=pg['memswap_limit']=1024**3
        with self.assertRaises(c.DeploymentHold):a.validate_config(config,self.source,IMAGE)
        a.validate_config(config,self.source,IMAGE,postgres_memory_bytes=1024**3)
        for key,value in (('mem_limit',512*1024**2),('memswap_limit',2*1024**3)):
            bad=deepcopy(config);bad['services']['postgres'][key]=value
            with self.subTest(key=key),self.assertRaises(c.DeploymentHold):
                a.validate_config(bad,self.source,IMAGE,postgres_memory_bytes=1024**3)
        config['services']['api']['mem_limit']=1024**3
        with self.assertRaises(c.DeploymentHold):
            a.validate_config(config,self.source,IMAGE,postgres_memory_bytes=1024**3)

    def test_old_source_uses_only_derived_private_overlay_without_editing_source(self):
        before=list(self.folder.iterdir())
        self.actions._compose(self.context,self.budget,['ps','-q','postgres'])
        overlay=self.context.staging/'benchmark-pg-1g.compose.yaml'
        self.assertEqual(overlay.read_bytes(),a.PG_MEMORY_OVERLAY)
        self.assertEqual(list(self.folder.iterdir()),before)
        self.assertFalse(overlay.is_relative_to(self.source))
        self.assertIn(str(overlay),self.budget.calls[0][0])

    def test_existing_foreign_overlay_is_never_overwritten_or_executed(self):
        overlay=self.context.staging/'benchmark-pg-1g.compose.yaml'
        overlay.write_text('services: {postgres: {privileged: true}}')
        overlay.chmod(0o600)
        with self.assertRaises(c.DeploymentHold):
            self.actions._compose(self.context,self.budget,['ps','-q','postgres'])
        self.assertEqual(self.budget.calls,[])
        self.assertIn('privileged',overlay.read_text())

    def test_fifo_overlay_refuses_before_open_or_docker(self):
        overlay=self.context.staging/'benchmark-pg-1g.compose.yaml'
        os.mkfifo(overlay,0o600)
        with self.assertRaises(c.DeploymentHold):
            self.actions._compose(self.context,self.budget,['ps','-q','postgres'])
        self.assertEqual(self.budget.calls,[])

    def test_overlay_is_only_selected_for_named_profile_and_checked_after_command(self):
        self.actions._compose(self.context,self.budget,['ps','-q','postgres'])
        overlay=self.context.staging/'benchmark-pg-1g.compose.yaml'
        args,_=self.budget.calls[0]
        self.assertIn(str(overlay),args)
        self.assertNotIn('up',args)
        self.assertEqual(self.profile.assert_unchanged.call_count,2)
        self.profile.assert_unchanged.side_effect=[None,c.DeploymentHold('profile_changed')]
        with self.assertRaisesRegex(c.DeploymentHold,'profile_changed'):
            self.actions._compose(self.context,self.budget,['ps','-q','postgres'])

    def pg_row(self):
        return {'Id':CID,'State':{'Running':True,'OOMKilled':False},
            'Config':{'Image':a.PG_IMAGE,'Labels':{'com.docker.compose.project':a.PROJECT}},
            'HostConfig':{'Memory':1024**3,'MemorySwap':1024**3,'PortBindings':{}},
            'NetworkSettings':{'Networks':{a.NETWORK:{}}},
            'Mounts':[{'Destination':'/var/lib/postgresql/data','Type':'volume','Name':a.PG_VOLUME},
                {'Destination':'/docker-entrypoint-initdb.d/10-foundation.sh'},
                *[{'Destination':'/run/secrets/'+name,'Source':str(a.SECRETS/name),'RW':False}
                  for name in ('admin','migrator','application','reader','lifecycle')]]}

    def test_actual_resource_check_binds_existing_container_and_no_swap(self):
        row=self.pg_row()
        identity={'database':'tradebot_pp','environment':'preprod','foundation_version':1,
                  'version':'17.12 fixture',**dict.fromkeys(
                  ('fsync','synchronous_commit','full_page_writes','autovacuum','data_checksums'),'on')}
        self.budget.responses=[json.dumps([{'Internal':True}]).encode()]
        with patch.object(self.actions,'_ids',return_value=[CID]), \
             patch.object(self.actions,'_inspect',return_value=[row]), \
             patch.object(self.actions,'_sql',return_value=json.dumps(identity)):
            self.actions._postgres(self.context,self.budget)
        self.assertEqual(self.actions.pg_id,CID)
        for field,value in (('Id','e'*64),('Memory',512*1024**2),('MemorySwap',2*1024**3)):
            bad=deepcopy(row)
            if field=='Id':bad[field]=value
            else:bad['HostConfig'][field]=value
            with self.subTest(field=field),patch.object(self.actions,'_ids',return_value=[CID]), \
                 patch.object(self.actions,'_inspect',return_value=[bad]), \
                 patch.object(self.actions,'_sql') as sql,self.assertRaises(c.DeploymentHold):
                self.actions._postgres(self.context,self.budget)
            sql.assert_not_called()


if __name__=='__main__':unittest.main()
