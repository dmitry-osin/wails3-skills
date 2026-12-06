"""Local regressions for W3-045 through W3-052 and acceptance contracts."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_skill import ROOT, validate
from manifests import load_versions, load_registry
from package_contract import module_errors
from verify_examples import frontend_versions, build_configuration, go_env


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / ROOT.name
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns(
            '.acceptance-local', '.git', '__pycache__', 'node_modules', 'runtime-check', 'bin'))

    def assert_invalid(self, phrase):
        self.assertTrue(any(phrase in err for err in validate(self.root)), validate(self.root))

    def test_metadata_only(self):
        path = self.root / 'SKILL.md'
        path.write_text(path.read_text().split('---', 2)[0] + '---' + path.read_text().split('---', 2)[1] + '---\n')
        self.assert_invalid('Missing instruction section')

    def test_headings_only(self):
        path = self.root / 'SKILL.md'
        text = path.read_text()
        path.write_text('---' + text.split('---', 2)[1] + '---\n' + '\n'.join(line for line in text.splitlines() if line.startswith('## ')))
        self.assert_invalid('Missing instruction section')

    def test_missing_main(self):
        (self.root / 'examples/desktop/main.go').unlink()
        self.assert_invalid('Missing or empty delivery file: examples/desktop/main.go')

    def test_empty_source(self):
        (self.root / 'examples/desktop/main.go').write_text('')
        self.assert_invalid('Missing or empty delivery file: examples/desktop/main.go')

    def test_prerelease_example(self):
        path = self.root / 'examples/desktop/go.mod'
        path.write_text(path.read_text().replace('v3.1.0', 'v3.0.0-beta.1'))
        self.assert_invalid('Example go.mod Wails requirement')

    def test_block_requirement(self):
        path = self.root / 'examples/desktop/go.mod'
        path.write_text('module example.com/test\n\ngo 1.26.0\nrequire (\n github.com/wailsapp/wails/v3 v3.1.0\n)\n')
        self.assertEqual(module_errors(path, load_versions(self.root)), [])

    def test_replace(self):
        path = self.root / 'examples/desktop/go.mod'
        with path.open('a') as f:
            f.write('\nreplace github.com/wailsapp/wails/v3 => ../wails\n')
        self.assert_invalid('replacements are not allowed')

    def test_old_go_directive(self):
        path = self.root / 'examples/desktop/go.mod'
        path.write_text(path.read_text().replace('go 1.26.0', 'go 1.25.0'))
        self.assert_invalid('Go directive below baseline')

    def test_registry_truncated(self):
        path = self.root / 'docs/api-registry.json'
        data = json.loads(path.read_text()); data['entries'] = data['entries'][:1]
        path.write_text(json.dumps(data))
        self.assert_invalid('Missing required APIs')

    def test_registry_same_count_wrong_api(self):
        path = self.root / 'docs/api-registry.json'
        data = json.loads(path.read_text()); data['entries'][0]['api'] = 'UnrelatedAPI'
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'Missing required APIs'):
            load_registry(self.root, 'v3.1.0')

    def test_empty_license(self):
        (self.root / 'LICENSE').write_text('')
        self.assert_invalid('Invalid MIT license')

    def test_license_terms(self):
        path = self.root / 'LICENSE'
        path.write_text(path.read_text().replace('WITHOUT WARRANTY', 'WITH WARRANTY'))
        self.assert_invalid('Incomplete or altered MIT license terms')

    def test_future_date(self):
        path = self.root / 'versions.json'
        data = json.loads(path.read_text()); data['reviewed'] = (datetime.now(timezone.utc).date() + timedelta(days=1)).isoformat()
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'future'):
            load_versions(self.root)

    def test_local_venv_excluded_from_links(self):
        path = self.root / '.acceptance-local'; path.mkdir()
        (path / 'README.md').write_text('[package docs](not-shipped.md)')
        self.assertEqual(validate(self.root), [])


class ToolchainTests(unittest.TestCase):
    def setUp(self):
        self.versions = load_versions(ROOT)

    def test_matching_versions(self):
        with patch('verify_examples.tool_output', side_effect=['v22.16.0', 'Version 5.8.3']):
            frontend_versions(self.versions)

    def test_wrong_node(self):
        with patch('verify_examples.tool_output', side_effect=['v21.1.0', 'Version 5.8.3']):
            with self.assertRaisesRegex(ValueError, 'Node version mismatch'):
                frontend_versions(self.versions)

    def test_prerelease_node(self):
        with patch('verify_examples.tool_output', side_effect=['v22.16.0-rc.1', 'Version 5.8.3']):
            with self.assertRaisesRegex(ValueError, 'Node version mismatch'):
                frontend_versions(self.versions)

    def test_wrong_typescript(self):
        with patch('verify_examples.tool_output', side_effect=['v22.16.0', 'Version 5.8.4']):
            with self.assertRaisesRegex(ValueError, 'TypeScript version mismatch'):
                frontend_versions(self.versions)

    def test_debug_production_build_contract(self):
        with tempfile.TemporaryDirectory() as directory, patch('verify_examples.PROJECT', Path(directory)), patch('verify_examples.run') as run:
            build_configuration('', go_env()); build_configuration('production', go_env())
        debug, production = [call.args[0] for call in run.call_args_list]
        self.assertNotIn('-tags', debug)
        self.assertIn('production', production)
        self.assertTrue(any('desktop-debug' in item for item in debug))
        self.assertIn('-mod=readonly', production)

    def test_security_matrix_contract(self):
        jobs = yaml.safe_load((ROOT / '.github/workflows/security.yml').read_text())['jobs']
        self.assertEqual(set(jobs['go-scan']['strategy']['matrix']['os']), {'ubuntu-24.04', 'windows-latest', 'macos-15'})
        scan = jobs['go-scan']['steps'][-1]
        self.assertIn('govulncheck ./...', scan['run'])
        self.assertIn('govulncheck -tags production ./...', scan['run'])
        self.assertEqual(scan['env']['GOFLAGS'], '-mod=readonly')
        self.assertEqual(jobs['common']['runs-on'], 'ubuntu-24.04')


if __name__ == '__main__':
    unittest.main()
