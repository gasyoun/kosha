# tests/test_lemma_rows_phantom_walk.py — H9096 regression lock.
#
# lemma_rows() used to walk EVERY dict of the subhashita pack (walk_dicts),
# so gloss-entry dicts ({"surface": …, "lemma": …} nested in chunk gloss_ru
# lists) were treated as chunks: their Russian gloss `lemma` VALUE became a
# row key, spawning phantom rows keyed by gloss VALUES (415 of them, ~32% of
# the committed feed, all with empty gloss_ru). Those phantoms also fed the
# shared dedup set — so a gloss-slot edit renamed the phantom population and a
# refreeze could silently DROP a real deck row (kosha PR #795 had to patch
# pins surgically for exactly this reason).
#
# Locks, in order of importance:
#   1. the PR #795 silent-drop scenario: a gloss VALUE colliding with a later
#      real chunk's lemma_slp1 must never drop the real row;
#   2. a gloss-slot edit changes only the gloss column — the row SET is
#     stable across a refreeze (idempotent derivation);
#   3. gloss-entry dicts are never walked as chunks (phantom count 0);
#   4. on the committed pins: no Cyrillic row keys, every subhashita key
#      traceable to a real chunk entry, and re-derivation reproduces the
#      committed lemmas_for_srs.tsv byte-for-byte.
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from freeze_cohort_start_chteniya import (  # noqa: E402
    lemma_rows,
    write_lemma_tsv,
)

PIN = ROOT / "data" / "cohort_start_chteniya"


def _chunk(t, lemmas, gloss_ru):
    return {"t": t, "lemma_slp1": lemmas, "gloss_ru": gloss_ru}


def _pack(chunks_per_saying):
    return {
        "sayings": [
            {"lines": [{"chunks": [chunks]}]} for chunks in chunks_per_saying
        ]
    }


# --- 1. the PR #795 silent-drop scenario -------------------------------------
def test_gloss_value_collision_never_drops_real_row():
    # Saying 1's gloss slot carries a gloss-entry dict whose `lemma` VALUE is
    # "dharma"; the real "dharma" chunk only appears in saying 2. The old
    # walk added the phantom ("subhashita-beginner", "dharma") row while
    # still inside saying 1 — then the REAL dharma chunk hit `seen` and was
    # silently dropped from the feed.
    sub = _pack(
        [
            _chunk("agne", ["agni"], [{"surface": "огонь", "lemma": "dharma"}]),
            _chunk("dharma", ["dharma"], [{"surface": "огонь", "lemma": "агни"}]),
        ]
    )
    hito = {"sentences": []}
    rows = lemma_rows(hito, sub)
    keys = [(r["pack"], r["lemma_slp1"]) for r in rows]
    # both real rows present, exactly once each
    assert keys == [
        ("subhashita-beginner", "agni"),
        ("subhashita-beginner", "dharma"),
    ]
    dharma = rows[1]
    assert dharma["surface"] == "dharma"  # the REAL chunk surface, not "огонь"
    assert dharma["gloss_ru"] == "агни"  # gloss from the dharma chunk's own slot


# --- 2. refreeze after a gloss edit: row SET is stable ------------------------
def test_gloss_edit_refreeze_keeps_every_real_row():
    sub = _pack(
        [
            _chunk("agne", ["agni"], [{"surface": "огонь", "lemma": "dharma"}]),
            _chunk("dharma", ["dharma"], [{"surface": "огонь", "lemma": "агни"}]),
            _chunk("narah", ["nara"], [{"surface": "человек", "lemma": "муж"}]),
        ]
    )
    hito = {"sentences": []}
    before = lemma_rows(hito, sub)

    # PR-#795-shaped gloss swap: edit gloss-slot VALUES in place, touch no
    # chunk identity (t / lemma_slp1 stay byte-identical).
    sub["sayings"][0]["lines"][0]["chunks"][0]["gloss_ru"] = [
        {"surface": "пламя", "lemma": "дхарма"}
    ]
    sub["sayings"][2]["lines"][0]["chunks"][0]["gloss_ru"] = [
        {"surface": "муж", "lemma": "nara"}
    ]
    after = lemma_rows(hito, sub)

    def rowset(rows):
        return {(r["pack"], r["lemma_slp1"], r["surface"]) for r in rows}

    # identity (pack, lemma, surface) is unchanged by the gloss edit —
    # the old code renamed/dropped rows here
    assert rowset(before) == rowset(after)
    assert len(after) == 3


# --- 3. gloss-entry dicts are not chunk rows ----------------------------------
def test_gloss_entry_dicts_produce_zero_rows():
    sub = _pack(
        [
            _chunk(
                "narah",
                ["nara"],
                [
                    {"surface": "человек", "lemma": "муж"},
                    {"surface": "муж", "lemma": "мужчина"},
                ],
            )
        ]
    )
    rows = lemma_rows({"sentences": []}, sub)
    assert len(rows) == 1
    (row,) = rows
    assert row["lemma_slp1"] == "nara"
    assert row["gloss_ru"] == "муж"  # first gloss slot wins, as before H9096
    # no row keyed by any gloss VALUE
    assert all(r["lemma_slp1"] not in ("муж", "мужчина", "человек") for r in rows)


# --- 4. committed pins: invariants + byte-level derivation lock ---------------
def _committed_pins():
    hito = json.loads((PIN / "hitopadesa-0.json").read_text("utf-8"))
    sub = json.loads((PIN / "subhashita_beginner_pack.json").read_text("utf-8"))
    return hito, sub


def test_real_pins_no_cyrillic_row_keys():
    hito, sub = _committed_pins()
    rows = lemma_rows(hito, sub)
    bad = [r for r in rows if any("\u0400" <= ch <= "\u04FF" for ch in r["lemma_slp1"])]
    assert bad == [], f"{len(bad)} phantom (Cyrillic-keyed) rows in derived feed"


def test_real_pins_subhashita_keys_are_chunk_traceable():
    hito, sub = _committed_pins()
    rows = lemma_rows(hito, sub)
    from freeze_cohort_start_chteniya import aligned_pairs

    chunk_keys = set()
    for s in sub.get("sayings", []):
        for line in s.get("lines", []):
            for tok in line.get("chunks", []):
                if isinstance(tok, dict) and aligned_pairs(tok):
                    chunk_keys.add(("subhashita-beginner", aligned_pairs(tok)[0][0]))
    sub_rows = {("subhashita-beginner", r["lemma_slp1"]) for r in rows
                if r["pack"] == "subhashita-beginner"}
    assert sub_rows <= chunk_keys, (
        f"{len(sub_rows - chunk_keys)} row keys not derivable from any chunk"
    )


def test_rerender_matches_committed_tsv_byte_for_byte(tmp_path):
    # The committed TSV is the derived artifact; re-deriving from the
    # committed pins must reproduce it exactly (idempotency lock — any future
    # reader or pin change that shifts the feed fails here loudly).
    hito, sub = _committed_pins()
    rows = lemma_rows(hito, sub)
    tmp = tmp_path / "lemmas_for_srs.derived.tsv"
    write_lemma_tsv(tmp, rows)
    assert tmp.read_bytes() == (PIN / "lemmas_for_srs.tsv").read_bytes()
