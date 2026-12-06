"""Guard the native acceptance contract and asset delivery for W3-073–078."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import verify_examples
from runtime_types import integration_command


class RuntimeFixTests(unittest.TestCase):
    def test_integration_compiles_only_runtime_sources(self):
        root = Path('runtime-check')
        args = integration_command(root)
        self.assertIn('--noCheck', args)
        self.assertEqual(args[-1], str(root / 'source/calls.ts'))
        self.assertIn(str(root / 'integration'), args)
        self.assertNotIn('frontend/tsconfig.json', args)

    def test_native_integration_failure_prevents_build(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / 'frontend').mkdir()
            with (patch.object(verify_examples, 'PROJECT', project),
                  patch.object(verify_examples, 'lock_snapshot', return_value={}),
                  patch.object(verify_examples, 'verify_dependencies'),
                  patch.object(verify_examples, 'declaration_command', return_value=['tsc']),
                  patch.object(verify_examples, 'integration_command', return_value=['tsc']),
                  patch.object(verify_examples, 'check_configuration') as check,
                  patch.object(verify_examples, 'build_configuration') as build,
                  patch.object(verify_examples, 'run') as run):
                def simulate(args, **kwargs):
                    if args == ['tsc']:
                        types = project / 'frontend/runtime-check/types'
                        types.mkdir(exist_ok=True)
                        (types / 'index.d.ts').write_text('export {};')
                    if args[0] == 'node':
                        raise RuntimeError('runtime regression failed')
                run.side_effect = simulate
                with self.assertRaisesRegex(RuntimeError, 'runtime regression failed'):
                    verify_examples.native_checks()
                self.assertIn(['node', '--unhandled-rejections=strict', '--test',
                               'frontend/integration/runtime.mjs'], [c.args[0] for c in run.call_args_list])
                check.assert_not_called()
                build.assert_not_called()

    def test_favicon_is_embedded_by_asset_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            import shutil
            shutil.copytree(ROOT / 'examples/desktop/frontend/src', project / 'frontend/src')
            with patch.object(verify_examples, 'PROJECT', project):
                verify_examples.assets()
            source = project / 'frontend/src/favicon.ico'
            dist = project / 'frontend/dist/favicon.ico'
            self.assertEqual(source.read_bytes(), dist.read_bytes())
            self.assertEqual(dist.read_bytes()[:4], b'\x00\x00\x01\x00')
            self.assertIn('href="favicon.ico"', (project / 'frontend/dist/index.html').read_text())


if __name__ == '__main__':
    unittest.main()
