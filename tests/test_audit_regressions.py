"""Regression tests for findings W3-033 through W3-044."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_skill import ROOT, validate
from manifests import load_versions, load_registry
from verify_versions import inspect_cli
from upstream_snapshot import inventory
from verify_examples import lock_snapshot, check_configuration, go_env
from check_links import collect


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = json.loads((ROOT / 'versions.json').read_text())

    def write(self, data):
        (self.root / 'versions.json').write_text(json.dumps(data))

    def test_missing_go_min(self):
        self.data.pop('go_min'); self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_missing_go_ci(self):
        self.data.pop('go_ci'); self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_invalid_typescript(self):
        self.data['typescript_ci'] = 'invalid'; self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_contradictory_go(self):
        self.data['go_min'] = '99.0.0'; self.data['go_ci'] = '1.1.0'; self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_unknown_field(self):
        self.data['extra'] = 'value'; self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_bad_date(self):
        self.data['reviewed'] = '2026-02-31'; self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_prerelease(self):
        self.data['wails'] = 'v3.1.0-beta.1'; self.write(self.data)
        with self.assertRaises(ValueError): load_versions(self.root)

    def test_duplicate_keys(self):
        (self.root / 'versions.json').write_text('{"skill":"1.0.0","skill":"1.2.0"}')
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'): load_versions(self.root)


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / ROOT.name
        (self.root / 'docs').mkdir(parents=True)
        for name in ('versions.json', 'SKILL.md', 'LICENSE'):
            shutil.copyfile(ROOT / name, self.root / name)
        self.path = self.root / 'docs/api-registry.json'
        self.data = json.loads((ROOT / 'docs/api-registry.json').read_text())

    def assert_rejected(self):
        self.path.write_text(json.dumps(self.data))
        with self.assertRaises(ValueError): load_registry(self.root, 'v3.1.0')

    def test_invalid_json_reaches_main_validator(self):
        self.path.write_text('not json')
        self.assertTrue(any('Invalid API registry' in e for e in validate(self.root)))

    def test_duplicate_api(self):
        self.data['entries'].append(self.data['entries'][0]); self.assert_rejected()

    def test_wrong_baseline(self):
        self.data['baseline'] = 'v3.0.0'; self.assert_rejected()

    def test_false_evidence(self):
        self.data['entries'][0]['evidence'] = 'compiled'; self.assert_rejected()

    def test_unpinned_source(self):
        self.data['entries'][0]['source'] = 'https://pkg.go.dev/github.com/wailsapp/wails/v3/pkg/application'; self.assert_rejected()

    def test_valid(self):
        self.path.write_text(json.dumps(self.data)); self.assertEqual(load_registry(self.root, 'v3.1.0'), self.data)


class CliTests(unittest.TestCase):
    def inspect(self, output):
        with patch('verify_versions.shutil.which', return_value='/tmp/wails3'), patch('verify_versions.execute', return_value=output):
            return inspect_cli(ROOT, {'wails':'v3.1.0', 'runtime':'3.1.0'})

    def test_stable_module(self):
        self.assertEqual(self.inspect('wails3: go1.26.10\n\tpath\tgithub.com/wailsapp/wails/v3/cmd/wails3\n\tmod\tgithub.com/wailsapp/wails/v3\tv3.1.0\th1:example'), [])

    def test_beta_cannot_hide_behind_runtime(self):
        self.assertTrue(self.inspect('wails3: go1.26.10\n\tpath\tgithub.com/wailsapp/wails/v3/cmd/wails3\n\tmod\tgithub.com/wailsapp/wails/v3\tv3.1.0-beta.1\n\tdep\truntime\tv3.1.0'))

    def test_text_only_rejected(self):
        self.assertTrue(self.inspect('Wails v3.1.0-beta.1 (runtime 3.1.0)'))

    def test_replacement_rejected(self):
        self.assertTrue(self.inspect('wails3: go1.26.10\n\tpath\tgithub.com/wailsapp/wails/v3/cmd/wails3\n\tmod\tgithub.com/wailsapp/wails/v3\tv3.1.0\n\t=>\t/tmp/local'))

    def test_wrong_command_rejected(self):
        self.assertTrue(self.inspect('x: go1.26.10\n\tpath\tgithub.com/example/fake\n\tmod\tgithub.com/wailsapp/wails/v3\tv3.1.0'))


@unittest.skipUnless(shutil.which('git'), 'Git not installed')
class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('remote', 'add', 'origin', 'https://github.com/spf13/go-skills.git')
        (self.root / 'LICENSE').write_text('MIT')
        self.commit()

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args], stderr=subprocess.STDOUT)

    def commit(self):
        self.git('add', '.'); self.git('-c','user.name=Test','-c','user.email=test@example.com','commit','-qm','fixture')

    def skill(self):
        (self.root / 'wails').mkdir()
        (self.root / 'wails/SKILL.md').write_text('test skill')
        (self.root / 'wails/reference.md').write_text('reference')
        self.commit()

    def test_license_only_fails(self):
        with self.assertRaises(ValueError): inventory(self.root, 'spf13')

    def test_wrong_origin_fails(self):
        self.skill(); self.git('remote','set-url','origin','https://github.com/other/go-skills')
        with self.assertRaises(ValueError): inventory(self.root, 'spf13')

    def test_immutable_commit_tree(self):
        self.skill(); snapshot = inventory(self.root, 'spf13')
        (self.root / 'wails/SKILL.md').write_text('uncommitted edit')
        self.assertEqual(inventory(self.root,'spf13',snapshot['commit']), snapshot)
        self.assertEqual({f['path'] for f in snapshot['files']}, {'LICENSE','wails/SKILL.md','wails/reference.md'})

    def test_symlink_rejected(self):
        self.skill()
        try: (self.root/'wails/link').symlink_to('SKILL.md')
        except OSError: self.skipTest('symlinks unavailable')
        self.commit()
        with self.assertRaises(ValueError): inventory(self.root,'spf13')


class BuildAndLinkTests(unittest.TestCase):
    def test_missing_lock_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory); (p/'go.mod').write_text('module example.com/test')
            with self.assertRaisesRegex(ValueError, 'go.sum'): lock_snapshot(p)

    def test_lock_mutation_detectable(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory); (p/'go.mod').write_text('module example.com/test'); (p/'go.sum').write_text('sum')
            (p/'frontend').mkdir(); (p/'frontend/package-lock.json').write_text('{}')
            before = lock_snapshot(p); (p/'go.sum').write_text('new sum')
            self.assertNotEqual(before, lock_snapshot(p))

    def test_production_flags_consistent(self):
        with patch('verify_examples.assets'), patch('verify_examples.run') as run:
            check_configuration('production', go_env())
        commands = [c.args[0] for c in run.call_args_list]
        self.assertIn('-f=-tags=production', commands[0])
        self.assertIn(['go','vet','-tags','production','./...'],commands)
        self.assertIn(['go','test','-tags','production','./...'],commands)
        self.assertEqual(go_env()['GOFLAGS'],'-mod=readonly')

    def test_debug_flags_consistent(self):
        with patch('verify_examples.assets'), patch('verify_examples.run') as run:
            check_configuration('', go_env())
        commands = [c.args[0] for c in run.call_args_list]
        self.assertFalse(any('-tags' in cmd for cmd in commands))
        self.assertIn(['go','test','./...'],commands)

    def test_all_source_types(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory); (p/'docs').mkdir()
            (p/'README.md').write_text('Plain https://example.com/plain. [Link](https://example.com/link)')
            (p/'docs/api-registry.json').write_text(json.dumps({'entries':[{'source':'https://example.com/json#api'}]}))
            self.assertEqual(set(collect(p)),{'https://example.com/plain','https://example.com/link','https://example.com/json'})


if __name__ == '__main__': unittest.main()
