# PREREGISTRATION_KOSHA_SENSE_RECONCILIATION_W3.md — metadoc

_Created: 13-12-2026 · Last updated: 13-12-2026_

## Purpose

Companion record for
[PREREGISTRATION_KOSHA_SENSE_RECONCILIATION_W3.md](https://github.com/gasyoun/kosha/blob/main/docs/PREREGISTRATION_KOSHA_SENSE_RECONCILIATION_W3.md),
the W3 preregistration for the aligned-sense human validation. The subject document fixes,
before any human verdict exists: the estimand (strict precision plus two rubric readings), the
eligible population (gold-excluded aligned rows, sha256-pinned), the strata rule, the sample
size with a power table, the judge protocol and its agreement floor, the blind vote rubric, the
estimator and interval, and the four-way decision rule (GO-IDENTITY / GO-LABELLED / NO-GO /
INCONCLUSIVE). It is frozen at the first recorded verdict; amendments are dated sections.

## Audience

The W3 executor who implements the scorer and the next deck, then MG as the voter. Read
[ROADMAP_KOSHA_SENSE_RECONCILIATION_2026H2.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_SENSE_RECONCILIATION_2026H2.md)
and
[VERIFICATION_KOSHA_SENSE_RECONCILIATION.md](https://github.com/gasyoun/kosha/blob/main/docs/VERIFICATION_KOSHA_SENSE_RECONCILIATION.md)
first; the acceptance-pass context is in
[H3744_SENSE_ALIGNMENT_PACKET_31.08.26.md](https://github.com/gasyoun/kosha/blob/main/docs/H3744_SENSE_ALIGNMENT_PACKET_31.08.26.md) §10.

## Provenance

- **Author:** SubQ Savant 1.4 Free (`subq-savant-1.4-free` on `opencode-go`), 13-12-2026.
- **Inputs, all committed:** `sense_alignment_acceptance_strata{,_w2}.json`,
  `sense_alignment_acceptance_sample{,_w2}.tsv`, `judge/judge_self_consistency.json`,
  `selective_risk/{SELECTIVE_RISK_REPORT.md,population_freeze.json}`,
  [SENSE_ALIGNMENT_BUILD_REPORT.md](https://github.com/gasyoun/kosha/blob/main/data/concordance/SENSE_ALIGNMENT_BUILD_REPORT.md).
- **No new measurement was run.** Every figure is read off those files; the design-effect and
  power arithmetic is elementary and reproduces from the strata JSON alone.

## Status

Frozen before data. Open items are listed in §12 of the subject document as marked defaults
MG can reverse before the vote.

_Dr. Mārcis Gasūns_
