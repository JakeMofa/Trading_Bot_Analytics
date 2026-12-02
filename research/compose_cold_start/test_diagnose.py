import importlib.util
from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
SPEC=importlib.util.spec_from_file_location('cold_diagnostic',Path(__file__).with_name('diagnose.py'))
d=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(d)
class FixtureTests(unittest.TestCase):
    def test_capture_does_not_execute_docker_and_preserves_five_seconds(self):
        with patch.object(d.subprocess,'Popen',side_effect=AssertionError('cold warmed')):
            f=d.capture_fixture()
        self.assertEqual(f['timeout'],5);self.assertEqual(f['command'][-3:],['config','--format','json'])
        self.assertIn('structured_probe',f['command'])
        self.assertIn('runtime.benchmark-pg-1g.compose.yaml',' '.join(f['command']))
    def test_cold_mode_calls_config_before_any_version_probe(self):
        order=[];fixture=d.capture_fixture()
        with tempfile.TemporaryDirectory() as tmp,patch.dict(d.os.environ,{'GITHUB_ACTIONS':'true'}),patch.object(d.sys,'platform','linux'),patch.object(d.os.path,'lexists',return_value=False),patch.object(d,'capture_fixture',return_value=fixture),patch.object(d,'version',side_effect=lambda *a:order.append('version') or {}),patch.object(d,'observed_run',side_effect=lambda *a:order.append('config') or {}):
            d.main('cold',Path(tmp)/'result.json')
        self.assertEqual(order,['config','version','config'])
if __name__=='__main__':unittest.main()
