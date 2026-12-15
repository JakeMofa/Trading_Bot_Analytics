"""Check all four live Compose command paths and their nested profile validation."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benchmark_pg_memory import BENCHMARK_BYTES, DEFAULT_BYTES, LARGE_BYTES
from controller import DeploymentHold
from linux_actions import LinuxActions
from live_transition import LiveTransition
import structured_probe_control as structured
import raw_archive_probe_control as raw
import trial_cloud_control as trial
from test_trial_cloud_control import ANCHOR, child_config, live_config
from test_linux_actions import configuration, IMAGE
from test_structured_probe_control import rendered as render_structured
from test_raw_archive_probe_control import rendered as render_raw

ROOT = Path(__file__).resolve().parents[3]
OVERLAY = 'runtime.benchmark-pg-1g.compose.yaml'


class LiveMemoryTests(unittest.TestCase):
    def test_compose_paths_bind_overlay_and_detect_changes_during_command(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        context = SimpleNamespace(source=ROOT, image=IMAGE, staging=Path(temp.name))
        actions = LinuxActions()
        budget = Mock()
        live = LiveTransition(actions, context, budget)
        config = ['config', '--format', 'json']
        base_files = ['compose.yaml', 'runtime.compose.yaml']
        live_files = ['runtime.live.compose.yaml']
        commands = (
            lambda: live._compose_live(config, include_reader=False),
            lambda: structured._compose(actions, context, budget, live_files, config, 5),
            lambda: raw._compose(actions, context, budget, live_files, config, 5),
            lambda: trial._compose(actions, context, budget, ANCHOR, config, reader=False),
        )
        for memory in (BENCHMARK_BYTES, DEFAULT_BYTES, LARGE_BYTES):
            for command in commands:
                with self.subTest(memory=memory, command=command.__code__.co_firstlineno):
                    profile = SimpleNamespace(memory_bytes=memory, assert_unchanged=Mock())
                    actions._pg_memory_profile = profile
                    budget.run.return_value = b'ok'
                    self.assertEqual(command(), b'ok')
                    args = budget.run.call_args.args[0]
                    files = [Path(args[i+1]).name for i, arg in enumerate(args) if arg == '-f']
                    derived = 'benchmark-pg-2p5g.compose.yaml' if memory==LARGE_BYTES else 'benchmark-pg-1g.compose.yaml'
                    expected = base_files + ([derived] if memory != DEFAULT_BYTES else []) + live_files
                    self.assertEqual(files[:len(expected)], expected)
                    self.assertEqual(files.count(derived), int(memory != DEFAULT_BYTES))
                    self.assertEqual(profile.assert_unchanged.call_count, 2)
                    profile.assert_unchanged.side_effect = [None, DeploymentHold('profile_changed')]
                    with self.assertRaisesRegex(DeploymentHold, 'profile_changed'):
                        command()

    def test_large_overlay_config_and_cross_profile_file_drift(self):
        from linux_actions import validate_config
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            context=SimpleNamespace(staging=Path(directory))
            actions=LinuxActions();profile=SimpleNamespace(memory_bytes=LARGE_BYTES)
            with patch('linux_actions.os.geteuid',return_value=Path(directory).stat().st_uid):
                overlay,=actions._memory_files(context,profile=profile)
                self.assertEqual(overlay.name,'benchmark-pg-2p5g.compose.yaml')
                self.assertEqual(overlay.read_bytes(),b'services:\n  postgres:\n    mem_limit: 2684354560\n    memswap_limit: 2684354560\n')
                overlay.write_bytes(b'services: {}')
                with self.assertRaises(DeploymentHold):actions._memory_files(context,profile=profile)
        base=configuration(ROOT)
        base['services']['postgres'].update(mem_limit=str(LARGE_BYTES),memswap_limit=LARGE_BYTES)
        validate_config(base,ROOT,IMAGE,postgres_memory_bytes=LARGE_BYTES)
        with self.assertRaises(DeploymentHold):validate_config(base,ROOT,IMAGE,postgres_memory_bytes=BENCHMARK_BYTES)
        for archive in (True,False):
            live=live_config(base);child=child_config(base,live,archive)
            trial.validate_profile(base,live,child,ROOT,IMAGE,ANCHOR,archive=archive,postgres_memory_bytes=LARGE_BYTES)

    def test_large_derived_overlay_renders_for_both_probe_profiles(self):
        with tempfile.TemporaryDirectory() as directory:
            actions=LinuxActions();context=SimpleNamespace(staging=Path(directory))
            overlay,=actions._memory_files(context,profile=SimpleNamespace(memory_bytes=LARGE_BYTES))
            for render,validate,child in (
                (render_structured,structured.validate_probe_profile,'runtime.structured-probe.compose.yaml'),
                (render_raw,raw.validate_raw_archive_profile,'runtime.raw-archive-probe.compose.yaml')):
                with self.subTest(child=child):
                    base=render(str(overlay));live=render(str(overlay),'runtime.live.compose.yaml')
                    probe=render(str(overlay),'runtime.live.compose.yaml',child)
                    validate(base,live,probe,ROOT,IMAGE,postgres_memory_bytes=LARGE_BYTES)
                    self.assertEqual(base['services']['postgres']['mem_limit'],str(LARGE_BYTES))
                    changed=deepcopy(probe);changed['services']['operator']['cpus']=0.5
                    with self.assertRaises(DeploymentHold):
                        validate(base,live,changed,ROOT,IMAGE,postgres_memory_bytes=LARGE_BYTES)

    def test_trial_children_preserve_exact_live_postgres_limits(self):
        base = configuration(ROOT)
        base['services']['postgres'].update(mem_limit=str(BENCHMARK_BYTES), memswap_limit=BENCHMARK_BYTES)
        live = live_config(base)
        for archive in (True, False):
            child = child_config(base, live, archive)
            trial.validate_profile(base, live, child, ROOT, IMAGE, ANCHOR,
                                   archive=archive, postgres_memory_bytes=BENCHMARK_BYTES)
            with self.assertRaises(DeploymentHold):
                trial.validate_profile(base, live, child, ROOT, IMAGE, ANCHOR, archive=archive)
            child['services']['postgres']['memswap_limit'] = DEFAULT_BYTES
            with self.assertRaises(DeploymentHold):
                trial.validate_profile(base, live, child, ROOT, IMAGE, ANCHOR,
                                       archive=archive, postgres_memory_bytes=BENCHMARK_BYTES)

    def test_rendered_probe_profiles_require_selected_memory_and_unchanged_children(self):
        for render, validate, child in (
            (render_structured, structured.validate_probe_profile, 'runtime.structured-probe.compose.yaml'),
            (render_raw, raw.validate_raw_archive_profile, 'runtime.raw-archive-probe.compose.yaml'),
        ):
            with self.subTest(child=child):
                base = render(OVERLAY)
                live = render(OVERLAY, 'runtime.live.compose.yaml')
                probe = render(OVERLAY, 'runtime.live.compose.yaml', child)
                validate(base, live, probe, ROOT, IMAGE, postgres_memory_bytes=BENCHMARK_BYTES)
                with self.assertRaises(DeploymentHold):
                    validate(base, live, probe, ROOT, IMAGE)
                changed = deepcopy(probe)
                changed['services']['postgres']['mem_limit'] = str(DEFAULT_BYTES)
                with self.assertRaises(DeploymentHold):
                    validate(base, live, changed, ROOT, IMAGE, postgres_memory_bytes=BENCHMARK_BYTES)
