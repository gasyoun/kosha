# Mirrored release files

_Created: 25-12-2026 · Last updated: 25-12-2026_

Copies of released datasets that are built in other repositories. They are here so that the
Zenodo archive of a `data-v*` tag, which is a snapshot of this repository, contains the files
the release describes. **Do not edit them and do not build from them:** change the source,
then copy it again when the next data release is cut.

Licence: **CC BY-NC-SA 3.0**, from the Cologne dictionary headers
([LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md)). Line endings are LF.

| File | Rows | Source at the copied commit |
|---|---:|---|
| `union_headwords.tsv` | 323,422 | [SanskritLexicography b1c9ed8](https://github.com/gasyoun/SanskritLexicography/blob/b1c9ed8e6a5cb6b51552bcb0c9a640c3518c7e44/HeadwordLists/union/union_headwords.tsv) |
| `zaliznyak_grammar_index.tsv` | 98,639 | [SanskritLexicography c03a272](https://github.com/gasyoun/SanskritLexicography/blob/c03a2726709eb836e5db6bece4400dba04027587/RussianTranslation/src/headword_index.tsv) |
| `mw_heritage_crosswalk.tsv` | 185,803 | [SanskritLexicography a9667e8](https://github.com/gasyoun/SanskritLexicography/blob/a9667e851e631b786a2deaa620555af636780f38/HeadwordLists/mw_heritage_crosswalk.tsv) |
| `pwg_sense_attestation_window.jsonl` | 53,003 | [SanskritLexicography 6661072](https://github.com/gasyoun/SanskritLexicography/blob/66610725274479b684c4eba0709d2a5ec90d7e52/RussianTranslation/src/pwg_sense_attestation_window.jsonl) |
| `bhs_dcs_mw_key2_crosswalk.tsv` | 18,188 | [SanskritLexicography 9dac7e2](https://github.com/gasyoun/SanskritLexicography/blob/9dac7e26b861d48fd9fac5496841ee58de1e57f0/HeadwordLists/bhs_dcs_mw_key2_crosswalk.tsv) |
| `mw_roots.tsv` | 2,113 | [csl-orig f857b64](https://github.com/sanskrit-lexicon/csl-orig/blob/f857b64644cf4c51ca32d218c3224c49acaeed3c/v02/mw/mw_roots.tsv) |
| `mw_etymology.tsv` | 9,377 | [csl-orig a38c8d6](https://github.com/sanskrit-lexicon/csl-orig/blob/a38c8d67edcd1d432b9ba9f1cceef535aa2cf171/v02/mw/mw_etymology.tsv) |
| `dcs_cdsl_xref.tsv` | 15,902 | [csl-apidev ec56968](https://github.com/sanskrit-lexicon/csl-apidev/blob/ec569682e6cdb01cd4f911bd2016a90f23f17e30/simple-search/dcs_xref/dcs_cdsl_xref.tsv) |

The row's `archive_path` in
[datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json) points
here, and `scripts/freeze_release_manifest.py gate` refuses a release whose file is missing.

_Dr. Mārcis Gasūns_
