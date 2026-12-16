_Created: 16-12-2026 · Last updated: 16-12-2026_

# Lemma-rows phantom-walk audit — H9096 (kosha `lemmas_for_srs.tsv`)

Fixtures audited: committed pins `data/cohort_start_chteniya/hitopadesa-0.json` +
`subhashita_beginner_pack.json` @ origin/main 7b1505255 (kosha PR #795 merge). Read-only
pass; the regenerated feed landed only after this receipt existed.

_Executor: OxAlpha marker — GLM 5.3 Flash (zai-coding-plan/glm-5.3-flash)._

## Finding confirmed

`lemma_rows()` (`scripts/freeze_cohort_start_chteniya.py`) walked **every dict** of the
subhashita pack (`walk_dicts(sub)`), including gloss-entry dicts
`{"surface": …, "lemma": …}` nested inside chunk `gloss_ru` lists. `aligned_pairs()` read
their scalar `lemma` VALUE (the Russian dictionary form) as a chunk lemma, so every such
dict became a row keyed by a Russian gloss VALUE — with empty `gloss_ru` (gloss lookup by
a Cyrillic key never hits the SLP1-keyed gloss index) and the gloss surface leaking into
`surface`.

## Classification of the 415 phantom rows (currently derivable)

- **415/415** trace to a gloss-entry dict `lemma`/`surface` VALUE in the pack;
- **415/415** have non-SLP1 (Cyrillic) `lemma_slp1`;
- **415/415** have empty `gloss_ru`; 92/415 also empty `surface`.
- Sample: `lemma_slp1='Брахман' surface='Брахман'`, `'Защищайте' surface='пьет'`,
  `'Ману' surface='сердце'`.

## Silent-drop mechanism (measured live, why PR #795 patched pins surgically)

The deck TSV committed at 7b1505255 holds **1286 rows = 870 real + 416 phantom**. Fresh
derivation yields **1285 = 870 real + 415 phantom**: PR #795's 7 gloss swaps renamed
phantom keys, so the committed file carries one STALE phantom (e.g. `дхарма`/`джагати`
rows keyed by pre-#795 gloss values) that no longer derives, while 6 new phantoms
(`закон`, `общий`, …) derive but were hand-excluded. **Every gloss-slot edit renames the
phantom population** — a refreeze was never idempotent at row level. The shared `seen`
dedup set makes it worse: a phantom whose gloss VALUE equals a not-yet-walked real chunk
lemma **drops the real row** (reproduced in
`tests/test_lemma_rows_phantom_walk.py::test_gloss_value_collision_never_drops_real_row`;
on this fixture 0 rows are currently dropped — `recovered = 0` — the risk is latent, not
yet live).

## Real-row set proven

- Structural chunks-only walk (`sayings[].lines[].chunks[]`): **870 rows, 870 unique
  keys** (hitopadesa-0 448, subhashita-beginner 422).
- Committed TSV non-Cyrillic rows: **870**, key-set **identical** to the structural walk
  (symmetric diff empty).
- Systema consumer copy
  (`Systema-Sanscriticum/resources/data/cohort_start_chteniya/lemmas_for_srs.tsv`,
  1286 rows): **byte-identical** to the kosha committed TSV.
- Gloss-bearing rows: **855 before → 855 after** the fix — only empty-gloss fabrications
  are removed; no real row is touched (TSV diff: 416 deletions, 0 insertions, 0
  modifications).
- **15 real rows legitimately have empty `gloss_ru`** (3 hitopadesa-0, 12
  subhashita-beginner): kept as-is. Leg-5 own-vs-scope check: **no STOP** — the fix
  removes fabrications, not data; nothing real was deleted silently.

## After the fix

| metric | before | after |
|---|---|---|
| deck TSV rows | 1286 | **870** (−416) |
| phantom rows | 416 (415 derivable + 1 stale) | **0** |
| gloss-bearing rows | 855 | 855 |
| hitopadesa-0 / subhashita-beginner | 448 / 838 | 448 / 422 |
| MANIFEST lemma row sha256 | 0a9ba31d… | 1e7d062e… (`--check` GOAL OK) |

Regeneration via the existing H5399 tool `scripts/refreeze_lemmas_for_srs.py` (reuse —
no new re-derive path built).

_Dr. Mārcis Gasūns_
