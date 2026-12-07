"""Summary, bootstrap CI, kappa, and lemma-macro-accuracy computation for ISCLS-9 WSD."""
from __future__ import annotations

import collections
import math

from _eval_metrics import bootstrap_ci as _shared_bootstrap_ci
from _eval_metrics import paired_comparison as _shared_paired_comparison


def _lemma_macro_accuracy(rows: list[dict], key: str) -> tuple[float, int]:
    by_lemma: dict[str, list[int]] = collections.defaultdict(list)
    for r in rows:
        if r[key] != "" and r[key] is not None:
            by_lemma[r["lemma_slp1"]].append(int(r[key]))
    if not by_lemma:
        return 0.0, 0
    return round(sum(sum(v) / len(v) for v in by_lemma.values()) / len(by_lemma), 4), len(by_lemma)


def compute_summary_from_per_item(
    per: list[dict],
    openrouter_model: str,
    n_ok: int | None = None,
    errors: dict[str, int] | None = None,
) -> dict:
    n = len(per)
    errors = errors or {}
    llm_vals = [float(int(r["llm_right"])) for r in per]
    floor_sum = sum(1.0 / int(r["k"]) for r in per)
    floor_acc = floor_sum / n if n else 0.0
    llm_acc = sum(llm_vals) / n if n else 0.0
    llm_kappa = round((llm_acc - floor_acc) / (1.0 - floor_acc), 4) if floor_acc < 1.0 else None
    llm_lemma_acc, n_lemmas = _lemma_macro_accuracy(per, "llm_right")

    mfs_rows = [r for r in per if r["mfs_right"] != "" and r["mfs_right"] is not None]
    mfs_scored = len(mfs_rows)
    mfs_vals = [float(int(r["mfs_right"])) for r in mfs_rows]
    mfs_acc = sum(mfs_vals) / mfs_scored if mfs_scored else 0.0
    mfs_floor = sum(1.0 / int(r["k"]) for r in mfs_rows) / mfs_scored if mfs_scored else 0.0
    mfs_kappa = round((mfs_acc - mfs_floor) / (1.0 - mfs_floor), 4) if mfs_scored and mfs_floor < 1.0 else None
    mfs_lemma_acc, _ = _lemma_macro_accuracy(mfs_rows, "mfs_right")

    b = sum(1 for r in mfs_rows if int(r["llm_right"]) == 1 and int(r["mfs_right"]) == 0)
    c = sum(1 for r in mfs_rows if int(r["llm_right"]) == 0 and int(r["mfs_right"]) == 1)

    def mcnemar(bb: int, cc: int) -> float:
        nn = bb + cc
        if nn == 0:
            return 1.0
        tail = sum(math.comb(nn, i) for i in range(0, min(bb, cc) + 1))
        return min(1.0, 2 * tail * (0.5 ** nn))

    paired_cmp = _shared_paired_comparison(
        [float(int(r["llm_right"])) for r in mfs_rows], mfs_vals,
        n_boot=2000, seed=5877, digits=4,
        delta_key="delta_llm_minus_mfs", p_key="bootstrap_p_two_sided",
    )
    return {
        "n_items": n,
        "n_lemmas": n_lemmas,
        "floor": round(floor_acc, 4),
        "bootstrap": {"n_boot": 2000, "seed": 5877},
        "llm": {
            "model": openrouter_model,
            "n_ok": n_ok if n_ok is not None else n,
            "n_error": sum(errors.values()),
            "errors": dict(errors),
            "accuracy": round(llm_acc, 4),
            "ci95": _shared_bootstrap_ci(llm_vals, n_boot=2000, seed=5877, digits=4),
            "kappa_vs_uniform": llm_kappa,
            "lemma_macro_accuracy": llm_lemma_acc,
        },
        "mfs": {
            "n_scored": mfs_scored,
            "n_no_train": n - mfs_scored,
            "accuracy_on_scored": round(mfs_acc, 4),
            "ci95": _shared_bootstrap_ci(mfs_vals, n_boot=2000, seed=5877, digits=4),
            "kappa_vs_uniform": mfs_kappa,
            "lemma_macro_accuracy": mfs_lemma_acc,
        },
        "paired": {
            "n_both": mfs_scored,
            "llm_right_mfs_wrong": b,
            "llm_wrong_mfs_right": c,
            "mcnemar_p_two_sided": round(mcnemar(b, c), 5),
            **paired_cmp,
        },
        "per_item": per,
    }
