# 2026-12-06 — H8811 receipt corrections after independent verification

Follow-up to #764 (H8811), landed because the independent verifier flagged three unbacked
details in the receipt/exercise:

1. **12/13, not 13/13.** The 13-token Pages sweep was quoted from a partial check. Swept one by
   one, `https://gasyoun.github.io/kosha/w/samaveta.html` is **404** and `git ls-tree -r
   origin/main w/` holds no `samaveta*` page — a build-set gap, while the live host serves
   `{sslip}/w/samaveta` **200** (16 836 B). New receipt **§5c**; the exercise now sends the
   learner to the SSR URL for that one word.
2. **Fallback build label.** `build 2026-12-01` was a remembered date; Pages `Last-Modified`
   is `Sun, 06 Dec 2026 10:09:45 GMT` after the merge-day rebuild. The label template is now
   `build <served Last-Modified>` so it cannot drift.
3. **Scan page nuance.** The `akurvata` quote sits at the **p. 300/301 turn** in the digitized
   text (the CSL metadata names the entry opening, p. 300 col. 3), not on the opening line.

Also recorded: independent verification by **GLM-5.3 (`zai-coding-plan`)** — 6/6 falsifiable
checks PASS, verdict `pass`, with the SSH-only rows marked not-re-runnable from a public
vantage and the app-build pin (`4248b6d19`) labelled as host-read provenance.

Acceptance: `python3 -m json.tool` green on the manifest; re-sweep of the doc URLs against the
corrected text (branded 502 and the two 404 findings are expected non-green rows). Docs only —
no product code, no data bytes.
