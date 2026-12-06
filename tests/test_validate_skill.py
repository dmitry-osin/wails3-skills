"""Test the package validator, not Wails runtime behavior."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_skill import ROOT, frontmatter, validate, check_links, check_metadata


class SkillValidationTests(unittest.TestCase):
    def test_package(self):
        self.assertEqual(validate(ROOT), [])

    def test_missing_frontmatter(self):
        self.assertEqual(frontmatter("# No metadata"), {})

    def test_missing_skill(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(check_metadata(Path(directory)), ["Missing SKILL.md"])

    def test_bad_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "SKILL.md").write_text("---\nname: WRONG\ndescription: \n---\n", encoding="utf-8")
            self.assertIn("Invalid skill name", check_metadata(root))
            self.assertIn("Invalid description length", check_metadata(root))

    def test_missing_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[missing](references/missing.md)", encoding="utf-8")
            self.assertEqual(len(check_links(root)), 1)

    def test_external_link_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "README.md").write_text("[external](https://example.com)", encoding="utf-8")
            self.assertEqual(check_links(root), [])


if __name__ == "__main__":
    unittest.main()
