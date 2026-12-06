"""Regressions for canonical lock bytes and native subprocess diagnostics."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import verify_examples


class CITidyTests(unittest.TestCase):
    def test_child_failure_output_and_exit_are_preserved(self):
        output = io.StringIO()
        with redirect_stdout(output), self.assertRaises(subprocess.CalledProcessError) as error:
            verify_examples.run([sys.executable, '-c',
                                 'import sys; print("tidy diff"); print("stderr details", file=sys.stderr); sys.exit(1)'])
        self.assertEqual(error.exception.returncode, 1)
        self.assertIn('tidy diff', output.getvalue())
        self.assertIn('stderr details', output.getvalue())

    def test_child_success_output_is_visible(self):
        output = io.StringIO()
        with redirect_stdout(output):
            verify_examples.run([sys.executable, '-c', 'print("test summary")'])
        self.assertIn('test summary', output.getvalue())

    def test_timeout_output_is_visible(self):
        output = io.StringIO()
        error = subprocess.TimeoutExpired(['go'], 900, output='partial output')
        with patch.object(verify_examples, 'run_tool', side_effect=error), redirect_stdout(output):
            with self.assertRaises(subprocess.TimeoutExpired):
                verify_examples.run(['go', 'mod', 'tidy', '-diff'])
        self.assertIn('partial output', output.getvalue())

    @unittest.skipUnless(shutil.which('git'), 'Git unavailable')
    def test_checkout_with_autocrlf_preserves_locks(self):
        locks = ('examples/desktop/go.mod', 'examples/desktop/go.sum',
                 'examples/desktop/frontend/package-lock.json',
                 'scripts/frontend-tools/package-lock.json')
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            def git(*args):
                subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True)
            git('init', '-q')
            git('config', 'core.autocrlf', 'true')
            shutil.copyfile(ROOT / '.gitattributes', repo / '.gitattributes')
            for name in locks:
                destination = repo / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                original = (ROOT / name).read_bytes()
                self.assertNotIn(b'\r', original)
                destination.write_bytes(original)
            git('add', '.')
            for name in locks:
                (repo / name).unlink()
            git('checkout-index', '-a', '-f')
            for name in locks:
                self.assertEqual((repo / name).read_bytes(), (ROOT / name).read_bytes(), name)


if __name__ == '__main__':
    unittest.main()
