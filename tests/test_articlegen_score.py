"""Unit and invariant tests for scripts/articlegen_score.py field-standard metrics."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import articlegen_score as ag  # noqa: E402


def test_fbeta_and_chrf_known_inputs():
    assert ag.fbeta(0.0, 0.5) == 0.0
    assert ag.fbeta(1.0, 1.0, beta=0.5) == 1.0
    # F0.5 weights precision 2x over recall: P=1.0, R=0.5 -> (1.25 * 0.5) / (0.25 + 0.5) = 5/6
    assert abs(ag.fbeta(1.0, 0.5, beta=0.5) - (5.0 / 6.0)) < 1e-9

    assert ag.chrf("a receptacle for", "a receptacle for") == 1.0
    assert ag.chrf("", "a receptacle for") == 0.0
    assert ag.chrf("xyz", "abc") == 0.0
    partial = ag.chrf("a receptacle", "a receptacle for")
    assert 0.0 < partial < 1.0


def test_score_one_citation_f05_and_recall():
    row = {
        "slp1": "kozWaka",
        "split": "main",
        "iast": "koṣṭhaka",
        "gold_gloss": "a receptacle for",
        "gold_examples": ["annakozWaka"],
        "gold_citations": ["Car.", "Yājñ.", "Śi.", "Ve."],
    }
    inv_norm = {"car", "yaj", "si", "ve", "mbh"}
    # 1 generated citation, which is in gold (1/4 recall, 1/1 precision -> F0.5 > F1)
    obj = {
        "slp1": "kozWaka",
        "gloss": "a receptacle for",
        "examples": ["annakoṣṭhaka"],
        "citations": ["Car."],
        "root": "koṣṭha",
    }
    s = ag.score_one(row, obj, inv_norm)
    assert s["citation_gold_match"] == 1.0
    assert s["citation_gold_recall"] == 0.25
    assert abs(s["citation_gold_f1"] - 0.4) < 1e-9
    assert s["citation_gold_f05"] > s["citation_gold_f1"]
    assert s["any_hallucination"] == 0

    # Adding an unattested citation triggers hallucination and lowers F0.5
    obj_bad = {**obj, "citations": ["Car.", "ZZZ."]}
    s_bad = ag.score_one(row, obj_bad, inv_norm)
    assert s_bad["n_unattested_cit"] == 1
    assert s_bad["any_hallucination"] == 1
    assert s_bad["citation_gold_f05"] < s["citation_gold_f05"]


def test_bootstrap_and_paired_comparison_deterministic():
    a = [0.1 * i for i in range(1, 21)]
    b = [0.05 * i for i in range(1, 21)]
    ci1 = ag.bootstrap_ci(a, n_boot=500, seed=6253)
    ci2 = ag.bootstrap_ci(a, n_boot=500, seed=6253)
    assert ci1 == ci2
    mean_a = sum(a) / len(a)
    assert ci1[0] <= mean_a <= ci1[1]

    cmp1 = ag.paired_comparison(a, b, n_boot=500, seed=6253)
    cmp2 = ag.paired_comparison(a, b, n_boot=500, seed=6253)
    assert cmp1 == cmp2
    assert cmp1["delta"] > 0.0
    assert 0.0 < cmp1["p_two_sided"] <= 1.0


def test_committed_summary_invariants_and_self_test():
    summary_path = ROOT / "data" / "eval" / "articlegen" / "scores_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    for m in ("glm", "deepseek"):
        agg = summary["aggregate"][m]
        assert agg["n_main"] == 100
        assert agg["denominators"]["n_main"] == 100
        assert agg["denominators"]["total_generated_citations"] > 0
        assert agg["denominators"]["total_generated_examples"] > 0
        for k in ag.BOOTSTRAP_METRICS:
            lo, hi = agg["ci95"][k]
            assert lo <= agg[k] <= hi, f"{m}.{k}: {agg[k]} not in [{lo}, {hi}]"

    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "articlegen_score.py"), "--self-test"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert '"verdict": "PASS"' in proc.stdout


def test_cohen_kappa_and_verify_frozen_inputs_fail_closed(tmp_path):
    assert ag.cohen_kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert ag.cohen_kappa([1, 0, 1, 0], [0, 1, 0, 1]) == -1.0
    assert ag.cohen_kappa([], []) is None

    # Copy minimal frozen files and mutate sample.tsv to verify fail-closed exit.
    (tmp_path / "sample.tsv").write_text("slp1\tsplit\nfoo\tmain\n", encoding="utf-8")
    (tmp_path / "citation_inventory.json").write_text("[]", encoding="utf-8")
    (tmp_path / "scores_summary.json").write_text(
        json.dumps({"input_sha256": {"sample": "0" * 64, "citation_inventory": "0" * 64}}),
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        ag.verify_frozen_inputs(tmp_path, allow_drift=False)
    ag.verify_frozen_inputs(tmp_path, allow_drift=True)


def test_rag_prompts_gold_free(tmp_path):
    import articlegen_rag_prompts as arp

    data_dir = ROOT / "data" / "eval" / "articlegen"
    # Copy only sample.tsv and citation_inventory.json into tmp_path
    (tmp_path / "sample.tsv").write_text((data_dir / "sample.tsv").read_text(encoding="utf-8"), encoding="utf-8")
    (tmp_path / "citation_inventory.json").write_text(
        (data_dir / "citation_inventory.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    res = arp.build_rag_prompts(tmp_path, ROOT, batch_size=10)
    assert res["n_rows"] == 105
    assert res["n_batches"] == 11
    rag_text = (tmp_path / "prompts_rag" / "batch_01.txt").read_text(encoding="utf-8")
    assert "dcs=(" in rag_text and "dhatu=[" in rag_text
    # Ensure gold_gloss column values are never leaked into prompts
    import csv
    with open(data_dir / "sample.tsv", encoding="utf-8") as f:
        for r in list(csv.DictReader(f, delimiter="\t"))[:10]:
            assert r["gold_gloss"] not in rag_text
