"""Exercise the metre builder's input handling in a throwaway checkout."""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_reading_pack_metre.py"
PROSE = 'window.GITA_PROSE = {"1.1": "Prose gloss for the viewer."};\n'
# Classification quality is covered separately; keep these CLI tests dependency-free.
CHANDAS = """\
from types import SimpleNamespace

class Chandas:
    def __init__(self, path): pass

    def classify(self, text):
        return SimpleNamespace(padya=None, aksharas=[[text]])
"""
LIPI = """\
class Scheme:
    Iast = "iast"
    Slp1 = "slp1"

def transliterate(text, source, target):
    return text
"""


class ReadingPackMetreOutputTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        scripts = self.root / "scripts"
        scripts.mkdir()
        self.script = scripts / SCRIPT.name
        shutil.copyfile(SCRIPT, self.script)
        self.put("scripts/vidyut/__init__.py", "")
        self.put("scripts/vidyut/chandas.py", CHANDAS)
        self.put("scripts/vidyut/lipi.py", LIPI)
        self.put("data/vidyut/chandas/meters.tsv", "not used by the classifier double\n")
        self.out = self.root / "data" / "metre"
        self.detail = self.out / "reading_pack_metre.tsv"
        self.coverage = self.out / "metre_coverage.tsv"

    def put(self, path, text):
        item = self.root / path
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text(text, encoding="utf-8")

    def cli(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.script)], cwd=self.root,
            capture_output=True, encoding="utf-8", timeout=15,
        )

    def existing_tables(self):
        self.put("data/metre/reading_pack_metre.tsv", "existing detail\n")
        self.put("data/metre/metre_coverage.tsv", "existing coverage\n")
        return self.snapshot()

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.out.iterdir()}

    def test_no_pack_files_creates_no_outputs(self):
        result = self.cli()
        self.assertFalse(self.out.exists())
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no reading-pack sentences", result.stderr)

    def test_empty_pack_preserves_existing_tables(self):
        before = self.existing_tables()
        self.put("reading/data/empty.json", '{"slug":"empty","sentences":[]}')
        result = self.cli()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no reading-pack sentences", result.stderr)

    def test_prose_sidecar_is_not_an_input_pack(self):
        self.put("reading/data/gita_prose.js", PROSE)
        result = self.cli()
        self.assertFalse(self.out.exists())
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no reading-pack sentences", result.stderr)

    def test_skips_prose_keeps_pack_formats_and_preserves_unresolved_rows(self):
        self.put("reading/data/gita_prose.js", PROSE)
        gita = {"slug": "gita-1", "sentences": [{"text": "atha", "locus": "1.1"}]}
        self.put("reading/data/gita-1.js", f'window.READING_DATA["gita-1"] = {json.dumps(gita)};\n')
        self.put("reading/data/nala-1.json",
                 json.dumps({"slug": "nala-1", "sentences": [{"text": "", "locus": "1"}]}))
        # A same-stem .js copy is not read when its .json pack is present.
        self.put("reading/data/nala-1.js", 'window.READING_DATA["nala-1"] = {};\n')
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.detail.open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file, delimiter="\t"))
        self.assertEqual([(r["pack"], r["method"], r["metre"], r["confidence"]) for r in rows],
                         [("nala-1", "unresolved", "", ""), ("gita-1", "unresolved", "", "")])
        with self.coverage.open(encoding="utf-8", newline="") as file:
            counts = list(csv.DictReader(file, delimiter="\t"))
        self.assertEqual([(r["pack"], r["sentences"], r["unresolved"]) for r in counts],
                         [("gita-1", "1", "1"), ("nala-1", "1", "1")])

    def test_malformed_real_pack_still_fails_without_writing(self):
        before = self.existing_tables()
        self.put("reading/data/valid.json", '{"slug":"valid","sentences":[{"text":"atha"}]}')
        self.put("reading/data/bad.js", 'window.READING_DATA["bad"] = {"slug":"bad"};\n')
        result = self.cli()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("KeyError: 'sentences'", result.stderr)
