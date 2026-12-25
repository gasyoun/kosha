# Data statement — BHS ↔ MW/PWG/DCS key2 crosswalk (`bhs-mw-dcs-key2-crosswalk`)

_Created: 13-12-2026 · Last updated: 25-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`bhs-mw-dcs-key2-crosswalk` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Download in [data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1) (first released in `data-v0.6.0`); release asset
`bhs_dcs_mw_key2_crosswalk.tsv`.

## Composition & counts

18,188 data rows × 8 columns, TSV, 981,867 bytes:

| Column | Content |
|---|---|
| `bhs_key2` | the BHS dictionary key2 (its headword key at the second level) |
| `mw_tier`, `pwg_tier` | the MW / PWG match class (`marker_strip`, `marker_strip+form_key`, …) |
| `dcs_lemma_id` | DCS lemma id where the headword is in DCS |
| `dcs_bhs_tokens`, `dcs_bhs_loci` | DCS token count and the loci it occurs at |
| `dcs_tier` | DCS match class (`unlinked` where none) |
| `dcs_lemma_hits` | number of DCS lemma hits |

## Source provenance

Built in the [SanskritLexicography](https://github.com/gasyoun/SanskritLexicography)
sibling repo by `HeadwordLists/bhs_dcs_mw_key2_crosswalk.py` (stdlib + `sanskrit_util`
`to_slp1`; a re-run regenerates byte-identical output, with a stats JSON beside it).
H4744 (sibling census B8).

## Curation rationale

Buddhist Hybrid Sanskrit (BHS) had no crosswalk to the two Petersburg dictionaries or to
DCS. One row per BHS headword makes three questions answerable at once: does MW have it,
does PWG have it, does DCS attest it. The recorded statistics fall out of the table rather
than out of prose: MW misses 13,604 of 18,188 BHS headwords (74.8 %), PWG misses 13,305
(73.2 %) — the gap measure the retired H4808 was supposed to provide.

## Language variety

Buddhist Hybrid Sanskrit headwords (romanized) joined to Sanskrit dictionary and DCS keys.

## Annotator / process information

Deterministic scripted join; DCS register classes come from the H1000 period map
(`pm-excluded` / `bhs-hybrid` / `buddhist-clas…`). No LLM-generated content in the asset.

## Known biases & limitations

- A missing dictionary match means "not matched by this method", not "not in the
  dictionary" — the tier columns record the method's own failure classes.
- DCS coverage of Buddhist texts bounds `dcs_*`: absence from DCS is not absence from the
  language.
- BHS key2 is a dictionary-internal key; it is not a lemma identity across dictionaries.

## Intended use / known misuse

**For:** BHS headword coverage studies against MW/PWG/DCS, prioritising which BHS headwords
need cross-dictionary attention. **Misuse:** reading a miss rate as a dictionary-quality
verdict, or treating `dcs_lemma_id` as a verified sense equivalence.

## License

CC BY-NC-SA 3.0, as in the Cologne headers of BHS, MW and PWG.

Releases up to `data-v0.6.0` carry the old label, CC BY-SA 4.0. `data-v0.6.1` replaces them; see the note in
[LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md).

## Maintenance & sunset plan

Regenerated from the sibling repo when the BHS key inventory or DCS snapshot moves; the
byte-identical rerun is the acceptance. Sunset: if BHS gets a stable upstream digital
edition with its own ids, this crosswalk is re-keyed from it.

## Deprecation status

`active`.

## Citation

Cite the release: *Gasuns Sanskrit Dictionary data release v0.6.1* (CC BY-NC-SA
3.0), asset `bhs_dcs_mw_key2_crosswalk.tsv`,
[github.com/gasyoun/kosha/releases/tag/data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1),
with attribution to the Cologne Digital Sanskrit Dictionaries
and the Digital Corpus of Sanskrit (Hellwig).
Zenodo DOI [10.5281/zenodo.21965599](https://doi.org/10.5281/zenodo.21965599).

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, its notes, and a direct read of the TSV header and rows
in the sibling clone.

_Dr. Mārcis Gasūns_
