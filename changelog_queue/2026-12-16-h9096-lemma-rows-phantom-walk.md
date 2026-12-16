# 2026-12-16 — Lemma feed phantom-walk fix (H9096)

`lemma_rows()` in `scripts/freeze_cohort_start_chteniya.py` walked every dict of the
subhashita pack, so gloss-entry dicts (`{"surface": …, "lemma": …}` inside chunk
`gloss_ru` lists) became feed rows keyed by Russian gloss VALUES — 415–416 phantom rows
(~32% of `data/cohort_start_chteniya/lemmas_for_srs.tsv`, all with empty `gloss_ru`),
with a latent silent-drop path: phantoms fed the dedup set, so a gloss-slot edit could
drop a real row (kosha PR #795 had to patch pins surgically for this reason). The reader
now walks only `sayings[].lines[].chunks[]` — row identity derives from chunk entry
identity, never from gloss values. Feed re-derived via the existing H5399
`scripts/refreeze_lemmas_for_srs.py`: 1286 → 870 rows, gloss-bearing count unchanged at
855 (only empty-gloss fabrications removed), MANIFEST lemma row grafted, `--check` GOAL
OK. New `tests/test_lemma_rows_phantom_walk.py` (6 tests) locks the PR #795 silent-drop
scenario, gloss-edit row-set stability, zero phantoms, chunk traceability, and
byte-level re-derivation of the committed TSV; all 6 fail on the pre-fix reader. Audit
receipt: `LEMMA_ROWS_PHANTOM_AUDIT_H9096_16-12-2026.md`.
