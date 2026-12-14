# ARCHITECTURE — kosha W2 hardening wave

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_KOSHA_W2_HARDENING_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_W2_HARDENING_2026-12.md).

## Surfaces in scope

- Sense archives (H2346, issue #340): the immutable-archive surface for sense
  data plus the historical-resolution path that resolves a citation against the
  archive version that was live at citation time. The prepared data-v0.6.0
  frozen manifest (#780) is the pin these tests run against.
- Release observability (H2348, issues #373/#374/#376 — one work item filed
  three times): the signals a release cut exposes so a bad cut is visible
  without log archaeology. W1b also resolves the duplicate filing (K-F4).
- Data-v0.6.0 cut (K-F2): release mechanics over the already-prepared frozen
  manifest and its data statements (#778) — no new data rows, no semantic drift.

## Invariants

- Archives are immutable: a later cut never rewrites an earlier sense archive;
  historical resolution reads the archive pinned by the recorded version, never
  silently the latest.
- The frozen manifest is the contract: if the tree and the manifest disagree,
  that is a stop condition (autonomy contract), not a reconciliation task.
- No agent declares Wave 1 product-exit complete, and W3 sense reconciliation
  is untouched by this plan — both stay behind their recorded human/product
  gates (`.ai_state.md` fence).
- The December eval/nlp line (WSD scorers, ACL metrics) is background: wave 1
  must keep it green but adds no eval surface.
