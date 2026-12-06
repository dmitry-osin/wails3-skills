"""Regressions for actual Windows acceptance findings W3-063 through W3-072."""
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from acceptance import Acceptance, Blocked, clean_output
from lock_approval import approve, is_approved, lock_digests
from manifests import load_versions
from process_tools import batch_command, run_tool
from runtime_types import REQUIRED, declaration_command, runtime_sources
from validate_skill import ROOT, check_metadata
from verify_examples import frontend_command


class NativeArtifactTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.runner = Acceptance(self.root / 'report.txt', SimpleNamespace(
            gcc_bin=None, no_bootstrap=False, approve_go_locks=False))
        self.runner.log = lambda message: None
        self.runner.approval = self.root / 'approval.json'

    def test_source_folder_can_have_another_name(self):
        root = self.root / 'wails3_skills'
        root.mkdir()
        for name in ('LICENSE', 'versions.json', 'SKILL.md'):
            shutil.copyfile(ROOT / name, root / name)
        self.assertEqual(check_metadata(root), [])
        self.assertIn('Invalid skill name', check_metadata(root, installed=True))

    def write_locks(self):
        for name in ('go.mod', 'go.sum'):
            shutil.copyfile(ROOT / 'examples/desktop' / name, self.root / name)
        (self.root / 'frontend').mkdir(exist_ok=True)
        (self.root / 'frontend/package-lock.json').write_text('{}')

    def test_approval_persists_for_exact_hashes(self):
        self.write_locks()
        initial = lock_digests(self.root)
        self.assertFalse(is_approved(self.runner.approval, initial))
        approve(self.runner.approval, initial)
        self.assertTrue(is_approved(self.runner.approval, initial))
        (self.root / 'go.sum').write_text('changed')
        self.assertFalse(is_approved(self.runner.approval, lock_digests(self.root)))

    def test_existing_unapproved_locks_remain_provisional(self):
        self.write_locks()
        with patch('acceptance.PROJECT', self.root):
            self.runner.go_locks()
            self.assertTrue(self.runner.provisional)
            self.runner.go_locks()
            self.assertTrue(self.runner.provisional)
            self.runner.options.approve_go_locks = True
            self.runner.go_locks()
            self.assertFalse(self.runner.provisional)
            self.runner.options.approve_go_locks = False
            self.runner.go_locks()
            self.assertFalse(self.runner.provisional)
            (self.root / 'go.sum').write_text('changed')
            self.runner.go_locks()
            self.assertTrue(self.runner.provisional)

    def test_approval_cannot_bootstrap_missing_locks(self):
        self.write_locks()
        (self.root / 'go.sum').unlink()
        self.runner.options.approve_go_locks = True
        with patch('acceptance.PROJECT', self.root), patch.object(self.runner, 'example') as example:
            with self.assertRaises(Blocked):
                self.runner.go_locks()
            example.assert_not_called()

    def test_malformed_approval_fails_closed(self):
        self.runner.approval.write_text('{broken')
        self.assertFalse(is_approved(self.runner.approval, {}))

    def test_pyyaml_installs_without_optional_c_extension(self):
        with patch.object(self.runner, 'command') as cmd:
            self.runner.python_deps()
        self.assertEqual(cmd.call_args_list[1].kwargs['env']['PYYAML_FORCE_LIBYAML'], '0')
        self.assertNotIn('PYYAML_FORCE_LIBYAML', self.runner.env)

    def test_npm_wrapper_is_used_for_all_checks(self):
        path = r'C:\Program Files\nodejs\npm.cmd'
        with patch.object(self.runner, 'require', return_value=path), patch.object(self.runner, 'command') as cmd:
            self.runner.npm_version()
            self.runner.npm(['audit'])
        self.assertEqual(cmd.call_args_list[0].args[0], [path, '--version'])
        self.assertEqual(cmd.call_args_list[1].args[0], [path, 'audit'])
        self.assertEqual(frontend_command(['npm', 'ci'], self.runner.env), [path, 'ci'])

    def test_windows_batch_wrapper_quoting(self):
        path = r'C:\Program Files\nodejs\npm.cmd'
        shell = r'C:\Windows\System32\cmd.exe'
        command, options = batch_command([path, '--version'], {'COMSPEC': shell}, windows=True)
        self.assertEqual(options, {'executable': shell})
        self.assertTrue(command.endswith(' /d /s /v:off /c ""' + path + '" "--version""'))
        with self.assertRaises(ValueError):
            batch_command([path, '%PATH%'], {'COMSPEC': shell}, windows=True)

    def test_strip_ansi_osc(self):
        self.assertEqual(clean_output('\x1b[32mPASS\x1b[0m\r\n\x1b]8;;https://example.com\x07link\x1b]8;;\x1b\\'), 'PASS\nlink')

    def test_skip_counts_visible(self):
        counts = dict(ran=3, passed=2, skipped=1, failures=0, errors=0, expected_failures=0, unexpected_successes=0)
        with patch.object(self.runner, 'command', return_value='OK (skipped=1)\nPYTHON_COUNTS: '+json.dumps(counts)):
            self.runner.python_regressions()
        self.assertEqual(self.runner.python_counts, counts)

    def test_failure_counts_visible(self):
        counts = dict(ran=2, passed=1, skipped=0, failures=1, errors=0, expected_failures=0, unexpected_successes=0)
        with patch.object(self.runner, 'command', side_effect=subprocess.CalledProcessError(1, ['python'], output='PYTHON_COUNTS: '+json.dumps(counts))):
            with self.assertRaises(subprocess.CalledProcessError):
                self.runner.python_regressions()
        self.assertEqual(self.runner.python_counts, counts)

    def test_empty_test_run_rejected(self):
        with patch.object(self.runner, 'command', return_value='PYTHON_COUNTS: {"ran": 0, "passed": 0}'):
            with self.assertRaises(ValueError):
                self.runner.python_regressions()

    def test_subprocess_capture_and_timeout(self):
        self.assertEqual(run_tool([sys.executable, '-c', 'print("hello")'], cwd=self.root, capture=True).stdout.strip(), 'hello')
        with self.assertRaises(subprocess.TimeoutExpired):
            run_tool([sys.executable, '-c', 'import time; time.sleep(10)'], cwd=self.root, capture=True, timeout=.1)

    def test_typescript_lock_has_exact_version_and_integrity(self):
        lock = json.loads((ROOT / 'scripts/frontend-tools/package-lock.json').read_text())
        self.assertEqual(lock['packages']['node_modules/typescript']['version'], load_versions(ROOT)['typescript_ci'])
        self.assertTrue(lock['packages']['node_modules/typescript']['integrity'].startswith('sha512-'))


class RuntimeSourceMapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.debug = self.root / 'runtime-debug.js'

    def source_map(self, files):
        data = {'version': 3, 'sources': ['../@wailsio/runtime/src/' + name for name in files],
                'sourcesContent': list(files.values())}
        self.debug.write_text('export {};\n//# sourceMappingURL=data:application/json;base64,' + base64.b64encode(json.dumps(data).encode()).decode())

    def test_declaration_generation_uses_real_source_content(self):
        files = {name: 'export const original = 123;' for name in REQUIRED}
        self.source_map(files)
        self.assertEqual(runtime_sources(self.debug), files)
        command = declaration_command(self.root)
        self.assertIn('--emitDeclarationOnly', command)
        self.assertEqual((self.root / 'source/index.ts').read_text(), files['index.ts'])

    def test_missing_source_map_rejected(self):
        self.debug.write_text('export {};')
        with self.assertRaises(ValueError):
            runtime_sources(self.debug)

    def test_missing_required_source_rejected(self):
        self.source_map({'index.ts': 'export {};'})
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            runtime_sources(self.debug)

    def test_traversal_rejected(self):
        self.source_map({'../evil.ts': 'export {};'})
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            runtime_sources(self.debug)

    def test_strict_application_typecheck_stays_enabled(self):
        config = json.loads((ROOT / 'examples/desktop/frontend/tsconfig.json').read_text())
        self.assertTrue(config['compilerOptions']['strict'])
        self.assertTrue(config['compilerOptions']['noEmit'])
        self.assertFalse(config['compilerOptions'].get('noCheck', False))
        self.assertFalse(config['compilerOptions'].get('skipLibCheck', False))
        self.assertEqual(config['compilerOptions']['paths']['/wails/runtime.js'], ['./runtime-check/types/index.d.ts'])

    def test_generated_events_module_is_imported(self):
        app = (ROOT / 'examples/desktop/frontend/src/app.js').read_text()
        self.assertIn('./bindings/events/index.js', app)
        self.assertNotIn('@ts-ignore', app)
