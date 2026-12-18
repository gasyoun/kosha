"""CLI guard for the two metre output destinations."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_reading_pack_metre.py"


class MetreOutputPathTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.script = self.root / "scripts" / SCRIPT.name
        self.script.parent.mkdir()
        shutil.copyfile(SCRIPT, self.script)
        self.put("scripts/vidyut/__init__.py", "")
        self.put(
            "scripts/vidyut/chandas.py",
            "from types import SimpleNamespace\n"
            "class Chandas:\n"
            "    def __init__(self, path): pass\n"
            "    def classify(self, text):\n"
            "        return SimpleNamespace(padya=None, aksharas=[[text]])\n",
        )
        self.put(
            "scripts/vidyut/lipi.py",
            "class Scheme:\n"
            "    Iast = 'iast'\n"
            "    Slp1 = 'slp1'\n"
            "def transliterate(text, source, target): return text\n",
        )
        self.put("data/vidyut/chandas/meters.tsv", "unused fixture\n")
        self.put("reading/data/fixture.json", '{"slug":"fixture","sentences":[{"text":"atha"}]}')
        self.detail = self.put("data/metre/reading_pack_metre.tsv", "previous detail\n")
        self.coverage = self.detail.with_name("metre_coverage.tsv")

    def put(self, relative_path, text):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def cli(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.script)],
            cwd=self.root,
            capture_output=True,
            encoding="utf-8",
            timeout=15,
        )

    def test_non_file_coverage_path_leaves_detail_unchanged(self):
        self.coverage.mkdir()
        before = self.detail.read_bytes()
        result = self.cli()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.detail.read_bytes(), before)
        self.assertTrue(self.coverage.is_dir())
        self.assertIn("metre output is not a regular file", result.stderr)

    def test_valid_file_paths_allow_rebuild(self):
        self.coverage.write_text("previous coverage\n", encoding="utf-8")
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("fixture\t", self.detail.read_text(encoding="utf-8"))
        self.assertIn("fixture\t1\t", self.coverage.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
