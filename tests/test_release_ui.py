"""Protect the example's explicit light theme and shipped seed assets."""
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_examples

FRONTEND = Path(__file__).resolve().parents[1] / 'examples/desktop/frontend'


class ReleaseUITests(unittest.TestCase):
    def test_explicit_light_palette(self):
        css = (FRONTEND / 'src/style.css').read_text(encoding='utf-8')
        for selector in (':root', 'body', 'input, button'):
            with self.subTest(selector=selector):
                block = re.search(re.escape(selector) + r'\s*\{([^}]+)\}', css)
                self.assertIsNotNone(block)
                self.assertIn('background-color: #ffffff;', block.group(1))
                self.assertIn('color: #000000;', block.group(1))
        self.assertIn('color-scheme: light;', css)
        self.assertNotIn('color-scheme: light dark', css)
        html = (FRONTEND / 'src/index.html').read_text(encoding='utf-8')
        self.assertIn('<meta name="color-scheme" content="light">', html)

    def test_asset_copy_preserves_light_theme(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            shutil.copytree(FRONTEND / 'src', project / 'frontend/src')
            with patch.object(verify_examples, 'PROJECT', project):
                verify_examples.assets()
            for name in ('style.css', 'index.html'):
                with self.subTest(name=name):
                    self.assertEqual((FRONTEND / 'src' / name).read_bytes(),
                                     (project / 'frontend/dist' / name).read_bytes())
