# Data statement — PWG per-sense attestation window (`pwg-sense-attestation-window`)

_Created: 13-12-2026 · Last updated: 25-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`pwg-sense-attestation-window` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Download in [data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1) (first released in `data-v0.6.0`); the source file lives in
[SanskritLexicography/RussianTranslation](https://github.com/gasyoun/SanskritLexicography/tree/master/RussianTranslation).

## Composition & counts

53,003 rows, one per explicitly numbered PWG top-level sense in the current csl-orig canon
(17,292 distinct headwords), JSONL, UTF-8, 14 fields:

| Field | Content |
|---|---|
| `key1` | PWG headword key (the stable Cologne entry key) |
| `sense_index`, `sense_no` | zero-based index of the sense within the entry; the printed sense number |
| `basis` | constant honesty label: `per Böhtlingk–Roth's citations` |
| `n_citations` | `<ls>` citation instances in the sense segment (480,611 in total across the file) |
| `n_resolved_citations` | instances whose siglum resolves to a work in `ls_source_map.json` |
| `n_unresolved_citations` | instances whose siglum is absent from the map (the C7 residue; 115,354 in total) |
| `dated_works` | sigla of the cited works that carry a date in the map |
| `earliest`, `latest` | min/max date among the cited dated works (negative = BCE); `null` when none |
| `n_dated_works` | number of DISTINCT cited works carrying a date |
| `n_undated_citations` | citation instances resolving to a mapped work the map leaves undated |
| `renou_oldest`, `renou_youngest` | Renou-era stratum joined from `pwg_sense_stratum.jsonl`, `null` where the sense counts do not pair |

Coverage, re-derived from the file (agrees with the builder's generated report table):
**43,990** senses windowed (83.0%), **6,785** with citations but none resolvable (12.8%),
**2,228** citation-less (4.2%) — 9,013 rows with a null window in total.

## Source provenance

PWG text and `<ls>` citation markup: the Cologne Digital Sanskrit Dictionaries
digitization of Böhtlingk–Roth (*Sanskrit-Wörterbuch*, 1855–1875), `v02/pwg/pwg.txt` in
[sanskrit-lexicon/csl-orig](https://github.com/sanskrit-lexicon/csl-orig). Work dates:
[`ls_source_map.json`](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/ls_source_map.json)
(45 dated works) via the canonical `<ls>` normaliser `build_ls_map.LS` / `source_key`.
Renou proxy: the committed
[`pwg_sense_stratum.jsonl`](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/pwg_sense_stratum.jsonl)
(17,763 headwords, 40,452 senses) is **consumed, never rewritten**; the join pairs for
29,267 of the 53,003 senses and the rest carry null `renou_*`.

## Curation rationale

PWG cites its sources per sense; turning those citations into a window is the cheapest
evidence a reader surface can get about *which period of literature a dictionary sense is
drawn from*. The window is deliberately a **conservative lower bound**: a sense whose only
citations fall in the C7 residue may still name dated works in the printed entry, so the
window can understate, never overstate. Unresolvable sigla are carried in their own field
rather than dropped, so the residue stays visible and countable instead of silently
shrinking the coverage denominator.

## Language variety

Sanskrit (ISO 639-3 `san`) as cited by 19th-century European lexicography — Vedic through
Classical. The keys are romanized (Cologne key1); dates describe the *works cited*, not the
language stage of a form.

## Annotator / process information

Fully deterministic: [RussianTranslation/src/ceiling_c2p1_window.py](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/ceiling_c2p1_window.py)
(H3168) segments the canon, resolves sigla through the map and emits both this asset and the
generated report `research/C2P1_ATTESTATION_WINDOW.md`. No LLM-generated content and no
human annotation beyond the original lexicographer's citations. The Phase-2 curated dating
table (scholarly source per work date, contested datings as `@DECIDE`) is deliberately NOT
part of this dataset.

## Known biases & limitations

- **The map's 45 dated works are the ceiling.** A work absent from the map contributes no
  date even when its date is known to scholarship; C7's 2,607 unmapped sigla
  (115,354 instances) are the standing census.
- **Two dated works cannot date anything** ([H3790](https://github.com/gasyoun/Uprava) audit,
  01-09-2026): `Spr.` is Böhtlingk's own 1863–1873 anthology and `ŚKDR.` a Calcutta
  compilation of 1821–1858. The recorded count: 11,771 of the 43,990 windows carry a bound
  that says nothing about the language, and 9,082 have their `latest` set that way. Read the
  `pwg-work-dating-table` dataset before using `earliest`/`latest` for chronology.
- **Upstream drift:** csl-orig reflowed top-level sense markers from `N)` to `N〉`, so the
  committed `sense_stratum.SENSE_RE` no longer matches the live canon; the builder segments
  with a bracket-tolerant pattern instead and pairs with the stratum only where an entry's
  sense count still matches.

## Intended use / known misuse

**For:** reader-surface era badges, candidate ranking for the Phase-2 dating table, studies
of *what PWG cites* per sense, C7 residue triage. **Misuse:** reading `earliest`/`latest` as
when a sense **emerged** in the language, or as a chronology of the word itself. Every row
is evidence about the dictionary's citations.

## License

CC BY-NC-SA 3.0 as registered in the manifest row, inherited from the CDSL PWG digitization
(`csl-orig`). Attribution: Cologne Digital Sanskrit Dictionaries (University of Cologne),
Böhtlingk–Roth, and the kosha data release.

Releases up to `data-v0.6.0` carry the old label, CC BY-SA 4.0. `data-v0.6.1` replaces them; see the note in
[LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md).

## Maintenance & sunset plan

Regenerated by the builder whenever the canon or the ls map moves; the kosha release
re-mirrors the file at each `data-v*` cut. Sunset: when the Phase-2 curated dating table
lands, this window becomes its derived view and the map-based version is marked superseded
rather than silently rebuilt.

## Deprecation status

`active`.

## Citation

Cite the release: *Gasuns Sanskrit Dictionary data release v0.6.1* (CC BY-NC-SA
3.0), asset `pwg_sense_attestation_window.jsonl`,
[github.com/gasyoun/kosha/releases/tag/data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1),
with attribution to the Cologne Digital Sanskrit Dictionaries.
Zenodo DOI [10.5281/zenodo.25627734](https://doi.org/10.5281/zenodo.25627734).

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the
named W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md) (H3788 §5), from the manifest row, the builder docstring, the generated report
`C2P1_ATTESTATION_WINDOW.md`, and direct counts over the live JSONL (53,003 rows, 17,292
headwords, 43,990 windowed, 6,785 unresolvable, 2,228 citation-less, 115,354 unresolved
citation instances, 480,611 citations, 18,114,453 bytes).

_Dr. Mārcis Gasūns_
