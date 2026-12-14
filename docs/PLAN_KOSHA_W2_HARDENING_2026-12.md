# PLAN — kosha W2 hardening wave (2026-12)

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Staged by `/ask-batch` (December 2026 window, tranche 2) — see the staging manifest
[ASK_BATCH_STAGING_2026-12.md](https://github.com/gasyoun/Uprava/blob/main/ASK_BATCH_STAGING_2026-12.md)
in Uprava. **Nothing in this plan executes until a queued handoff is launched.**
Prior-art consumed, not rebuilt: the W0 technical review that passes with no open
P0/P1 (H2681 retrospective, recorded in
[.ai_state.md](https://github.com/gasyoun/kosha/blob/main/.ai_state.md)), the
prepared data-v0.6.0 cut with frozen manifest and gate GO (#780, data statements
#778), and the December eval/nlp line (WSD multi-label any-match gold, ACL metrics
uplift, canonical `sanskrit_util`) which continues as background, not as this
plan's anchor.

## Layer documents

- [ROADMAP_KOSHA_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026-12.md) — waves and gates
- [ARCHITECTURE_KOSHA_W2_HARDENING.md](https://github.com/gasyoun/kosha/blob/main/docs/ARCHITECTURE_KOSHA_W2_HARDENING.md) — sense archives, historical resolution, release surface
- [IMPLEMENTATION_KOSHA_W2_HARDENING.md](https://github.com/gasyoun/kosha/blob/main/docs/IMPLEMENTATION_KOSHA_W2_HARDENING.md) — wave steps per handoff
- [VERIFICATION_KOSHA_W2_HARDENING.md](https://github.com/gasyoun/kosha/blob/main/docs/VERIFICATION_KOSHA_W2_HARDENING.md) — tests, probes, acceptance

## Decisions taken

| # | Decision | Source |
|---|---|---|
| K-F1 | Wave 1 anchors on the already-scoped W2 hardening slices — H2346 immutable sense archives + historical-resolution tests, H2348 release observability — not on the December eval/nlp line and not on a freeze | MG ruling, interactive tranche-2 R1, 14-12-2026 |
| K-F2 | Cut data-v0.6.0 (prepared, gate already GO) as a separate step in the W2 tail, after the W1a/W1b test surfaces are green; the cut itself changes no data semantics | `(default, not separately ruled)` |
| K-F3 | H6253 (LLM-lexicographer eval against Cologne gold, issue #734) runs as a later bounded slice, not wave 1 | `(default, not separately ruled)` |
| K-F4 | The triple-duplicate H2348 handoff issues (#373/#374/#376) are triage-closed onto one canonical issue as part of W1b, with pointers from the closed duplicates | `(default, not separately ruled)` |

## Wave 1 (queued handoffs)

| Handoff slug | Model tier | Deliverable |
|---|---|---|
| `kosha-w2a-immutable-sense-archives` | DeepSeek (medium) | H2346 scope: immutable sense archives + historical-resolution tests pinned against the frozen data-v0.6.0 manifest |
| `kosha-w2c-release-observability` | DeepSeek (medium) | H2348 scope: release observability surface; K-F4 duplicate-issue triage-close (#373/#374/#376 → one canonical) |
| `kosha-data-v060-cut` | DeepSeek (medium) | K-F2: cut data-v0.6.0 from the prepared frozen manifest once W1a/W1b are green |

Later waves (not minted by this batch): H6253 LLM-lexicographer eval (K-F3);
W3 sense reconciliation, which stays under its human/product gate; the W1E
MG live-smoke packet (H2345), which is a human step by design.

## Autonomy contract

- Scope fence: hardening only. No agent declares Wave 1 product-exit complete
  (the recorded `.ai_state.md` fence); W2 citable v1 product claims and W3 sense
  reconciliation stay behind their human/product gates.
- Stop policy: stop and report when a step needs a prod deploy or a product
  ruling not listed above, when the frozen manifest and the tree disagree, or
  when a focused test class goes red for a reason outside the diff. A stop report
  names the blocking evidence, not a guess.
- Ambiguity policy: the smallest change that satisfies the ruling wins; where the
  H2346/H2348 handoff texts and this plan could differ, the handoff texts govern
  scope and this plan governs sequencing.
- Every wave lands by PR with the repo test suite green (see the verification doc).

## Open @DECIDE

None.

_Dr. Mārcis Gasūns_
