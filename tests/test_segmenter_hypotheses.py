"""ADR 0001 decision 2 -- multi-hypothesis segmentation + Heritage fallback order.

Unit tests only: the DP splitter is exercised through a plain set predicate
(no DB, no network) and the UoHyd HTTP lane through a mocked urlopen. The
end-to-end cascade is covered by tests/test_reverse_lookup.py.
"""
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

import segmenter  # noqa: E402


def test_dp_ranks_fewest_segments_then_longest_first():
    vocab = {"tattvam", "asi", "tattva", "masi", "tat", "tvam"}
    splits = segmenter._dp_splits("tattvamasi", lambda f: f in vocab, k=3)
    assert splits[0] == ["tattvam", "asi"]
    assert ["tattva", "masi"] in splits


def test_dp_no_split_when_nothing_attested():
    assert segmenter._dp_splits("qwxzqwxz", lambda f: False) == []


def test_dp_guards_long_input():
    long_text = "a" * (segmenter.MAX_SPLIT_INPUT + 1)
    assert segmenter._dp_splits(long_text, lambda f: True) == []


def test_heritage_http_off_by_default(monkeypatch):
    monkeypatch.delenv(segmenter.HERITAGE_HTTP_ENV, raising=False)
    monkeypatch.delenv(segmenter.HERITAGE_URL_ENV, raising=False)
    assert segmenter.heritage_http_enabled() is False
    assert segmenter.heritage_http_split("tattvamasi") == []


class _Resp:
    def __init__(self, body: bytes):
        self.body = body

    def read(self, n=-1):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_heritage_http_opt_in_parses_and_verifies(monkeypatch):
    monkeypatch.setenv(segmenter.HERITAGE_HTTP_ENV, "1")
    monkeypatch.setenv(segmenter.HERITAGE_URL_ENV, "https://example.invalid/heritage")
    monkeypatch.setattr(
        urllib.request, "urlopen",
        lambda req, timeout=None: _Resp(b'{"segments": ["tattvam", "asi"]}'))
    assert segmenter.heritage_http_split("tattvamasi") == [["tattvam", "asi"]]
    # a response whose segments do not reconstruct the input is rejected
    monkeypatch.setattr(
        urllib.request, "urlopen",
        lambda req, timeout=None: _Resp(b'{"segments": ["tat", "tvam"]}'))
    assert segmenter.heritage_http_split("tattvamasi") == []


def test_segment_hypotheses_priority_and_dedupe(monkeypatch):
    monkeypatch.setattr(segmenter, "segment", lambda t: [
        {"text": "tattvam", "lemma": "tattva"}, {"text": "asi", "lemma": "as"}])
    vocab = {"tattvam", "asi", "tattva", "masi"}
    hyps = segmenter.segment_hypotheses("tattvamasi", k=3, is_form=lambda f: f in vocab)
    sources = [h["source"] for h in hyps]
    assert sources[0] == "vidyut"
    assert "heritage_local" in sources
    keys = [tuple(s["text"] for s in h["segments"]) for h in hyps]
    assert len(keys) == len(set(keys)), "hypotheses must be deduped"
