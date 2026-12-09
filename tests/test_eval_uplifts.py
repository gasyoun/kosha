"""Unit and summary-invariant tests for WSD, Abbrev-WSD, and DefGen eval uplifts."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import abbrev_wsd_h6464_eval as ab  # noqa: E402
import articlegen_score as ag  # noqa: E402
import defgen_score as dg  # noqa: E402
import wsd_core as wc  # noqa: E402
import wsd_iscls9_eval as wi  # noqa: E402


def test_iscls9_summary_from_per_item_and_committed_invariants():
    per = [
        {"lemma_slp1": "a", "k": "2", "llm_right": "1", "mfs_right": "1"},
        {"lemma_slp1": "a", "k": "2", "llm_right": "0", "mfs_right": "1"},
        {"lemma_slp1": "b", "k": "4", "llm_right": "1", "mfs_right": "0"},
        {"lemma_slp1": "b", "k": "4", "llm_right": "0", "mfs_right": "1"},
    ]
    out = wi.compute_summary_from_per_item(per)
    assert out["n_items"] == 4
    assert out["n_lemmas"] == 2
    assert out["llm"]["accuracy"] == 0.5
    assert out["llm"]["ci95"][0] <= 0.5 <= out["llm"]["ci95"][1]
    assert out["llm"]["kappa_vs_uniform"] is not None
    assert out["paired"]["delta_llm_minus_mfs"] == -0.25

    committed = json.loads((ROOT / "data" / "eval" / "wsd_iscls9" / "scores.json").read_text(encoding="utf-8"))
    assert committed["n_items"] == 300
    assert committed["n_lemmas"] == 82
    for arm in ("llm", "mfs"):
        acc = committed[arm]["accuracy"] if arm == "llm" else committed[arm]["accuracy_on_scored"]
        lo, hi = committed[arm]["ci95"]
        assert lo <= acc <= hi
        assert "kappa_vs_uniform" in committed[arm]
        assert "lemma_macro_accuracy" in committed[arm]
    assert committed["paired"]["delta_llm_minus_mfs"] == -0.2967


def test_iscls9_per_item_any_match_gold_superset():
    import csv

    rows = list(csv.DictReader(open(ROOT / "data" / "eval" / "wsd_iscls9" / "per_item.tsv",
                                   encoding="utf-8"), delimiter="\t"))
    assert rows
    for r in rows:
        assert r["gold"] in r["gold_set"].split(";")


def test_abbrev_wsd_bootstrap_helpers():
    preds = ["a", "b", "a", "b", "a", "b"]
    golds = ["a", "b", "a", "a", "a", "b"]
    acc_vec = [1.0 if p == g else 0.0 for p, g in zip(preds, golds)]
    ci = ab._bootstrap_ci(acc_vec, n_boot=300, seed=6464)
    assert ci[0] <= sum(acc_vec) / len(acc_vec) <= ci[1]
    f1_ci = ab._bootstrap_macro_f1_ci(preds, golds, n_boot=300, seed=6464)
    assert 0.0 <= f1_ci[0] <= f1_ci[1] <= 1.0
    cmp_res = ab._paired_comparison(acc_vec, [0.0] * len(acc_vec), n_boot=300, seed=6464)
    assert cmp_res["delta_vs_mfs"] > 0.0


def test_defgen_committed_summary_has_bootstrap_cis_and_paired_deltas():
    summary = json.loads((ROOT / "data" / "eval" / "defgen" / "scores_summary.json").read_text(encoding="utf-8"))
    assert "bootstrap" in summary
    paired = summary["paired_vs_A1_chat_ctx"]
    assert "F1_fable_ctx" in paired
    assert paired["F1_fable_ctx"]["sent_chrf"]["delta"] > 0.0
    assert paired["F1_fable_ctx"]["token_f1"]["delta"] > 0.0
    for arm in dg.ARMS:
        m = summary["metrics"][arm]
        lo, hi = m["ci95_sent_chrf"]
        assert lo <= m["mean_sent_chrf"] <= hi
        j = summary["judge"][arm]
        jlo, jhi = j["ci95_adequacy"]
        assert jlo <= j["mean_adequacy"] <= jhi


def test_wsd_core_crc32_fold_and_all_synsets():
    # Deterministic crc32 fold independent of PYTHONHASHSEED
    import zlib
    expected = "test" if (zlib.crc32(b"12345") % wc.FOLD_MOD) == 0 else "train"
    assert wc.fold_of_sentence(12345) == expected
    assert wc.fold_of_sentence("12345") == expected

    assert wc.all_synsets("syn1, syn2, syn1, ") == ["syn1", "syn2"]
    assert wc.all_synsets("") == []
    assert wc.primary_synset("syn1,syn2") == "syn1"


def test_articlegen_root_ok_attested_dhatu_fallback():
    # kṛ -> kāra (vṛddhi alternation) passes via attested dhātu inventory
    assert ag.root_ok("√kṛ", "kāra") is True
    assert ag.root_ok("√zzz", "kāra") is False
