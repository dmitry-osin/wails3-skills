"""Validate the real delivery profiles, safe packaging, and release contracts."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_release import build_release, safe_source
from package_contract import delivery_files
from validate_skill import validate


class DistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.directory = Path(temporary.name)
        cls.artifacts = build_release(ROOT, cls.directory / 'out')

    def extract(self, profile, parent):
        archive = self.artifacts[0 if profile == 'full' else 1]
        with ZipFile(archive) as source:
            source.extractall(parent)
        return parent / 'wails3-stable'

    def test_exact_membership_and_content(self):
        for profile, archive in zip(('full', 'skill'), self.artifacts):
            with self.subTest(profile=profile), ZipFile(archive) as source:
                expected = sorted(f'wails3-stable/{name}' for name in delivery_files(profile))
                self.assertEqual(source.namelist(), expected)
                self.assertIsNone(source.testzip())
                for name in delivery_files(profile):
                    self.assertEqual(source.read(f'wails3-stable/{name}'), (ROOT / name).read_bytes(), name)

    def test_compact_is_strict_subset_with_same_common_bytes(self):
        full = set(delivery_files('full'))
        compact = set(delivery_files('skill'))
        self.assertTrue(compact < full)
        self.assertFalse(any(name.startswith(('.github/', 'tests/')) for name in compact))
        self.assertNotIn('scripts/acceptance.py', compact)
        self.assertIn('examples/desktop/frontend/tests/controller.test.js', compact)
        self.assertIn('scripts/verify_versions.py', compact)
        self.assertIn('docs/api-registry.json', compact)
        self.assertIn('.gitattributes', compact)

    def test_checksums_and_repeatability(self):
        expected = ''.join(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n' for path in self.artifacts[:2])
        self.assertEqual(self.artifacts[2].read_text(), expected)
        repeated = build_release(ROOT, self.directory / 'repeat')
        for original, copy in zip(self.artifacts, repeated):
            self.assertEqual(original.read_bytes(), copy.read_bytes(), original.name)

    def test_full_and_compact_cli_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for profile in ('full', 'skill'):
                root = self.extract(profile, base / profile)
                result = subprocess.run([sys.executable, str(root / 'scripts/validate_skill.py'),
                                         '--profile', profile, '--installed'], cwd=base, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(validate(root, installed=True, profile=profile), [])
                if profile == 'skill':
                    self.assertTrue(any('Missing or empty delivery file' in error for error in validate(root)))

    def test_compact_missing_required_reference_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.extract('skill', Path(directory))
            (root / 'references/bindings.md').unlink()
            self.assertTrue(any('references/bindings.md' in error for error in validate(root, profile='skill')))

    def test_compact_tools_run_from_external_project(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = self.extract('skill', base / '.agents/skills')
            for name in ('verify_versions.py', 'verify_examples.py'):
                result = subprocess.run([sys.executable, str(root / 'scripts' / name), '--help'],
                                        cwd=base, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run([sys.executable, str(root / 'scripts/verify_examples.py'), '--assets-only'],
                                    cwd=base, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            frontend = root / 'examples/desktop/frontend'
            self.assertEqual((frontend / 'dist/style.css').read_bytes(), (frontend / 'src/style.css').read_bytes())
            self.assertFalse((base / 'frontend').exists())

    def test_working_tree_extras_not_packaged(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = self.extract('full', base / 'source')
            for name in ('.git/config', '.env', '.acceptance-local/approved.json', 'release-dist/old.zip',
                         'scripts/__pycache__/secret.pyc', 'examples/desktop/bin/desktop.exe',
                         'examples/desktop/frontend/dist/bindings/secret.js', 'scripts/frontend-tools/node_modules/secret'):
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text('must not ship')
            outputs = build_release(root, base / 'out')
            for original, actual in zip(self.artifacts, outputs):
                self.assertEqual(original.read_bytes(), actual.read_bytes())

    def test_tag_mismatch_fails_before_output(self):
        output = self.directory / 'invalid-tag'
        with self.assertRaisesRegex(ValueError, 'Release tag must match'):
            build_release(ROOT, output, 'v0.0.0')
        self.assertFalse(output.exists())

    def test_missing_source_fails_without_new_archives(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = self.extract('full', base / 'source')
            (root / 'LICENSE').unlink()
            output = base / 'out'
            with self.assertRaisesRegex(ValueError, 'Missing or empty delivery file'):
                build_release(root, output)
            self.assertEqual(list(output.iterdir()), [])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            original = base / 'original'
            original.write_text('not a regular delivery path')
            try:
                (base / 'link').symlink_to(original)
            except OSError:
                self.skipTest('symlinks unavailable')
            with self.assertRaisesRegex(ValueError, 'Symlink'):
                safe_source(base, 'link')

    def test_unsafe_source_path_rejected(self):
        for name in ('../LICENSE', '/LICENSE', 'scripts\\manifests.py', 'C:/LICENSE', '.', 'scripts//manifests.py'):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'Unsafe delivery path'):
                safe_source(ROOT, name)

    def test_workflow_contract(self):
        workflow = yaml.load((ROOT / '.github/workflows/release.yml').read_text(), Loader=yaml.BaseLoader)
        self.assertEqual(workflow['on']['release']['types'], ['published'])
        self.assertIn('workflow_dispatch', workflow['on'])
        job = workflow['jobs']['package']
        self.assertEqual(job['permissions']['contents'], 'write')
        self.assertEqual(job['if'], "github.ref_type == 'tag'")
        self.assertEqual(job['steps'][0]['with']['persist-credentials'], 'false')
        commands = '\n'.join(step.get('run', '') for step in job['steps'])
        self.assertIn('scripts/run_regressions.py', commands)
        self.assertIn('scripts/build_release.py --tag', commands)
        self.assertIn('gh release upload', commands)
        self.assertNotIn('--clobber', commands)
        self.assertIn('cmp --', commands)


if __name__ == '__main__':
    unittest.main()
