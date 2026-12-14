# VERIFICATION — kosha W2 hardening wave

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Dr. Mārcis Gasūns_

Companion to
[PLAN_KOSHA_W2_HARDENING_2026-12.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_W2_HARDENING_2026-12.md).

## Automated checks

- `pytest` (repo suite, per `CLAUDE.md`) — full green required for each wave PR;
  the December eval/nlp classes (WSD scorers, ACL metrics) are the regression pin.
- W1a: historical-resolution tests — pinned older version returns older sense;
  sealed-archive rewrite is refused; manifest/tree disagreement fails the pin,
  it is never auto-reconciled.
- W1b: observability surface tests per the H2348 scope; duplicate-issue triage
  leaves exactly one open H2348 issue (#373/#374/#376 canonical) with pointers
  on the closed duplicates.
- W1c: cut receipt — manifest digest and 15-row count match the prepared
  data-v0.6.0 manifest (#780); diff contains no data-row changes.

## Acceptance

- W1a/W1b: focused classes green in CI; no change to eval/nlp behaviour beyond
  what the handoff scopes already cover.
- W1c: data-v0.6.0 cut merged with receipt evidence; W1b observability shows
  the cut.
- No wave declares Wave 1 product-exit complete; any stop condition from the
  autonomy contract produces a report naming the blocking probe/test output,
  and the wave halts there.
