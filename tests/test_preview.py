import os
import shutil
import tempfile
import unittest

from _load import ROOT, load

preview = load("preview")

SLOP = "# Tool\n\nA seamless \u2014 robust tool. Trusted by 10,000 developers.\n[x](missing.md)\n\n```bash\nmake\n```\nMIT license.\n"


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.md = os.path.join(self.tmp.name, "README.md")
        with open(self.md, "w", encoding="utf-8") as fh:
            fh.write(SLOP)

    def test_uses_shared_linters(self):
        scores, notes = preview.evaluate_document(SLOP, self.md)
        self.assertEqual(sorted(scores), ["G1", "G2", "G3", "G4", "G5", "G6"])
        self.assertEqual(scores["G1"], 3)   # one long dash (error)
        self.assertEqual(scores["G3"], 2)   # seamless (error) + robust (warning)
        self.assertEqual(scores["G4"], 3)   # one broken link
        self.assertEqual(scores["G5"], 2)
        self.assertTrue(any(n.startswith("G4 line 4") for n in notes))

    def test_clean_document_passes(self):
        clean = "# Tool\n\nParses TOML.\n\n```bash\nmake\n```\nMIT license.\n"
        scores, _ = preview.evaluate_document(clean, "")
        self.assertEqual(set(scores.values()), {5})

    def test_standalone_fallback(self):
        # A lone copy of preview.py, without sibling linters, still scores all gates.
        lone_dir = os.path.join(self.tmp.name, "lone")
        os.makedirs(lone_dir)
        shutil.copy(os.path.join(ROOT, "scripts", "preview.py"), lone_dir)
        import importlib.util
        spec = importlib.util.spec_from_file_location("preview_lone", os.path.join(lone_dir, "preview.py"))
        lone = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lone)
        scores, _ = lone.evaluate_document(SLOP, self.md)
        self.assertEqual(sorted(scores), ["G1", "G2", "G3", "G4", "G5", "G6"])
        self.assertLess(scores["G1"], 5)
        self.assertLess(scores["G4"], 5)


if __name__ == "__main__":
    unittest.main()
