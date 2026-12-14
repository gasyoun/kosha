# IMPLEMENTATION — kosha W2 hardening wave

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_KOSHA_W2_HARDENING_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_W2_HARDENING_2026-12.md).

## W1a — immutable sense archives (DeepSeek, medium)

1. Execute the H2346 scope (issue #340) as written: immutable sense archives
   plus historical-resolution tests. The handoff text governs scope; this plan
   governs sequencing only.
2. Pin the new tests against the prepared data-v0.6.0 frozen manifest (#780):
   resolution at an older pinned version must return the older sense, and a
   rewrite attempt on a sealed archive must fail loudly.
3. If manifest and tree disagree anywhere the tests touch, stop and report per
   the autonomy contract — do not reconcile by editing the manifest.

## W1b — release observability + duplicate triage (DeepSeek, medium)

1. Execute the H2348 scope as written (release observability surface).
2. K-F4 triage: keep the earliest-created of #373/#374/#376 open as the
   canonical H2348 issue; close the other two with a pointer comment to the
   canonical issue and to this plan. No scope change rides on the triage.
3. In-progress duplicate work, if any is found attached to a closed duplicate,
   is re-pointed to the canonical issue before closing — never dropped silently.

## W1c — data-v0.6.0 cut (DeepSeek, medium; runs after W1a/W1b green)

1. Cut data-v0.6.0 from the prepared frozen manifest (#780) with its data
   statements (#778): release mechanics only, zero data-semantics change.
2. Record the cut receipt (manifest digest, row count 15, gate evidence) in the
   PR body; the observability surface from W1b is the witness that the cut is
   visible.

## Out of scope for wave 1

H6253 LLM-lexicographer eval (K-F3, later slice); W3 sense reconciliation;
any Wave 1 product-exit declaration; the H2345 MG live-smoke packet (human step).
