# Data statement — PWG work dating table (`pwg-work-dating-table`)

_Created: 13-12-2026 · Last updated: 13-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`pwg-work-dating-table` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Queued for `data-v0.6.0` (`in_release: unreleased` at authoring); release asset
`work_dating_table.json`.

## Composition & counts

One JSON document, 41,447 bytes: `_meta` (contracts and legends), `sources` (32 scholarly
references), `decisions` (11 named rulings), `works` (45 entries, one per siglum of
`ls_source_map.json`).

Each `works` entry: `name`, `map_date` (the bare point date the map carries), `earliest` /
`latest` (the curated range), `confidence` (`anchored` / `consensus` / `contested`),
`dating_valid`, `decide` (the `@DECIDE` id where contested), `map_date_conflict`, and
`sources` — each `{ref, claim, verified}` with `verified` = `on-disk-quote` or
`reference-only`.

## Source provenance

Curated in
[SanskritLexicography/RussianTranslation](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/work_dating_table.json)
against the scholarly literature (Witzel, Olivelle, Brockington, Rocher, Meulenbeld,
Pingree, Cardona, Vogel, Stein and others), validated and rendered by
`RussianTranslation/research/c2p2_dating_table.py` (H3790, 01-09-2026) as Ceiling C2
phase 2.

## Curation rationale

`ls_source_map.json` carries one bare point date per work and no provenance. This table
supplies the missing layer: a range, the named source behind it, and a confidence grade
that says whether the date is an anchor, a handbook consensus, or a live dispute routed to
a decision id. It exists so that every `earliest`/`latest` in the attestation-window dataset
can be traced to a statement about a WORK, never to a silent guess.

## Language variety

Sanskrit literature (Vedic through Late Classical), romanized sigla. The table dates
WORKS, not language stages and not senses.

## Annotator / process information

Hand-curated against published scholarship; rendered and validated by a script. Each
claim carries its reference and a verification class: `on-disk-quote` (re-readable without
a library) or `reference-only` (the position of a standard reference work; page-level
verification is an open residual). Contested datings are not averaged away — they keep
both bounds and a decision id.

## Known biases & limitations

- 14 works are `contested`; their range is a span of scholarly opinion, not a measurement.
- `reference-only` rows are not page-verified against the printed source.
- `map_date` may sit outside the curated range (`map_date_conflict` flags it) — the map is
  the old layer, this table is the new one, and neither is silently rewritten.
- A range here is **never** evidence of when a sense emerged; the honesty contract in
  `_meta` says so explicitly.

## Intended use / known misuse

**For:** reading every attestation window's bounds with their scholarly backing, Phase-2
era badges, contested-dating triage. **Misuse:** treating a range as a language chronology
or as per-sense dating.

## License

CC BY-SA 4.0, as registered in the manifest row.

## Maintenance & sunset plan

Hand-maintained in the sibling repo; re-rendered by `c2p2_dating_table.py`. Sunset: when
the Phase-2 dating table is consumed by the pwg_ru card surface, this file becomes its
single source and point dates in `ls_source_map.json` are deprecated rather than edited.

## Deprecation status

`active`.

## Citation

Not yet in a published data release. Cite the manifest row and the sibling source until
`data-v0.6.0` ships; after the cut, cite the kosha data release with asset
`work_dating_table.json`.

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, the `_meta` contracts and the live JSON (45 works, 32
sources, 11 decisions).

_Dr. Mārcis Gasūns_
