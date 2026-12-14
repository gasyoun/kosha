# ROADMAP — kosha (2026-12 window)

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Programme view for the December 2026 `/ask-batch` tranche 2. Index:
[PLAN_KOSHA_W2_HARDENING_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_W2_HARDENING_2026-12.md).

| Wave | Content | Gate / trigger | State |
|---|---|---|---|
| W1a | Immutable sense archives + historical-resolution tests (H2346 scope, K-F1) | queued handoff launched by a human | 🟡 queued |
| W1b | Release observability (H2348 scope, K-F1) + duplicate-issue triage-close #373/#374/#376 (K-F4) | queued handoff launched by a human | 🟡 queued |
| W1c | Cut data-v0.6.0 from the prepared frozen manifest (K-F2) | W1a/W1b green; release mechanics only | 🟡 queued |
| W2 | LLM-lexicographer eval against Cologne gold (H6253, K-F3) | bounded slice, minted later | ⏸ not minted |
| — | W3 sense reconciliation; W1 product-exit declaration | human/product gates (recorded fence) | ⏸ human-gated |

Background facts the roadmap assumes (measured November–December 2026, see
[.ai_state.md](https://github.com/gasyoun/kosha/blob/main/.ai_state.md)):
W0 technical review passes (H2681, no open P0/P1); data-v0.6.0 prepared —
15 rows, frozen manifest, gate GO (#780), data statements for the two blocking
rows (#778); December shipped the eval/nlp line (multi-label WSD gold, ACL
metrics, canonical `sanskrit_util`).
