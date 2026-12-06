"""Regression tests for malformed metadata and links."""
from pathlib import Path
import sys
import tempfile
import unittest
import yaml
import re
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_skill import ROOT, frontmatter, check_metadata, check_links
from verify_versions import stable_version, inspect_npm


class StrictValidationTests(unittest.TestCase):
    def test_bad_yaml(self):
        with self.assertRaises(yaml.YAMLError):
            frontmatter('---\nname: [bad\n---\n')

    def test_duplicate_root(self):
        with self.assertRaises(yaml.YAMLError):
            frontmatter('---\nname: a\nname: b\n---\n')

    def test_duplicate_nested(self):
        with self.assertRaises(yaml.YAMLError):
            frontmatter('---\nmetadata:\n  name: a\n  name: b\n---\n')

    def test_nonmapping(self):
        with self.assertRaises(ValueError):
            frontmatter('---\n[one, two]\n---\n')

    def check_modified(self, change):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / ROOT.name
            root.mkdir()
            for name in ['LICENSE', 'versions.json']:
                (root / name).write_bytes((ROOT / name).read_bytes())
            (root / 'SKILL.md').write_text(change((ROOT / 'SKILL.md').read_text()), encoding='utf-8')
            return check_metadata(root)

    def test_metadata_scalar(self):
        self.assertIn('Invalid or missing skill metadata', self.check_modified(lambda s: s.replace('metadata:\n', 'metadata: 123\nunused:\n')))

    def test_missing_version(self):
        self.assertIn('Invalid or missing skill metadata', self.check_modified(lambda s: re.sub(r'(?m)^  version: .+\n', '', s)))

    def test_unknown_key(self):
        self.assertIn('Unknown frontmatter fields', self.check_modified(lambda s: s.replace('metadata:\n', 'extra: test\nmetadata:\n')))

    def test_version_mismatch(self):
        self.assertIn('Metadata differs from versions.json', self.check_modified(lambda s: re.sub(r'(?m)^  version: .+$', '  version: "0.0.0"', s)))

    def test_valid_reference_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('# A title\n\n[ref][id]\n\n[id]: #a-title')
            self.assertEqual(check_links(root), [])

    def test_broken_reference_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('[ref][id]\n\n[id]: missing.md')
            self.assertEqual(len(check_links(root)), 1)

    def test_bad_anchor(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('# Title\n\n[wrong](#absent)')
            self.assertIn('Missing Markdown anchor', check_links(root)[0])

    def test_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('[wrong](../)')
            self.assertEqual(len(check_links(root)), 1)

    def test_code_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('```md\n[x](missing.md)\n```')
            self.assertEqual(check_links(root), [])

    def test_stable_version(self):
        self.assertEqual(stable_version('version v3.1.0'), 'v3.1.0')
        self.assertEqual(stable_version('go version go1.26.10 linux/amd64','go'),'go1.26.10')

    def test_prerelease_rejected(self):
        with self.assertRaises(ValueError):
            stable_version('v3.2.0-nightly.20261205')

    def test_ambiguous_rejected(self):
        with self.assertRaises(ValueError):
            stable_version('v3.1.0 v3.2.0')

    def test_npm_versions(self):
        import json
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            dep = root / 'node_modules/@wailsio/runtime'
            dep.mkdir(parents=True)
            (root / 'package.json').write_text(json.dumps({'dependencies': {'@wailsio/runtime':'3.1.0'}}))
            (root / 'package-lock.json').write_text(json.dumps({'packages': {'node_modules/@wailsio/runtime': {'version':'3.1.0'}}}))
            (dep / 'package.json').write_text(json.dumps({'version':'3.1.0'}))
            self.assertEqual(inspect_npm(root, {'runtime':'3.1.0'}), [])
            (dep / 'package.json').write_text(json.dumps({'version':'3.0.0'}))
            self.assertEqual(len(inspect_npm(root, {'runtime':'3.1.0'})), 1)
