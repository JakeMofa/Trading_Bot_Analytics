"""Exercise the workflow's actual shell paths without contacting GitHub."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest


WORKFLOW = Path('.github/workflows/ci-pp.yml').read_text()
REPORT = 'ci-evidence/preprod-ci/environment.json'


def step_script(name):
    step = WORKFLOW.split('      - name: ' + name, 1)[1].split('\n      - ', 1)[0]
    body = re.search(r'^        run: \|\n((?:          [^\n]*(?:\n|$))+)', step, re.M)
    return textwrap.dedent(body[1])


class PreprodEvidenceTests(unittest.TestCase):
    def test_checkout_failure_and_qualification_outcomes(self):
        init = step_script('Initialize qualification evidence before checkout')
        qualify = step_script('Reuse exact source CI and check preprod branch/repository bindings')
        self.assertLess(WORKFLOW.index(init.splitlines()[0]), WORKFLOW.index('uses: actions/checkout@'))
        self.assertIn('path: ${{ runner.temp }}/${{ env.PIPELINE_REPORT }}', WORKFLOW)
        self.assertIn('if-no-files-found: error', WORKFLOW)
        self.assertIn('if: always()', WORKFLOW)

        for gate, status, expected_phase in [
            ('PASS', 0, None), ('SKIPPED', 0, None), ('BLOCKED', 1, None),
            ('missing', 1, 'qualification_started'), ('missing', 0, 'qualification_started'),
            ('malformed', 1, 'qualification_started'), ('PASS', 1, 'qualification_started'),
        ]:
            with self.subTest(gate=gate, status=status), tempfile.TemporaryDirectory() as root:
                temp = Path(root) / 'runner-temp'
                workspace = Path(root) / 'workspace'
                workspace.mkdir()
                env = {**os.environ, 'RUNNER_TEMP': str(temp), 'PIPELINE_REPORT': REPORT,
                       'PATH': str(workspace) + os.pathsep + os.environ['PATH']}
                subprocess.run(['bash', '-eu', '-c', init], env=env, cwd=workspace, check=True)
                report = temp / REPORT
                self.assertEqual(json.loads(report.read_text())['phase'], 'not_started')
                self.assertEqual(json.loads(report.read_text())['gate'], 'BLOCKED')
                self.assertFalse((workspace / REPORT).exists())
                producer = workspace / 'python'
                payload = {'environment': 'preprod', 'gate': gate, 'scope': 'authoritative fixture'}
                producer.write_text('#!' + sys.executable + '\nimport os,sys\nfrom pathlib import Path\n'
                                    + ("Path(os.environ['PIPELINE_REPORT']).write_text("
                                       + repr('{' if gate == 'malformed' else json.dumps(payload)) + ')\n'
                                       if gate != 'missing' else '')
                                    + f'sys.exit({status})\n')
                producer.chmod(0o700)
                result = subprocess.run(['bash', '-eu', '-c', qualify], env=env, cwd=workspace,
                                        capture_output=True)
                output = json.loads(report.read_text())
                if expected_phase:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual((output['gate'], output['phase']), ('BLOCKED', expected_phase))
                else:
                    self.assertEqual(result.returncode, status)
                    self.assertEqual(output, payload)
