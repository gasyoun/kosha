# Data statement — PW/PWG Kurzfassung cut (`pw-pwg-kurzfassung-cut`)

_Created: 13-12-2026 · Last updated: 25-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`pw-pwg-kurzfassung-cut` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Download in [data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1) (first released in `data-v0.6.0`); release asset
`pw_pwg_cut_diff.tsv`.

## Composition & counts

200,234 data rows × 10 columns, TSV:

| Column | Content |
|---|---|
| `k1` | headword key |
| `pw_L`, `hom`, `sense_ord` | PW entry L-number, homonym, sense ordinal |
| `div_n`, `marker` | PW sense-division number and its printed marker |
| `gloss` | the PW gloss tokens |
| `witnesses` | witness key(s) of the sense (from `app/sense_align.py`) |
| `pw_entry_blocks`, `pwg_entry_blocks` | block counts on the PW and PWG sides of the entry |

Scale, per the builder's own report: PW 158,370 entries (170,556 `<L>` minus 12,186
`{{Lbody}}` stubs) → 289,813 blocks; PWG 123,357 entries → 223,437 blocks; the grid holds
151,461 keys (45,382 PW-only, 9,774 PWG-only, 96,305 shared). The CUT is 200,234 blocks =
69.1 % of PW block mass over 105,410 headwords.

## Source provenance

Built inside kosha by
[scripts/build_pw_kurzfassung_cut.py](https://github.com/gasyoun/kosha/blob/main/scripts/build_pw_kurzfassung_cut.py)
(H4805; stdlib, ~17 s). It reads `v02/pw` and `v02/pwg` straight from the local
[sanskrit-lexicon/csl-orig](https://github.com/sanskrit-lexicon/csl-orig) checkout and reuses
`app/sense_align.py` (`witness_key`, `fold_witnesses`, `gloss_tokens`) so the cut is
computed with the same sense-alignment primitives the API uses.

## Curation rationale

Petersburg's *Kurzfassung* (PW) is a condensation of Böhtlingk–Roth's great dictionary
(PWG). The comparison records, per shared headword, which PW sense blocks have a PWG
counterpart and which are PW-only additions of the condensation. That is the evidence a
reader needs to know which gloss is from the big dictionary and which is Kurzfassung
editorial matter.

## Language variety

Sanskrit lexicographic register; headwords in Cologne keys, glosses in German as printed.

## Annotator / process information

Deterministic build from the digitized dictionaries; no LLM-generated content. The
alignment is the house `sense_align` logic, not a new matcher.

## Known biases & limitations

- Entry segmentation differences between the two dictionaries propagate into the block
  counts; a block boundary is not a semantic proof.
- The grid covers entries both dictionaries have; PW-only/PWG-only keys are counted, not
  aligned.
- `gloss` is the printed German gloss tokens, not a translation.

## Intended use / known misuse

**For:** sense-level comparison of PW against PWG, prioritising which PW senses a reader
needs the full dictionary for. **Misuse:** citing the CUT share as a claim that PW is
"self-contained" or that the unmatched blocks are errors.

## License

CC BY-NC-SA 3.0, inherited from the CDSL digitization of PW/PWG (`csl-orig`).

Releases up to `data-v0.6.0` carry the old label, CC BY-SA 4.0. `data-v0.6.1` replaces them; see the note in
[LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md).

## Maintenance & sunset plan

Rebuilt when csl-orig's PW or PWG text moves (`python scripts/build_pw_kurzfassung_cut.py`).
Sunset: if sense alignment is superseded by a corpus-attested aligner, this table is
regenerated under it and the old file marked superseded.

## Deprecation status

`active`.

## Citation

Cite the release: *Gasuns Sanskrit Dictionary data release v0.6.1* (CC BY-NC-SA
3.0), asset `pw_pwg_cut_diff.tsv`,
[github.com/gasyoun/kosha/releases/tag/data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1),
with attribution to the Cologne Digital Sanskrit Dictionaries.
Zenodo DOI [10.5281/zenodo.25627734](https://doi.org/10.5281/zenodo.25627734).

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, its notes, and a direct read of the TSV header and rows.

_Dr. Mārcis Gasūns_
