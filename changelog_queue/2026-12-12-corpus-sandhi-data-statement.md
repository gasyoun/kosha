# 2026-12-12 — corpus-sandhi data statement authored and wired into the manifest row

`docs/data-statements/corpus-sandhi.meta.md` added (Bender & Friedman / Gebru
datasheet form + the org metadoc-v2 fields): schema, headline numbers, method
quality (96.3 % Gītā-gold frequency mass), intended use, known misuse,
limitations, consumers, rights (row CC BY-SA 4.0; upstream DCS CC BY 3.0 with
attribution), maintenance and deprecation status. The `corpus-sandhi` manifest
row's `data_statement` now points at it instead of the stale
`data-v0.2.0-batch.meta.md` (which still says 17 texts / 9,840 rules); the
data-statements index has a new data-v0.2.0 section. Counts re-verified from the
committed files: the 41 per-text tables union exactly to the merged 13,012 rules
and sum exactly to 707,936 events; size matches the manifest. The row's
`regen_checked` stays `H4046: FAIL` — the audit's root cause is the builder's
hardcoded Windows DCS path (no env override), recorded in the statement as a
builder portability defect, not a data defect. Closes the `corpus-sandhi`
roadmap residual (data-statement checkbox) in
`ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md`.
