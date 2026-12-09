"""Shared stdlib field-standard evaluation metrics (bootstrap CIs, paired tests, F-beta, kappa)."""
from __future__ import annotations

import random


def fbeta(p: float, r: float, beta: float = 1.0) -> float:
    """Compute F_beta score from precision p and recall r."""
    if p <= 0.0 or r <= 0.0:
        return 0.0
    b2 = beta * beta
    return (1.0 + b2) * p * r / (b2 * p + r)


def cohen_kappa(y_true: list[int], y_pred: list[int]) -> float | None:
    """Compute categorical Cohen's kappa for paired integer labels."""
    n = len(y_true)
    if n == 0:
        return None
    po = sum(int(a == b) for a, b in zip(y_true, y_pred)) / n
    labels = set(y_true) | set(y_pred)
    pe = sum((y_true.count(k) / n) * (y_pred.count(k) / n) for k in labels)
    if pe >= 1.0:
        return None
    return round((po - pe) / (1.0 - pe), 4)


def bootstrap_ci(
    vals: list[float],
    n_boot: int = 2000,
    seed: int = 0,
    digits: int = 4,
) -> list[float]:
    """Deterministic percentile 95% bootstrap confidence interval for the mean."""
    n = len(vals)
    if n == 0:
        return [0.0, 0.0]
    rng = random.Random(seed)
    means = sorted(sum(vals[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    lo = means[int(0.025 * n_boot)]
    hi = means[min(n_boot - 1, int(0.975 * n_boot))]
    return [round(lo, digits), round(hi, digits)]


def paired_comparison(
    vals_a: list[float],
    vals_b: list[float],
    n_boot: int = 2000,
    seed: int = 0,
    digits: int = 4,
    delta_key: str = "delta",
    p_key: str = "p_two_sided",
) -> dict:
    """Paired delta (A - B), 95% bootstrap CI, and two-sided sign-flip permutation p-value."""
    n = len(vals_a)
    if n == 0:
        return {delta_key: 0.0, "ci95": [0.0, 0.0], p_key: 1.0}
    diffs = [a - b for a, b in zip(vals_a, vals_b)]
    obs = sum(diffs) / n
    ci = bootstrap_ci(diffs, n_boot=n_boot, seed=seed, digits=digits)
    rng = random.Random(seed)
    ge = 0
    abs_obs = abs(obs)
    for _ in range(n_boot):
        perm_mean = sum(d if rng.random() < 0.5 else -d for d in diffs) / n
        if abs(perm_mean) >= abs_obs - 1e-12:
            ge += 1
    return {
        delta_key: round(obs, digits),
        "ci95": ci,
        p_key: round((ge + 1) / (n_boot + 1), 4),
    }
