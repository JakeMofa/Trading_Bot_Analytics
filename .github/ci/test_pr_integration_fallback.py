"""Run the workflow's actual shell gates against disposable Git refs and a local gh fixture."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOW = Path('.github/workflows/pr-integration.yml').read_text()
COMPARE = textwrap.dedent(WORKFLOW.split('        run: |\n', 1)[1].split('\n  integration:', 1)[0])
VERIFIED = textwrap.dedent(WORKFLOW.split('Require successful integration or exact branch push\n        run: |\n', 1)[1])


class IntegrationReuseTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.env = {**os.environ, 'PATH': str(self.work) + os.pathsep + os.environ['PATH'],
                    'GITHUB_REPOSITORY': 'owner/repo', 'BRANCH': 'codex/change',
                    'PUSH_COVERED': 'true', 'GITHUB_OUTPUT': str(self.work / 'outputs')}
        self.git('init', '-q')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.git('commit', '--allow-empty', '-qm', 'source')
        self.env['HEAD_SHA'] = self.git('rev-parse', 'HEAD')
        self.git('commit', '--allow-empty', '-qm', 'same merge tree')
        fake = self.work / 'gh'
        fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" >> gh-args\n'
                        'cat response\nexit "${GH_EXIT:-0}"\n')
        fake.chmod(0o700)
        self.row = dict(id=14, path='.github/workflows/python-tests.yml', event='push',
                        repository={'full_name': 'owner/repo'}, head_repository={'full_name': 'owner/repo'},
                        head_sha=self.env['HEAD_SHA'], head_branch='codex/change', status='completed', conclusion='success')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.work, text=True).strip()

    def invoke(self, script, **env):
        return subprocess.run(['bash', '-euo', 'pipefail', '-c', script], cwd=self.work,
                              env=self.env | env, text=True, capture_output=True, timeout=5)

    def compare(self, rows, *, raw=None, **env):
        (self.work / 'response').write_text(json.dumps({'workflow_runs': rows}) if raw is None else raw)
        Path(self.env['GITHUB_OUTPUT']).unlink(missing_ok=True)
        result = self.invoke(COMPARE, **env)
        self.assertEqual(result.returncode, 0, result.stderr)
        return Path(self.env['GITHUB_OUTPUT']).read_text().strip()

    def test_only_a_visible_matching_push_can_use_unchanged_tree(self):
        for state in [{}, {'conclusion':'failure'}, {'status':'in_progress','conclusion':None}]:
            with self.subTest(state=state):
                self.assertEqual(self.compare([self.row | state]), 'required=false')
        args=(self.work / 'gh-args').read_text()
        for expected in ['repos/owner/repo/actions/workflows/python-tests.yml/runs',
                         'event=push', 'branch=codex/change', 'head_sha='+self.env['HEAD_SHA']]:
            self.assertIn(expected, args)

    def test_empty_error_and_invalid_list_require_full_integration(self):
        self.assertEqual(self.compare([]), 'required=true')
        self.assertEqual(self.compare([self.row], GH_EXIT='1'), 'required=true')
        self.assertEqual(self.compare([], raw='{'), 'required=true')
        for change in [{'id':'14'}, {'head_sha':'other'}, {'head_branch':'main'}, {'event':'pull_request'},
                       {'path':'.github/workflows/other.yml'}, {'repository':{'full_name':'other/repo'}},
                       {'head_repository':{'full_name':'fork/repo'}}, {'status':'escaped'},
                       {'status':'in_progress'}, {'conclusion':None}, {'conclusion':'unknown'}]:
            with self.subTest(change=change):
                self.assertEqual(self.compare([self.row | change]), 'required=true')

    def test_other_trees_and_uncovered_sources_skip_verification_lookup(self):
        self.assertEqual(self.compare([self.row], PUSH_COVERED='false'), 'required=true')
        (self.work / 'changed').write_text('merge-only file')
        self.git('add', 'changed')
        self.git('commit', '-qm', 'different tree')
        self.assertEqual(self.compare([self.row]), 'required=true')
        self.assertFalse((self.work / 'gh-args').exists())

    def test_required_gate_accepts_only_a_successful_integration(self):
        for result in ['success','failure','cancelled','skipped','']:
            with self.subTest(result=result):
                gate=self.invoke(VERIFIED, COMPARED='success', REQUIRED='true', INTEGRATION=result)
                self.assertEqual(gate.returncode == 0, result == 'success')
        self.assertNotEqual(self.invoke(VERIFIED, COMPARED='failure', REQUIRED='true', INTEGRATION='success').returncode, 0)
        self.assertFalse((self.work / 'gh-args').exists())

    def test_visible_failure_is_still_rejected_by_the_existing_gate(self):
        (self.work / 'response').write_text('completed\tfailure\n')
        self.assertNotEqual(self.invoke(VERIFIED, COMPARED='success', REQUIRED='false', INTEGRATION='skipped',
                                        SHA=self.env['HEAD_SHA']).returncode,0)
