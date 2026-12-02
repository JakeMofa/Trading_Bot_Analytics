"""The disposable native fixture must never adopt a real or non-CI host."""
import os
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from controller import DeploymentHold
import qualify_pg_memory as q


class QualificationBoundary(unittest.TestCase):
    def test_non_ci_non_root_and_marked_hosts_refuse_before_docker(self):
        with tempfile.TemporaryDirectory() as folder:
            marker=Path(folder)/'host.json'
            for ci,uid,marked in (('false',0,False),('true',1000,False),('true',0,True)):
                if marked:marker.touch()
                with self.subTest(ci=ci,uid=uid,marked=marked), \
                     patch.dict(os.environ,{'GITHUB_ACTIONS':ci}), \
                     patch.object(q.os,'geteuid',return_value=uid), \
                     patch.object(q.foundation,'MARKER',marker), \
                     patch.object(q,'LinuxActions') as actions,patch.object(q,'Budget') as budget:
                    with self.assertRaisesRegex(DeploymentHold,'isolated_memory_ci_required'):
                        q.qualify(Path(folder)/'does-not-exist')
                    actions.assert_not_called();budget.assert_not_called()


if __name__=='__main__':unittest.main()
