# ROADMAP — kosha (2026-12 window)

_Created: 14-12-2026 · Last updated: 16-12-2026_

_Dr. Mārcis Gasūns_

Programme view for the December 2026 `/ask-batch` tranche 2. Index:
[PLAN_KOSHA_W2_HARDENING_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_W2_HARDENING_2026-12.md).

| Wave | Content | Gate / trigger | State |
|---|---|---|---|
| W1a | Immutable sense archives and historical resolution | Base implementation already merged in [#342](https://github.com/gasyoun/kosha/pull/342); verify coverage against the frozen 0.6.0 manifest before changing code | 🟡 Verify remaining gap against #340 |
| W1b | Release observability and duplicate issue triage | Check existing metrics against release needs. Issues #373, #374 and #376 were all open on 16-12-2026 | 🟡 Reconcile before duplicating work |
| W1c | `data-v0.6.0`, frozen manifest and 15 datasets (K-F2) | [Published release](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.0) from [#780](https://github.com/gasyoun/kosha/pull/780) predates the December plan. No repeat cut or tag is needed | ✅ Published 13-12-2026 |
| W2 | LLM lexicographer evaluation against Cologne gold (H6253, K-F3) | Evaluation merged in [#747](https://github.com/gasyoun/kosha/pull/747); the blind canary sheet in [#749](https://github.com/gasyoun/kosha/pull/749) is not a verdict | ⏸ Human labels required |
| — | W3 sense reconciliation | Preregistration merged in [#784](https://github.com/gasyoun/kosha/pull/784); validation still requires human evidence | ⏸ Validation pending |
| — | W1 product-exit declaration | Branded-complete sign-off recorded by the owner in [#794](https://github.com/gasyoun/kosha/pull/794) | ✅ Signed 14-12-2026 |

Background facts the roadmap assumes (measured November–December 2026, see
[.ai_state.md](https://github.com/gasyoun/kosha/blob/main/.ai_state.md)):
W0 technical review passes (H2681, no open P0/P1); data-v0.6.0 published —
15 rows, frozen manifest, gate GO (#780), data statements for the two blocking
rows (#778); December shipped the eval/nlp line (multi-label WSD gold, ACL
metrics, canonical `sanskrit_util`).
