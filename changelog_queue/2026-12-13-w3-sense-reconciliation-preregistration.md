# 2026-12-13 — W3 preregistration for the aligned-sense human validation

W3's first deliverable (preregistered stratified human-validation sample and thresholds) landed
as
[PREREGISTRATION_KOSHA_SENSE_RECONCILIATION_W3.md](https://github.com/gasyoun/kosha/blob/main/docs/PREREGISTRATION_KOSHA_SENSE_RECONCILIATION_W3.md)
(+ `.meta.md`). Executed by **SubQ Savant 1.4 Free** (`subq-savant-1.4-free` on `opencode-go`).

- Freezes the estimand (strict precision + lenient and unsure→wrong readings), the eligible
  population (6,860 gold-excluded aligned rows, sha256-pinned), the strata rule, the judge
  protocol with a κ ≥ 0.80 agreement floor, the blind vote rubric, the Beta-posterior interval,
  and the GO-IDENTITY / GO-LABELLED / NO-GO / INCONCLUSIVE decision rule.
- Measures the frozen design's cost: `deff = 7.78`, `n_eff ≈ 20`, ±13.3 pp at `p = 0.9` on the
  153-card W2 sample. Neyman allocation reaches ±5 pp at `p = 0.9` with 139 cards; the
  decision-grade default is 360 cards (±5 pp at `p = 0.8`).
- Records that the current evidence (H5070 strict wrong-match 18.4 %, CI 8.8–33.6) is
  INCONCLUSIVE under the frozen rules, by design.
- Portfolio roadmap W3 bullet ticked. No publication fence was lifted; no vote was cast.
