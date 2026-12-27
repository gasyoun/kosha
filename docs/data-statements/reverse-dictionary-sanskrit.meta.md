# Data statement — Reverse Dictionary of Sanskrit (`reverse-dictionary-sanskrit`)

_Created: 27-12-2026 · Last updated: 27-12-2026_

Data statement for the `reverse-dictionary-sanskrit` dataset registered in the kosha
data-hub manifest ([data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)).
Released 27-12-2026 as `rd-v1.1.0` in its home repository,
[SanskritLexicography](https://github.com/gasyoun/SanskritLexicography/releases/tag/rd-v1.1.0)
— asset `266820-reverse-Gasuns.txt` (4,135,335 B, SHA-256 `925e696f…150b9970`).
Concept DOI [10.5281/zenodo.25676632](https://doi.org/10.5281/zenodo.25676632)
(cite this), version DOI [10.5281/zenodo.25676633](https://doi.org/10.5281/zenodo.25676633).

## Composition & counts

266,820 rows, one per headword — every `headword` textually unique (0 duplicate
words, 0 duplicate lines). Two columns, tab-separated, UTF-8 with a leading BOM,
CRLF line endings (the final line unterminated), Unicode NFC throughout.

| # | Column | Content |
|---|---|---|
| 1 | `source_code` | One letter marking the source dictionary (empty = the implicit PWK default) |
| 2 | `headword` | Sanskrit headword in IAST, stem form |

`source_code` distribution (12 codes): empty (PWK default) 131,916 · `M`
Monier-Williams 57,177 · `A` Apte 21,081 · `H` Edgerton BHS 12,552 · `S`
Schmidt Nachträge 10,311 · `G` PWG 7,551 · `B` Burnouf 6,851 · `I` Purana Index
6,714 · `R` Shabda-Sagara 6,620 · `N` Sørensen 3,551 · `P` Vettam Mani 1,919 · `V`
Vachaspatyam 577. The sort is suffix-first (last letter, then penultimate,
recursively).

## Source provenance

A ~30-dictionary manual editorial merge spanning 1822–2005, compiled by Mārcis
Gasūns; reverse-sort algorithm `reverse15.php` (Dhaval Patel, 2013); statistical
appendices by Anton Pilyuganov. The per-source bibliography, the column
semantics and the source-code table are in
[`SCHEMA.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/ReverseDictionary/SCHEMA.md).
Not algorithmically reproducible end to end (most of the merge was editorial);
the released file is the data. The canonical copy is the release asset; the
working copy stays gitignored in the home repo.

## Curation rationale

No reverse (suffix-sorted) dictionary of Sanskrit existed at this scale; it
supports word-formation and suffix research, finding verse/rhyme endings, and
identifying partial word-forms in damaged manuscripts. Successor-in-scale to
Schwarz 1974 (~130,000 words).

## Language variety

Sanskrit (Vedic, Classical, Epic, Buddhist Hybrid), IAST transliteration,
stem-normalized headwords. Legacy `ç` is used for `ś` (40,029 headwords).

## Annotator / process information

Human compilation with editorial rulings; no per-row LLM labels. The
`source_code` axis is an editorial priority label (highest-priority source —
PWK default; others marked only when the word is not in PWK), not a full
provenance record.

## Known biases & limitations

- **Rights residue.** 14,471 / 266,820 lines (5.4%) are from still-in-copyright
  sources (Edgerton 1953 `H` 12,552; Vettam Mani 1979 `P` 1,919) and were
  **not** subtracted; five further in-copyright sources (Stchoupak–Nitti–Renou,
  Turner, Mylius, Kochergina, Pujol) contribute an unmeasured amount because
  their declared codes never appear — a lower bound, not a total.
- **18 of 30 declared source codes never appear** in the data; those sources'
  unique contribution cannot be isolated.
- **Encoding residue.** 99 headwords carry residue kept verbatim (26 `&tod;`
  fragments, 69 Devanagari-mixed, some `$`/`ॄ`).
- **Coverage stops at 2005** (no later Cologne corrections).
- **Bare index** — no senses, definitions, grammar tags; do not read `source_code`
  counts as dictionary coverage. 2018 errata sheet already reflected; `parivart`
  absent (not inserted).

## Intended use / known misuse

For suffix/rhyme lookup, word-formation research, manuscript reconstruction aid,
cross-dictionary headword comparison. Do not use as a dictionary or parse
source; do not treat it as a PD-only certification; do not silently strip the
BOM or the `ç` convention.

## License

**No copyright asserted over the third-party headwords**; the compiler's own
selection, source coding and sort order are released for reuse without
restriction. Published openly per MG ruling 19-07-2026 (facts-not-expression
reading, full list, no subtraction) — see
[`LICENSE-DATA.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/ReverseDictionary/LICENSE-DATA.md)
and [`RIGHTS_LEDGER.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/ReverseDictionary/RIGHTS_LEDGER.md).
Zenodo licence field: `other-open`. Not a CC licence because the compiler
cannot license third-party headwords; code in the repo is MIT.

## Maintenance & sunset plan

Fixed first public release (v1.1.0, 27-12-2026); no scheduled cadence — source
coverage stops at 2005. Any content change is human-gated and bumps the release
and the checksums.

## Deprecation status

`active`.

## Citation

Cite the Zenodo concept DOI [10.5281/zenodo.25676632](https://doi.org/10.5281/zenodo.25676632)
(or the manifest row's `doi`); release
[`rd-v1.1.0`](https://github.com/gasyoun/SanskritLexicography/releases/tag/rd-v1.1.0);
full metadata in
[`CITATION.cff`](https://github.com/gasyoun/SanskritLexicography/blob/master/ReverseDictionary/CITATION.cff).

## Provenance of this statement

Authored 27-12-2026 from the released file (live re-count: 266,820 rows, 0
duplicates, code distribution above), the home repo's `DATASHEET.md`,
`DATA_STATEMENT.md`, `SCHEMA.md` and `RIGHTS_LEDGER.md`; registered in the kosha
manifest in the same pass (GTD `ZRB4`).

_Dr. Mārcis Gasūns_
