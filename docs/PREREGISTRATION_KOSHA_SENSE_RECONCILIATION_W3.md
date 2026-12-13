# PREREGISTRATION — W3 sense-reconciliation human validation

_Created: 13-12-2026 · Last updated: 13-12-2026_

**Status: FROZEN BEFORE DATA.** No human verdict on the aligned-sense table exists as of this
date. This document fixes the estimand, the population, the sample design, the rubric, the
interval and the decision rules **before** the vote is recorded, so the vote cannot be
re-interpreted after the fact. Amendments are dated sections appended below, never edits to
what is already written.

## 0. What this binds, and why now

W3's first deliverable in the portfolio roadmap is *"preregistered stratified human-validation
sample and thresholds"*
([ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
§ W3). Three things are already true and none of them is the verdict:

- the aligned-sense table exists and is **fenced from publication** because it asserts, in
  kosha's own voice, that one dictionary's sense and another's are the same meaning
  ([H3744_SENSE_ALIGNMENT_PACKET_31.08.26.md](https://github.com/gasyoun/kosha/blob/main/docs/H3744_SENSE_ALIGNMENT_PACKET_31.08.26.md) §7;
  [NOT_PUBLISHED_H3744_SENSE_ALIGNMENT.md](https://github.com/gasyoun/kosha/blob/main/docs/NOT_PUBLISHED_H3744_SENSE_ALIGNMENT.md));
- an LLM judge ran twice and an agent-adjudicated selective-risk deck exists
  ([SENSE_ALIGNMENT_BUILD_REPORT.md](https://github.com/gasyoun/kosha/blob/main/data/concordance/SENSE_ALIGNMENT_BUILD_REPORT.md) § *How wrong the surviving rows are*);
- **no human vote has returned.** The published sheet
  ([kosha_sense_align_acceptance_w2.html](https://gasyoun.github.io/vote/sheets/kosha_sense_align_acceptance_w2.html))
  is unvoted, and the H5070 report explicitly says no threshold is recommended.

This preregistration does **not** run the vote, does not vote, and does not lift the fence.
It is the contract the vote will be scored against.

## 1. Estimand

**Primary:** precision `P` — the share of aligned meaning groups whose members all denote one
and the same meaning, estimated on the eligible population of §2.

Operational definition, in three pre-specified readings (all reported, never one alone):

| reading | a card counts as wrong when |
|---|---|
| **strict** (primary) | the verdict is `different`, or `unsure` |
| **lenient** (secondary) | the verdict is `different` **without** the `near_miss` flag, or `unsure` |
| **unsure→wrong** (sensitivity) | the verdict is `different`, or `unsure` is counted as wrong |

`near_miss` means the two sides are metonymy, a POS variant, or sibling referents.

**Also reported, never mixed into `P`:** the abstention rate and its failure taxonomy
([population_freeze.json](https://github.com/gasyoun/kosha/blob/main/data/concordance/selective_risk/population_freeze.json) —
89.46 % abstention over 67,230 candidate groups at the H5070 freeze). Abstention is not error:
an unaligned sense is never served as a match.

**Not the estimand:** recall or coverage of the aligner, the precision of a single named row,
the quality of the underlying dictionaries, or any figure for lemmas outside the pilot frame.

## 2. Population and unit

- **Unit:** one aligned meaning group — a row of
  [sense_alignment.tsv](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment.tsv)
  with `status = aligned` and ≥ 2 dictionary members.
- **Frame:** the 1,487-lemma pilot frame (frozen H1670 selection rule). No inference to lemmas
  outside it.
- **Source revision is pinned by sha256.** At the H5070 freeze:
  `9b589b2b286badbbb87e76effee3bfb1b0c721ab9d0752faf20a0b0282e2563b`, 7,087 aligned rows of
  67,230 candidate groups.
- **Eligible population `E`** excludes every row already used as gold in another eval (the gold
  files and their card counts are listed with sha256 in `population_freeze.json`) →
  **6,860 rows** at that freeze.
- **Any rebuild invalidates the sample.** This is not hypothetical: the frozen W2 acceptance
  sample stopped describing its own population when the MD column landed (H4745), so 122 of its
  152 cards are still selected at HEAD and 30 are re-drawn
  ([SELECTIVE_RISK_REPORT.md](https://github.com/gasyoun/kosha/blob/main/data/concordance/selective_risk/SELECTIVE_RISK_REPORT.md)
  § *The frozen acceptance sample no longer matches the population it names*).

## 3. Strata (the frozen rule, and its measured cost)

The H3910 stratification rule, unchanged, over three axes that are already known to matter:

- **method** `ls · gloss · gloss+ls · attrib · attrib+ls · attrib+gloss+ls`;
- **score band** `lo <0.40 · mid 0.40–0.69 · hi ≥0.70`;
- **shape** `clean` (every per-dictionary count ≤ 1) vs `m2m` (any count ≥ 2).

Census strata are taken **whole**: `attrib+ls`, `attrib+gloss+ls`, and every `m2m` row. The
one-directional `attrib` channel is oversampled to 30 cards. The remainder is spread by
`sqrt(N)` with a floor of 3. Seed 3910
([sample_sense_alignment_acceptance.py](https://github.com/gasyoun/kosha/blob/main/scripts/sample_sense_alignment_acceptance.py)).

Measured on the scaled table
([sense_alignment_acceptance_strata_w2.json](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment_acceptance_strata_w2.json)):
**21 strata · 153 cards · 96 census · 9 floor-3 strata holding 96.5 % of the population.**

**The design effect is the problem.** With inverse-probability weights
`w_s = N_s/N` and `n_s` cards per stratum,
`deff = n · Σ w_s² / n_s = 7.78`, so **`n_eff ≈ 20`** and the 95 % half-width is
**±13.3 pp at `p = 0.9`**. The judge's self-consistency (κ 0.9022) is far finer than the vote
that is supposed to check it. The frozen design cannot support a precision claim at the
resolution the evidence suggests is attainable, and a ±13 pp interval cannot separate 0.80 from
0.90.

## 4. Sample size for the decision-grade deck

**Allocation:** Neyman within the non-census, non-oversampled strata, `n_s ∝ N_s · σ̂_s`, with
`σ̂_s = sqrt(p̂_s(1-p̂_s))` taken from the judge pass where it clears its agreement floor (§5)
and the worst case `σ̂_s = 0.5` where it does not. Census strata stay whole, the `attrib`
oversample stays at 30. `deff = 1` is the planning assumption when `p` is constant across
strata (it is ≤ 1 when rates track `N_s·σ_s`).

**Power table** (95 % half-width, no finite-population correction — `n/N < 6 %`):

| precision `p` | half-width | Neyman budget | under the frozen allocation |
|---|---:|---:|---:|
| 0.95 | ±5 pp | 73 | 569 |
| 0.90 | ±5 pp | 139 | 1,082 |
| 0.90 | ±10 pp | 35 | 269 |
| 0.80 | ±5 pp | 246 | 1,915 |
| 0.80 | ±7 pp | 126 | 977 |

**Marked default: 360 cards.** The only measured error rate on this table is the H5070 strict
wrong-match 18.4 % (point precision ≈ 0.82), so `p ≈ 0.8` is the realistic case; ±5 pp there
needs ~233 cards in the Neyman part plus 96 census plus 30 oversampled = ~360. If MG accepts
±7 pp at `p = 0.8`, the deck is 250 cards. One shot, no interim looks (a look would need an alpha-spending
rule this document does not specify).

## 5. Judge protocol (a design signal, never a vote)

- Two passes over the same cards, **byte-identical convention string**. The H3910 passes
  differed by a referent-over-numbering clause, so some A/B flips are convention drift rather
  than instability ([judge_self_consistency.json](https://github.com/gasyoun/kosha/blob/main/data/concordance/judge/judge_self_consistency.json) § limitations).
- Pass B is shuffled and re-numbered (seed 19103), so cards cannot be aligned by position.
- The packet must show **all six dictionary columns**, including MD (the H3910 packet builder
  lists five; MD postdates it).
- **Self-consistency floor: Cohen's κ ≥ 0.80** over `{same, different, unsure}` to use the
  judge's per-stratum rate for allocation. Measured H3910: **0.9022**, which is an *optimistic*
  bound (same model both passes, no independent harness). Below the floor → allocate at
  worst case 0.5.
- **Human-vs-judge κ on the voted subset is reported.** Below 0.61 ("substantial" agreement),
  the judge's signal is retired from design use.
- **The judge never enters the precision estimate.** Only human verdicts do.

## 6. Human vote protocol

- **Voter: MG.** Agents never vote; a machine verdict is never a default vote.
- **Blind cards (marked default, reversible):** glosses for every dictionary column, the
  witness list and the entry excerpts are shown; the method, score band, shape, stratum and
  the judge's call are **hidden until the verdict is recorded** (anti-anchoring). H3910 showed
  the judge's call as evidence; this preregistration chooses blind and logs the reversal.
- **Rubric, byte-identical on every card:** `same` iff every member expresses one and the same
  meaning, judged on referent rather than on the source dictionary's own numbering; `different`
  when the group merges distinct senses (the `m2m` granularity case) or splits one; `unsure`
  when the card cannot resolve it (grammatical apparatus, a bare cross-reference, a
  parenthetical that the card does not carry). `near_miss` is a flag on `different` only.
- **No pre-marking, no machine-resolvable cards.**
- If several humans vote: report pairwise agreement, adjudicate disagreements on a separate
  sheet, **never average**.
- **Canary:** at least one seeded confident wrong match, dressed in its stratum's metadata and
  shuffled in, its identity sealed until verdicts are written, excluded from every rate. A
  canary detects a wrong `same`; it cannot prove a voter's blindness.
- Verdicts are committed with a sha256, and the sheet id is
  `kosha-sense-align-acceptance_w3`.

## 7. Estimator and interval

`p̂ = Σ_s w_s p̂_s` with `w_s = N_s/N` over `E`; census strata contribute their exact value.

- **Primary interval:** Monte-Carlo posterior, `p_s ~ Beta(k_s + ½, n_s − k_s + ½)` (Jeffreys),
  20,000 draws, seed 3910, report the 2.5 / 50 / 97.5 percentiles of `Σ w_s p_s`. Deterministic
  given the seed; specified here exactly so it can be implemented and tested before the vote.
- **Secondary (reported beside, never instead):** the plug-in stratified normal and the pooled
  Wilson envelope already implemented in
  [score_sense_alignment_selective_risk.py](https://github.com/gasyoun/kosha/blob/main/scripts/score_sense_alignment_selective_risk.py)
  — whose report states it is *not shown* to reach nominal 95 % coverage.
- **Multiplicity:** the pooled decision is one test. Per-stratum display bounds are
  Bonferroni-corrected over the `k` strata nominated for display, `k` fixed before the vote.

## 8. Thresholds and decision rules (frozen)

| id | rule |
|---|---|
| **GO-IDENTITY** | lower 95 % bound on strict `P` ≥ **0.90** → aligned rows may render as identity |
| **GO-LABELLED** | **0.80** ≤ lower bound < 0.90 → aligned rows may render only with a visible *candidate* label and the precision figure beside them |
| **NO-GO** | upper 95 % bound < **0.80** → nothing renders; the table stays internal |
| **INCONCLUSIVE** | the interval covers a threshold → no state change, **no threshold change**; a bigger deck is the only remedy |

- **Per-stratum display:** a stratum renders only if its own simultaneous lower bound is
  ≥ 0.90 (identity) or ≥ 0.80 (candidate label), and only with `n_s ≥ 10`; below that it is
  reported as *no information*, not as a pass.
- **Rubric stability:** if strict − lenient > 0.10, no decision is taken until the `near_miss`
  boundary is adjudicated.
- **What the current evidence would decide:** H5070 strict wrong-match 18.4 % (8.8–33.6) →
  **INCONCLUSIVE** under these rules. That is the designed outcome for the existing decks, not
  a failure: the interval is too wide to separate 0.80 from 0.90.
- **No threshold moves after data.** An amendment is a dated section, and the original analysis
  stays reported beside it.

## 9. Freeze and invalidation

- This document freezes at the first recorded human verdict.
- A rebuild of `sense_alignment.tsv`, a change to the gold-exclusion set, or a dictionary
  added or removed **invalidates the sample**: re-draw and re-freeze, naming the new hash.
- The strata JSON, sample TSV, review sheet and verdict file are committed artifacts with
  sha256.

## 10. What this does not claim

- It produces **no precision figure**.
- It makes no claim about rows outside the 1,487-lemma frame, and none about recall.
- It does not lift the publication fence: the table stays fenced until the vote returns and MG
  rules.
- It is not a WSD result.

## 11. Artifacts and reproduction

| artifact | path |
|---|---|
| strata (500-lemma frame) | [sense_alignment_acceptance_strata.json](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment_acceptance_strata.json) |
| strata (scaled frame) | [sense_alignment_acceptance_strata_w2.json](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment_acceptance_strata_w2.json) |
| sample (120 cards) | [sense_alignment_acceptance_sample.tsv](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment_acceptance_sample.tsv) |
| sample (153 cards) | [sense_alignment_acceptance_sample_w2.tsv](https://github.com/gasyoun/kosha/blob/main/data/concordance/sense_alignment_acceptance_sample_w2.tsv) |
| judge packets + verdicts | [data/concordance/judge/](https://github.com/gasyoun/kosha/tree/main/data/concordance/judge) |
| selective risk + population freeze | [data/concordance/selective_risk/](https://github.com/gasyoun/kosha/tree/main/data/concordance/selective_risk) |

Reproduce the frozen samples and the judge summary:

```bash
python scripts/sample_sense_alignment_acceptance.py --out-tsv /tmp/s.tsv --out-json /tmp/s.json
python scripts/sample_sense_alignment_acceptance.py --target 120 --out-tsv /tmp/w2.tsv --out-json /tmp/w2.json
python scripts/score_sense_alignment_judge.py
```

## 12. Open decisions for MG

Each is a marked default already applied above; MG can reverse any of them before the vote.

1. **Deck size:** 360 cards (default, ±5 pp at `p = 0.8`) vs 250 (±7 pp).
2. **Card blinding:** blind (default) vs the H3910 presentation that showed the judge's call.
3. **Thresholds:** accept 0.90 / 0.80 as the identity and candidate bars.
4. **The pending 120-card sheet:** run it as a rubric-calibration vote (it is pre-MD and cannot
   be the decision-grade deck), or retire it.

---

Provenance: drafted 13-12-2026 by **SubQ Savant 1.4 Free** (`subq-savant-1.4-free` on
`opencode-go`) from the committed artifacts only; every figure above is read off a committed
file, none is re-derived from a fresh run.

_Dr. Mārcis Gasūns_
