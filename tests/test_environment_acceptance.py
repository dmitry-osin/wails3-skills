"""Regressions for W3-053 through W3-062 without real network or GUI access."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from acceptance import Acceptance, Blocked, check_version, cli_matches, clean_env, final_code, MODULE
from verify_examples import check_node_version, frontend_command, frontend_versions


class EnvironmentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.runner = Acceptance(Path(temp.name) / 'report.txt', SimpleNamespace(gcc_bin=None, no_bootstrap=False))
        self.runner.log = lambda message: None
        self.runner.tsc = Path(temp.name) / 'frontend-tools/node_modules/typescript/bin/tsc'

    def test_user_node_version(self):
        with patch('verify_examples.tool_output', side_effect=['v26.14.0', 'Version 5.8.3']):
            frontend_versions(self.runner.versions)

    def test_node_minimum(self):
        self.assertEqual(check_version('v22.0.0', 'v', (22, 0, 0)), '22.0.0')

    def test_ci_pin_does_not_raise_node_minimum(self):
        check_node_version('v22.16.0', dict(self.runner.versions, node_ci='24'))

    def test_old_node(self):
        with self.assertRaises(ValueError):
            check_node_version('v21.9.9', self.runner.versions)

    def test_prerelease_node(self):
        with self.assertRaises(Blocked):
            check_version('v26.14.0-rc.1', 'v', (22, 0, 0))

    def test_local_typescript_command(self):
        self.assertEqual(frontend_command(['tsc', '--version'], {'WAILS_SKILL_TSC_JS': 'path with spaces/tsc'}),
                         ['node', 'path with spaces/tsc', '--version'])

    def test_caller_env_unchanged(self):
        original = {'CGO_ENABLED': '1', 'CC': 'custom', 'WAILS_MCP': '1', 'PATH': 'old', 'GOBIN': 'global'}
        clean = clean_env(original)
        clean['PATH'] = 'local'
        self.assertEqual(original['CGO_ENABLED'], '1')
        self.assertEqual(original['PATH'], 'old')
        self.assertEqual(clean['CGO_ENABLED'], '0')
        self.assertNotIn('WAILS_MCP', clean)

    def test_failure_does_not_stop_independent_stage(self):
        def failure():
            raise subprocess.CalledProcessError(1, ['tool'])
        self.runner.stage('missing', lambda: self._blocked())
        self.runner.stage('failed', failure)
        self.runner.stage('dependent', lambda: self.fail('dependent executed'), ('missing',))
        self.runner.stage('independent', lambda: None)
        self.assertEqual(self.runner.status, {'missing': 'BLOCKED', 'failed': 'FAIL', 'dependent': 'BLOCKED', 'independent': 'PASS'})

    @staticmethod
    def _blocked():
        raise Blocked('missing tool')

    def test_timeout_blocks(self):
        def timed_out():
            raise subprocess.TimeoutExpired(['tool'], 1)
        self.runner.stage('timeout', timed_out)
        self.assertEqual(self.runner.status['timeout'], 'BLOCKED')

    def test_provisional_exit(self):
        self.assertEqual(final_code({}), 1)
        self.assertEqual(final_code({'a': 'PASS'}, True), 2)
        self.assertEqual(final_code({'a': 'PASS'}, False), 0)
        self.assertEqual(final_code({'a': 'BLOCKED'}, True), 1)
        self.assertEqual(final_code({'a': 'SKIPPED'}, False), 1)

    def test_cli_build_identity(self):
        good = f'path\t{MODULE}/cmd/wails3\nmod\t{MODULE}\tv3.1.0\th1:example'
        self.assertTrue(cli_matches(good, 'v3.1.0'))
        self.assertFalse(cli_matches(good.replace('v3.1.0', 'v3.0.0'), 'v3.1.0'))
        self.assertFalse(cli_matches(good.replace('v3.1.0', 'v3.1.0-beta.1'), 'v3.1.0'))
        self.assertFalse(cli_matches(good + '\n=> ../local', 'v3.1.0'))

    def test_race_env_is_temporary(self):
        with patch.object(self.runner, 'command') as command:
            self.runner.pure_go(['test', '-race'], race=True)
            self.runner.pure_go(['test'])
        first, second = [call.kwargs['env'] for call in command.call_args_list]
        self.assertEqual(first['CGO_ENABLED'], '1')
        self.assertEqual(first['CC'], 'gcc')
        self.assertEqual(second['CGO_ENABLED'], '0')
        self.assertEqual(self.runner.env['CGO_ENABLED'], '0')

    def test_gcc_wrong_target(self):
        with patch.object(self.runner, 'require', return_value='gcc'), patch.object(self.runner, 'command', side_effect=[None, 'i686-w64-mingw32', 'libsynchronization.a']):
            with self.assertRaises(Blocked):
                self.runner.gcc()

    def test_gcc_missing_library(self):
        with patch.object(self.runner, 'require', return_value='gcc'), patch.object(self.runner, 'command', side_effect=[None, 'x86_64-w64-mingw32', 'missing-library.a']):
            with self.assertRaises(Blocked):
                self.runner.gcc()

    def test_gcc_existing_library(self):
        with tempfile.TemporaryDirectory() as folder:
            library = Path(folder) / 'libsynchronization.a'
            library.touch()
            with patch.object(self.runner, 'require', return_value='gcc'), patch.object(self.runner, 'command', side_effect=[None, 'x86_64-w64-mingw32', str(library)]):
                self.runner.gcc()

    def test_typescript_local_pin(self):
        with patch.object(self.runner, 'npm') as npm, patch.object(self.runner, 'command', return_value='Version 5.8.3'):
            self.runner.typescript()
        args = npm.call_args.args[0]
        self.assertEqual(args[0], 'ci')
        self.assertIn('5.8.3', (self.runner.tsc.parents[3] / 'package-lock.json').read_text())
        self.assertNotIn('--global', args)
        self.assertEqual(self.runner.env['WAILS_SKILL_TSC_JS'], str(self.runner.tsc))

    def test_typescript_wrong_version(self):
        with patch.object(self.runner, 'npm'), patch.object(self.runner, 'command', return_value='Version 5.8.4'):
            with self.assertRaises(ValueError):
                self.runner.typescript()
        self.assertNotIn('WAILS_SKILL_TSC_JS', self.runner.env)

    def test_matching_cli_not_reinstalled(self):
        info = f'path {MODULE}/cmd/wails3\nmod {MODULE} v3.1.0 h1:example'
        with patch.object(self.runner, 'locate', return_value='wails3.exe'), patch.object(self.runner, 'command', return_value=info) as command:
            self.runner.wails()
        self.assertEqual(command.call_count, 1)

    def test_mismatch_cli_isolated(self):
        info = f'path {MODULE}/cmd/wails3\nmod {MODULE} v3.1.0 h1:example'
        with tempfile.TemporaryDirectory() as directory:
            self.runner.tools = Path(directory)
            with patch.object(self.runner, 'locate', return_value='wails3.exe'), patch.object(self.runner, 'command', side_effect=[info.replace('v3.1.0', 'v3.0.0'), None, info]) as command:
                self.runner.wails()
            install = command.call_args_list[1]
            self.assertEqual(install.kwargs['env']['GOBIN'], str(Path(directory) / 'wails'))
            self.assertTrue(self.runner.env['PATH'].startswith(str(Path(directory) / 'wails') + os.pathsep))

    def test_no_bootstrap_blocks_missing_locks(self):
        self.runner.options.no_bootstrap = True
        with tempfile.TemporaryDirectory() as directory, patch('acceptance.PROJECT', Path(directory)):
            (Path(directory) / 'go.mod').write_text(f'module example.com/test\ngo 1.26.0\nrequire {MODULE} v3.1.0\n')
            with self.assertRaises(Blocked):
                self.runner.go_locks()

    def test_example_does_not_depend_on_python_venv(self):
        with patch.object(self.runner, 'command') as command:
            self.runner.example('--native-only')
        self.assertEqual(command.call_args.args[0][0], sys.executable)

    def test_group_failure_preserves_other_checks(self):
        methods = ('inventory', 'hashes', 'python_version', 'go_version', 'node_version',
                   'npm_version', 'gcc', 'python_deps', 'python_regressions', 'typescript', 'pure_go', 'wails',
                   'go_locks', 'native_build', 'scanner', 'go_scan', 'python_scanner', 'npm',
                   'freeze', 'command', 'require')
        from contextlib import ExitStack
        with ExitStack() as stack:
            for name in methods:
                stack.enter_context(patch.object(self.runner, name))
            self.runner.node_version.side_effect = Blocked('node missing')
            self.runner.gcc.side_effect = Blocked('gcc missing')
            self.assertEqual(self.runner.run(), 1)
            self.runner.node_version.side_effect = None
            self.runner.gcc.side_effect = None
            self.runner.python_deps.side_effect = Blocked('Python wheel unavailable')
            self.assertEqual(self.runner.run(), 1)
            self.assertEqual(self.runner.status['Python regressions'], 'BLOCKED')
            self.assertEqual(self.runner.status['Native debug/production build'], 'PASS')
            self.assertEqual(self.runner.status['Go race detector'], 'PASS')
        # Re-run the first failure scenario on an isolated status map.
        self.runner.status = {}
        with ExitStack() as stack:
            for name in methods:
                stack.enter_context(patch.object(self.runner, name))
            self.runner.node_version.side_effect = Blocked('node missing')
            self.runner.gcc.side_effect = Blocked('gcc missing')
            self.assertEqual(self.runner.run(), 1)
        self.assertEqual(self.runner.status['Local TypeScript'], 'BLOCKED')
        self.assertEqual(self.runner.status['Go race detector'], 'BLOCKED')
        self.assertEqual(self.runner.status['Native debug/production build'], 'BLOCKED')
        self.assertEqual(self.runner.status['Independent Go tests'], 'PASS')
        self.assertEqual(self.runner.status['Python regressions'], 'PASS')
        self.assertEqual(self.runner.status['Go production vulnerability scan'], 'PASS')

    def test_freeze_detects_npm_change(self):
        self.runner.npm_lock = b'original'
        with tempfile.TemporaryDirectory() as directory, patch('acceptance.FRONTEND', Path(directory)):
            (Path(directory) / 'package-lock.json').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                self.runner.freeze()


if __name__ == '__main__':
    unittest.main()
