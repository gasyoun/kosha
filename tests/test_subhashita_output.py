"""Guard the tracked difficulty TSV without downloading a corpus or Vidyut data."""

import csv
import sys
from types import SimpleNamespace

import pytest

import build_subhashita_difficulty as scorer


@pytest.fixture
def scoring_files(tmp_path, monkeypatch):
    source = tmp_path / "sayings.jsonl"
    source.write_text(
        '{"num":1,"saying_id":"one","iast":"a"}\n'
        '{"num":2,"saying_id":"two","iast":"b"}\n',
        encoding="utf-8",
    )
    table = tmp_path / "difficulty.tsv"
    table.write_bytes(b"existing full table\n")
    monkeypatch.setattr(scorer, "SPRUECHE", source)
    monkeypatch.setattr(scorer, "OUT_TSV", table)
    monkeypatch.setattr(scorer, "load_weights", lambda: (0.5, 0.5))
    monkeypatch.setattr(scorer, "load_ranks", lambda: ({}, {}, 2))
    monkeypatch.setattr(scorer, "load_w1b", set)
    monkeypatch.setattr(scorer, "Segmenter", object)
    monkeypatch.setattr(scorer, "score_saying", lambda *a: (1, 0, 1, 1, 0, 0, "a"))
    monkeypatch.setattr(scorer, "classify_metre", lambda *a: ("", "unresolved", 1))
    monkeypatch.setitem(sys.modules, "vidyut.chandas", SimpleNamespace(Chandas=lambda _: None))
    return source, table


def test_empty_source_keeps_previous_table(scoring_files, monkeypatch):
    source, table = scoring_files
    source.write_bytes(b"")
    monkeypatch.setattr(sys, "argv", ["scorer"])
    with pytest.raises(SystemExit, match="no sayings"):
        scorer.main()
    assert table.read_bytes() == b"existing full table\n"


def test_limit_needs_a_separate_output(scoring_files, monkeypatch):
    source, table = scoring_files
    original_source = source.read_bytes()
    for output in ([], ["--out", str(table)], ["--out", str(source)]):
        monkeypatch.setattr(sys, "argv", ["scorer", "--limit", "1", *output])
        with pytest.raises(SystemExit) as exc:
            scorer.main()
        assert exc.value.code == 2
        assert source.read_bytes() == original_source
        assert table.read_bytes() == b"existing full table\n"
    preview = table.parent / "scratch" / "preview.tsv"
    monkeypatch.setattr(sys, "argv", ["scorer", "--limit", "1", "--out", str(preview)])
    scorer.main()
    assert table.read_bytes() == b"existing full table\n"
    with preview.open(encoding="utf-8") as f:
        assert [r["saying_id"] for r in csv.DictReader(f, delimiter="\t")] == ["one"]


def test_negative_limit_rejected(scoring_files, monkeypatch):
    _, table = scoring_files
    out = table.parent / "preview.tsv"
    monkeypatch.setattr(sys, "argv", ["scorer", "--limit", "-1", "--out", str(out)])
    with pytest.raises(SystemExit) as exc:
        scorer.main()
    assert exc.value.code == 2 and not out.exists()


def test_unlimited_default_keeps_both_sayings(scoring_files, monkeypatch):
    _, table = scoring_files
    monkeypatch.setattr(sys, "argv", ["scorer"])
    scorer.main()
    with table.open(encoding="utf-8") as f:
        assert [r["saying_id"] for r in csv.DictReader(f, delimiter="\t")] == ["one", "two"]
