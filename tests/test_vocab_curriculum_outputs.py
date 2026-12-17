"""Run the curriculum CLI in a throwaway checkout, not against published data."""

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_vocab_curriculum.py"
OUTPUTS = (
    "data/frequency/vocab_curriculum.tsv",
    "data/frequency/vocab_drills.json",
    "data/frequency/vocab_curriculum.apkg",
    "reading/vocabulary/curriculum/index.html",
)
CARD = '{"results":[{"dict":"mw","rendered_html":"fire"}]}\n'

# Transliteration and Anki packaging are not what these CLI tests exercise.
TRANSLITERATION_DOUBLE = """\
def from_slp1(key): return key
def slp1_to_devanagari(key): return key
"""
GENANKI_DOUBLE = """\
from pathlib import Path

class Model:
    def __init__(self, *args, **kwargs): pass

class Note(Model): pass

class Deck:
    def __init__(self, *args):
        self.notes = []

    def add_note(self, note):
        self.notes.append(note)

class Package:
    def __init__(self, deck):
        self.deck = deck

    def write_to_file(self, filename):
        Path(filename).write_text(str(len(self.deck.notes)), encoding="utf-8")
"""


class VocabCurriculumOutputTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        scripts = self.root / "scripts"
        scripts.mkdir(parents=True)
        shutil.copyfile(SCRIPT, scripts / SCRIPT.name)
        self.put("scripts/sanskrit_util.py", TRANSLITERATION_DOUBLE)
        self.put("scripts/genanki.py", GENANKI_DOUBLE)
        self.put("data/frequency/lemma_frequency.tsv",
                 "lemma_slp1\tcore_rank\tcoverage_pct\nagni\t1\t5.0\n")
        self.put("docs/cards/agni.json", CARD)
        for path in OUTPUTS:
            self.put(path, f"previous build: {path}\n")

    def put(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts" / SCRIPT.name), *args],
            cwd=self.root, capture_output=True, encoding="utf-8", timeout=15,
        )

    def snapshot(self):
        return {path: (self.root / path).read_bytes() for path in OUTPUTS}

    def test_zero_matches_leave_all_four_outputs_untouched(self):
        before = self.snapshot()
        self.put("wrong-cards/yoga.json", CARD)
        for cards_dir in ("missing-cards", "wrong-cards"):
            with self.subTest(cards_dir=cards_dir):
                run = self.cli("--cards-dir", cards_dir)
                self.assertEqual(self.snapshot(), before)
                self.assertEqual(run.returncode, 2, run.stderr)
                self.assertIn("no matching dictionary cards", run.stderr)

    def test_matching_card_still_builds_all_four_outputs(self):
        run = self.cli()
        self.assertEqual(run.returncode, 0, run.stderr)
        files = self.snapshot()
        tsv, drills, deck, page = (files[path] for path in OUTPUTS)
        rows = list(csv.DictReader(tsv.decode("utf-8").splitlines(), delimiter="\t"))
        self.assertEqual([row["lemma_slp1"] for row in rows], ["agni"])
        items = json.loads(drills)["items"]
        self.assertEqual([item["type"] for item in items], ["recognition", "recall"])
        self.assertEqual(deck, b"1")
        self.assertIn(b"1 corpus-attested core-vocabulary lemmas", page)
