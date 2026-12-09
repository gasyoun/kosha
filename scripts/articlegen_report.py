"""Reporting, self-test, and canary checks for scripts/articlegen_score.py."""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path


def write_outputs(data, rows, scored, tax, agg, paired, meta_extra, models, short):
    cols = [
        "slp1", "split",
        "gloss_token_f1", "gloss_chr3_f1", "gloss_chrf2",
        "example_f1", "example_recall",
        "citation_attestation", "citation_gold_match",
        "citation_gold_recall", "citation_gold_f1", "citation_gold_f05",
        "root_ok", "n_citations", "n_gold_citations", "n_examples", "n_gold_examples",
        "any_hallucination", "has_gloss", "has_examples",
    ]
    with open(data / "scores_per_item.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for m in models:
            for s in scored[m]:
                w.writerow([m] + [round(s[c], 4) if isinstance(s[c], float) else s[c] for c in cols])
    counts = Counter(t[2] for t in tax)
    summary = {
        "eval": "H6253 — LLM article generation vs Cologne MW gold",
        "created": "2026-11-18",
        "updated": date.today().isoformat(),
        "executor": "Hy4 flash Free (opencode-go/hy4-flash-free)",
        "filename_tier_provenance": "OxAlpha",
        "reference_solution": "frozen Cologne MW gold (sample.tsv, hashed inputs)",
        "negative_class": "mutated wrong article — see --self-test (H6714)",
        "models": {m: short[m] for m in models},
        "bootstrap": {"n_boot": 2000, "seed": 6253, "method": "percentile_ci95_and_paired_sign_flip_p"},
        "aggregate": agg,
        "paired_glm_minus_deepseek": paired,
        "taxonomy_counts": dict(sorted(counts.items())),
        "taxonomy_examples": len(tax),
        "canary": "INCONCLUSIVE — 5 articles await MG manual gold labels (human act)",
        **meta_extra,
    }
    (data / "scores_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with open(data / "hallucination_taxonomy.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["model", "slp1", "category", "evidence"])
        for row in sorted(tax):
            w.writerow(row)
    lines = [
        "# Article generation vs Cologne gold — metrics report",
        "",
        f"_Created: 18-11-2026 · Last updated: {date.today().strftime('%d-%m-%Y')}_",
        "",
        "**Executed under H6253 by Hy4 flash Free (`opencode-go/hy4-flash-free`);",
        "filename tier OxAlpha retained as provenance (H3688).**",
        "",
        f"**Sample:** {agg['glm']['n_main']} main headwords × 2 models + 5 MG-canary rows.",
        "Reference = frozen Cologne MW v02 gold; negative class = mutated wrong article.",
        "",
        "## Metrics (main split, with 95% paired bootstrap CIs, n=100, 2,000 resamples, seed=6253)",
        "",
        "| Metric | GLM 5.3 Flash [95% CI] | DeepSeek 4.1 Flash [95% CI] | Δ (GLM − DS) | p (two-sided) |",
        "|---|---:|---:|---:|---:|",
    ]
    labels = {
        "gloss_token_f1": "Gloss token F1",
        "gloss_chr3_f1": "Gloss char-3 F1",
        "gloss_chrf2": "Gloss chrF2 (0–1)",
        "example_f1": "Example F1",
        "example_recall": "Example recall",
        "citation_attestation": "Citation attestation (Cologne inventory)",
        "citation_gold_match": "Citation gold-entry precision",
        "citation_gold_recall": "Citation gold-entry recall",
        "citation_gold_f1": "Citation gold-entry F1",
        "citation_gold_f05": "Citation gold-entry F0.5",
        "root_ok": "Root–headword ok",
    }
    for k, label in labels.items():
        g_ci = agg["glm"]["ci95"][k]
        d_ci = agg["deepseek"]["ci95"][k]
        p_cmp = paired[k]
        lines.append(
            f"| {label} | {agg['glm'][k]:.4f} [{g_ci[0]:.4f}, {g_ci[1]:.4f}] "
            f"| {agg['deepseek'][k]:.4f} [{d_ci[0]:.4f}, {d_ci[1]:.4f}] "
            f"| {p_cmp['delta']:+.4f} | {p_cmp['p_two_sided']:.4f} |"
        )
    lines += [
        f"| Gloss present | {agg['glm']['has_gloss']:.4f} | {agg['deepseek']['has_gloss']:.4f} | — | — |",
        f"| Examples present | {agg['glm']['has_examples']:.4f} | {agg['deepseek']['has_examples']:.4f} | — | — |",
        "",
        f"Parse failures: GLM {agg['glm']['parse_failures']} · DeepSeek {agg['deepseek']['parse_failures']}",
        "",
        "## Hallucination / harm rates (per model, with explicit denominators)",
        "",
        "| Failure mode | Denominator | GLM 5.3 Flash | DeepSeek 4.1 Flash | Pooled |",
        "|---|---|---:|---:|---:|",
        (
            f"| `example_not_in_gold` | generated examples "
            f"(GLM {agg['glm']['denominators']['total_generated_examples']}, "
            f"DS {agg['deepseek']['denominators']['total_generated_examples']}) "
            f"| {agg['glm']['taxonomy_counts']['example_not_in_gold']} "
            f"({agg['glm']['harm_rates']['example_hallucination_rate']:.1%}) "
            f"| {agg['deepseek']['taxonomy_counts']['example_not_in_gold']} "
            f"({agg['deepseek']['harm_rates']['example_hallucination_rate']:.1%}) "
            f"| {counts.get('example_not_in_gold', 0)} |"
        ),
        (
            f"| `citation_not_in_entry` | generated citations "
            f"(GLM {agg['glm']['denominators']['total_generated_citations']}, "
            f"DS {agg['deepseek']['denominators']['total_generated_citations']}) "
            f"| {agg['glm']['taxonomy_counts']['citation_not_in_entry']} "
            f"({agg['glm']['harm_rates']['citation_not_in_entry_rate']:.1%}) "
            f"| {agg['deepseek']['taxonomy_counts']['citation_not_in_entry']} "
            f"({agg['deepseek']['harm_rates']['citation_not_in_entry_rate']:.1%}) "
            f"| {counts.get('citation_not_in_entry', 0)} |"
        ),
        (
            f"| `unattested_citation` | generated citations "
            f"(GLM {agg['glm']['denominators']['total_generated_citations']}, "
            f"DS {agg['deepseek']['denominators']['total_generated_citations']}) "
            f"| {agg['glm']['taxonomy_counts']['unattested_citation']} "
            f"({agg['glm']['harm_rates']['unattested_citation_rate']:.1%}) "
            f"| {agg['deepseek']['taxonomy_counts']['unattested_citation']} "
            f"({agg['deepseek']['harm_rates']['unattested_citation_rate']:.1%}) "
            f"| {counts.get('unattested_citation', 0)} |"
        ),
        (
            f"| `root_headword_mismatch` | main items (n=100/model) "
            f"| {agg['glm']['taxonomy_counts']['root_headword_mismatch']} "
            f"({agg['glm']['harm_rates']['root_mismatch_rate']:.1%}) "
            f"| {agg['deepseek']['taxonomy_counts']['root_headword_mismatch']} "
            f"({agg['deepseek']['harm_rates']['root_mismatch_rate']:.1%}) "
            f"| {counts.get('root_headword_mismatch', 0)} |"
        ),
        (
            f"| Items with ≥1 hallucination | main items (n=100/model) "
            f"| {agg['glm']['harm_rates']['any_hallucination_item_rate']:.1%} "
            f"| {agg['deepseek']['harm_rates']['any_hallucination_item_rate']:.1%} "
            f"| — |"
        ),
        "",
        "Note: pooled taxonomy counts include all 105 sampled rows (100 main + 5 canary); "
        "per-model rates above are computed strictly over the 100 main items.",
        "",
        "Full per-item evidence: [hallucination_taxonomy.tsv](hallucination_taxonomy.tsv).",
        "",
        "## Canary (MG human act)",
        "",
        "5 canary rows are held out. The scoring script reproduces the evaluation only after",
        "MG fills `canary/mg_labels.tsv`; until then the canary verdict is **INCONCLUSIVE**",
        "and no PASS is claimed.",
        "",
        "_Dr. Mārcis Gasūns_",
    ]
    (data / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def self_test(data, rows, inv_norm, *, score_one, taxonomy, to_iast):
    """Positive control (gold-substituted article) must beat mutated negative control."""
    items = [r for r in rows if r["split"] == "main"][:10]
    pos, neg = [], []
    for i, r in enumerate(items):
        good = {"slp1": r["slp1"], "gloss": to_iast(r["gold_gloss"]),
                "examples": [to_iast(x) for x in r["gold_examples"]],
                "citations": r["gold_citations"], "root": r["iast"]}
        bad = {"slp1": r["slp1"], "gloss": items[(i + 1) % len(items)]["gold_gloss"],
               "examples": ["garbage phrase xyz"], "citations": ["ZZZ."], "root": "√zzz"}
        pos.append(score_one(r, good, inv_norm))
        neg.append(score_one(r, bad, inv_norm))
    pg = sum(s["gloss_token_f1"] for s in pos) / len(pos)
    ng = sum(s["gloss_token_f1"] for s in neg) / len(neg)
    badtax = taxonomy(rows, {"glm": neg, "deepseek": []}, inv_norm)
    has_unattested = any(t[2] == "unattested_citation" for t in badtax)
    ok = pg - ng > 0.2 and has_unattested
    print(json.dumps({"control": "positive_vs_mutated", "positive_gloss_f1": round(pg, 4),
                      "negative_gloss_f1": round(ng, 4), "negative_unattested_citation": has_unattested,
                      "verdict": "PASS" if ok else "FAIL"}, indent=2))
    return 0 if ok else 1


def canary_check(data, rows, inv_norm, gen, *, models, score_one, cohen_kappa):
    labels = data / "canary" / "mg_labels.tsv"
    if not labels.exists():
        print(json.dumps({"canary": "INCONCLUSIVE", "reason": "MG manual labels absent",
                          "template": str(data / "canary" / "mg_labels_template.tsv")}, indent=2))
        return 2
    gold = {}
    with open(labels, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            gold[r["slp1"]] = r
    bykey = {r["slp1"]: r for r in rows if r["split"] == "canary"}
    y_true, y_pred = [], []
    for m in models:
        for key, row in bykey.items():
            if key not in gen[m]:
                continue
            s = score_one(row, gen[m][key], inv_norm)
            pred = {"gloss_match": int(s["gloss_token_f1"] >= 0.15),
                    "examples_match": int(s["example_recall"] >= 0.34),
                    "citations_match": int(s["citation_gold_match"] > 0)}
            lab = gold.get(key, {})
            for k, v in pred.items():
                if k in lab:
                    y_true.append(int(lab[k]))
                    y_pred.append(int(v))
    total = len(y_true)
    agree = sum(int(a == b) for a, b in zip(y_true, y_pred))
    if total < 30:
        print(json.dumps({"canary": "INCONCLUSIVE", "reason": "fewer than 30 labeled decisions", "total": total}, indent=2))
        return 2
    rate = agree / total
    kappa = cohen_kappa(y_true, y_pred)
    verdict = "PASS" if rate >= 0.8 else "FAIL"
    print(json.dumps({"canary": verdict, "agreement": round(rate, 4), "cohen_kappa": kappa,
                      "agree": agree, "total": total}, indent=2))
    return 0 if verdict == "PASS" else 1
