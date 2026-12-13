# Data statement — DCS prefixed-verb decomposition (`dcs-upasarga-prefixus`)

_Created: 13-12-2026 · Last updated: 13-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`dcs-upasarga-prefixus` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Queued for `data-v0.6.0` (`in_release: unreleased` at authoring); release asset
`dcs_upasarga_prefixus.tsv`.

## Composition & counts

6,425 data rows × 6 columns, TSV, 192,987 bytes, sha256
`6d2f2ff2519d6ab6700be9f13741be74a1833226fa896c9c0ea9a403f37749b3`:

| Column | Filled | Content |
|---|---|---|
| `in_form` | 6,425 | the prefixed verb form as found in DCS |
| `prefix_guess` | 38 | naive allomorph-inventory match — kept for audit, demonstrably wrong where it disagrees with `prefix` |
| `dhatu` | 6,425 | extracted dhātu (1,839 distinct strings) |
| `palsule_no` | 1,099 | Palsule's dhātupāṭha number where the dhātu maps |
| `prefix` | 5,059 | the resolved prefix (1,366 rows carry no resolution) |
| `dhatu_check` | 6,425 | the dhātu re-read off the resolved form |

## Source provenance

MG's own working workbook `DCS-upasarga-analysis.xlsx` (dated 28-09-2014), sheet
`praefixus`, 6,425 data rows × 6. The workbook lives on yadisk
(`Sanskrityatina/05_Sanskrit-Lexicon/upasarga-stat`) and is deliberately **not committed**
(MG ruling 07-09-2026): this TSV is derived-only. Extracted by
`scripts/extract_dcs_upasarga_prefixus.py --xlsx <workbook>` (H4534, 11-09-2026,
OxAlpha `glm-5.3-flash`); a rerun is byte-identical (parity PASS).

## Curation rationale

The 2014 workbook is the earliest machine-readable decomposition of DCS prefixed verbs
into (prefix, dhātu). Committing the derived TSV makes it usable without shipping the
workbook, and the byte-identical rerun makes the derivation checkable. The deliberately
weak `prefix_guess` column is kept rather than dropped: it records what a naive match
gets wrong, which is the evidence for why the resolved `prefix` column exists.

## Language variety

Sanskrit (ISO 639-3 `san`), verb forms in DCS romanization with SLP1-style keys.

## Annotator / process information

The 2014 decomposition is MG's manual/curated workbook work; the 2026 extraction is
deterministic (no LLM content generated in this pass). See
[data/upasarga/DCS_UPASARGA_PREFIXUS.md](https://github.com/gasyoun/kosha/blob/main/data/upasarga/DCS_UPASARGA_PREFIXUS.md)
for the full column mapping.

## Known biases & limitations

- The dhātu strings come from the 2014 analysis; 1,839 distinct strings is a coarse
  inventory (sandhi variants not normalised).
- `palsule_no` is sparse; absence means "not mapped", not "not a dhātupāṭha root".
- This is a join view against the DCS dictionary dimension, with zero SOURCE overlap with
  the sibling `sanskrit-upasarga-semantics` (Gītā compositional dimension); a real key
  join exists on (dhātu, prefix) but the two measure different things.

## Intended use / known misuse

**For:** prefixed-verb decomposition joins, prefix-frequency studies, dhātu inventory
work. **Misuse:** treating `prefix_guess` as the prefix, or the 1,839 dhātu strings as a
canonical root list.

## License

CC BY-SA 4.0, as registered in the manifest row. The source workbook is MG's own and is
not redistributed.

## Maintenance & sunset plan

Frozen derivative: regenerate only when a corrected workbook appears, with the parity
check as the acceptance gate. Sunset: if the workbook is ever superseded by a
dhātupāṭha-keyed decomposition, this TSV is marked superseded rather than patched.

## Deprecation status

`active`.

## Citation

Not yet in a published data release. Cite the manifest row and the companion doc until
`data-v0.6.0` ships; after the cut, cite the kosha data release with asset
`dcs_upasarga_prefixus.tsv`.

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, the companion doc and a direct read of the TSV header
and rows.

_Dr. Mārcis Gasūns_
