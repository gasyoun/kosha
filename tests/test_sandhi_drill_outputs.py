"""Run the drill CLI in temporary copies; never touch published artifacts."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(os.environ.get("DRILL_BUILDER_UNDER_TEST", ROOT / "scripts/build_sandhi_drills.py"))
CORPUS = "data/sandhi/corpus_sandhi.tsv"
CURRICULUM = "data/sandhi/sandhi_curriculum.tsv"
JSON_OUT = "data/sandhi/sandhi_drills.json"
OUTPUTS = (
    JSON_OUT,
    "data/sandhi/sandhi_drills.tsv",
    "data/sandhi/sandhi_drills.apkg",
    "reading/sandhi/drills/index.html",
)
BASE_CORPUS = "rule\texamples\tglobal_count\n" + "a a → ā\tcanonical example\t4\n"
ALT_CORPUS = BASE_CORPUS.replace("canonical", "preview")
BASE_CURRICULUM = "rule\tcategory\tlesson\tcount\n" + "a a → ā\tvowel coalescence\t1\t4\n"

# Only the package writer is doubled. The CLI, data reads, drill generation,
# JSON/TSV writers and HTML generation are real.
GENANKI_DOUBLE = """
from pathlib import Path
class Model:
    def __init__(self, *args, **kwargs): pass
class Note(Model): pass
class Deck(Model):
    def add_note(self, note): pass
class Package(Model):
    def write_to_file(self, filename): Path(filename).write_bytes(b'fixture deck')
"""


class SandhiDrillOutputTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "scripts").mkdir()
        shutil.copyfile(SCRIPT, self.root / "scripts/build_sandhi_drills.py")
        self.put("scripts/genanki.py", GENANKI_DOUBLE)
        self.put(CORPUS, BASE_CORPUS)
        self.put(CURRICULUM, BASE_CURRICULUM)
        self.put("sample_corpus.tsv", ALT_CORPUS)
        self.put("sample_curriculum.tsv", BASE_CURRICULUM.replace("\t4\n", "\t2\n"))
        for path in OUTPUTS:
            self.put(path, f"published placeholder for {path}\n")
        self.published = self.snapshot(self.root)

    def put(self, rel, content):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "scripts/build_sandhi_drills.py", *args],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )

    @staticmethod
    def snapshot(root):
        return {p: (root / p).read_bytes() for p in OUTPUTS}

    def test_default_run_still_writes_the_original_paths(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        files = self.snapshot(self.root)
        self.assertNotEqual(files, self.published)
        data = json.loads(files[JSON_OUT])
        self.assertEqual(len(data["items"]), 3)
        self.assertTrue(data["source"]["corpus"].startswith(CORPUS + " "))
        self.assertIn(b"canonical example", files[OUTPUTS[1]])
        self.assertEqual(files[OUTPUTS[2]], b"fixture deck")

    def test_custom_run_requires_separate_output_before_any_write(self):
        options = [
            ("--corpus", "sample_corpus.tsv"),
            ("--curriculum", "sample_curriculum.tsv"),
            ("--max-lesson", "2"),
            ("--seed", "7"),
        ]
        for flag in options:
            for root in ((), ("--out-root", ".")):
                with self.subTest(option=flag, root=root):
                    result = self.cli(*flag, *root)
                    actual = self.snapshot(self.root)
                    changed = [p for p in OUTPUTS if actual[p] != self.published[p]]
                    self.assertEqual(changed, [])
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn("separate --out-root", result.stderr)

    def test_preview_routes_every_artifact_away_from_original_paths(self):
        result = self.cli("--corpus", "sample_corpus.tsv", "--curriculum",
                          "sample_curriculum.tsv", "--out-root", "scratch")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.snapshot(self.root), self.published)
        files = self.snapshot(self.root / "scratch")
        data = json.loads(files[JSON_OUT])
        self.assertEqual(data["source"]["corpus"], "sample_corpus.tsv")
        self.assertEqual(data["source"]["curriculum"], "sample_curriculum.tsv")
        self.assertEqual(data["items"][0]["context"], "preview example")
        self.assertIn(b"preview example", files[OUTPUTS[1]])
        self.assertIn(b"preview example", files[OUTPUTS[3]])
        self.assertEqual(files[OUTPUTS[2]], b"fixture deck")

    def test_empty_curriculum_preserves_previous_build(self):
        self.put(CURRICULUM, BASE_CURRICULUM.splitlines()[0] + "\n")
        result = self.cli()
        self.assertEqual(self.snapshot(self.root), self.published)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("no drills", result.stderr)
