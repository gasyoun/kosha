"""Run the corpus sweep with isolated inputs and outputs, including no input."""

import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
GOLD_FIXTURE = (
    "# text = rāmaṃ paśyati\n"
    "1\trāmaṃ\t_\t_\t_\t_\t2\tobj\t_\tUnsandhied=rāmam\n"
    "2\tpaśyati\t_\t_\t_\t_\t0\troot\t_\tUnsandhied=paśyati\n"
)
CLI = """\
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
import build_corpus_sandhi as builder

builder.DCS = Path(sys.argv[1])
builder.main()
"""


class CorpusSandhiOutputTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("build_corpus_sandhi.py", "dcs_sandhi_induce.py"):
            shutil.copyfile(SCRIPTS / name, scripts / name)
        self.dcs = self.root / "dcs-conllu" / "files"
        self.out = self.root / "data" / "sandhi"
        self.merged = self.out / "corpus_sandhi.tsv"
        self.per_text = self.out / "hitopadesa_sandhi.tsv"

    def cli(self):
        return subprocess.run(
            [sys.executable, "-B", "-c", CLI, str(self.dcs)],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )

    def test_missing_corpus_creates_no_outputs(self):
        result = self.cli()
        self.assertFalse(self.out.exists())
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no matching DCS corpus files", result.stderr)

    def test_unmatched_corpus_preserves_existing_outputs(self):
        text_dir = self.dcs / "Hitopadeśa"
        text_dir.mkdir(parents=True)
        (text_dir / "notes.txt").write_text("Not a corpus file.\n", encoding="utf-8")
        self.out.mkdir(parents=True)
        before = {self.merged: b"published merged rows\n",
                  self.per_text: b"published per-text rows\n"}
        for path, content in before.items():
            path.write_bytes(content)

        result = self.cli()
        self.assertEqual({p: p.read_bytes() for p in self.out.iterdir()}, before)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("no matching DCS corpus files", result.stderr)

    def test_one_available_text_still_writes_both_tables(self):
        text_dir = self.dcs / "Hitopadeśa"
        text_dir.mkdir(parents=True)
        (text_dir / "sample.conllu").write_text(GOLD_FIXTURE, encoding="utf-8")

        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        with self.per_text.open(encoding="utf-8", newline="") as file:
            per_text = list(csv.DictReader(file, delimiter="\t"))
        with self.merged.open(encoding="utf-8", newline="") as file:
            merged = list(csv.DictReader(file, delimiter="\t"))
        self.assertEqual([(r["rule"], r["count"]) for r in per_text], [("m p → ṃ p", "1")])
        self.assertEqual([(r["rule"], r["global_count"], r["n_texts"]) for r in merged],
                         [("m p → ṃ p", "1", "1")])
