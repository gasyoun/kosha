# Data statements — kosha public-tier datasets

_Created: 11-07-2026 · Last updated: 13-12-2026_

One data statement (Bender & Friedman 2018 data-statement / Gebru et al. 2021
datasheet form, extended with the org metadoc-v2 fields: intended use & known
misuse, maintenance & sunset plan, deprecation status) per dataset served via
the kosha [`data-v*` releases](https://github.com/gasyoun/kosha/releases).
Each statement is wired into its row in
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
via the `data_statement` field.

## Covered (release data-v0.1.0, all 7 public assets)

| Dataset | Rows | Statement |
|---|---|---|
| MW verbal-root inventory | 2,113 | [mw-roots.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/mw-roots.meta.md) |
| Headword→root derivation table | 9,377 | [mw-etymology.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/mw-etymology.meta.md) |
| DCS ↔ CDSL crosswalk | 15,902 | [dcs-cdsl-xref.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/dcs-cdsl-xref.meta.md) |
| Union headword index | 323,422 | [union-headwords.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/union-headwords.meta.md) |
| MW ↔ Heritage crosswalk | 185,803 | [mw-heritage-crosswalk.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/mw-heritage-crosswalk.meta.md) |
| DCS lemma frequency sidecar | 83,277 | [kosha-lemma-frequency.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/kosha-lemma-frequency.meta.md) |
| Zaliznyak grammar-token index | 98,639 | [zaliznyak-grammar-index.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/zaliznyak-grammar-index.meta.md) |
| Sa→Ru inline gloss layer (reading packs) | 2,958 | [ru-gloss-layer.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/ru-gloss-layer.meta.md) |

## Covered (release data-v0.2.0)

| Dataset | Rows | Statement |
|---|---|---|
| Corpus sandhi (frequency-ranked across 41 DCS texts) | 13,012 | [corpus-sandhi.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/corpus-sandhi.meta.md) |

The remaining `data-v0.2.0` rows still share the batch statement [data-v0.2.0-batch.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/data-v0.2.0-batch.meta.md).

## Covered (release data-v0.3.0 — A4 / Concordance-Q3 W2a–W3b)

| Dataset | Rows | Statement |
|---|---|---|
| vidyut derivation harness (AG bucket) | 401,368 | [panini-derivation-status.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/panini-derivation-status.meta.md) |
| Pāṇinian sūtra ↔ DCS concordance | 893,482 | [paninian-corpus-concordance.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/paninian-corpus-concordance.meta.md) |
| Aṣṭādhyāyī sūtra-coverage / dark-class map | 3,983 | [paninian-sutra-coverage-map.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/paninian-sutra-coverage-map.meta.md) |

Also shipped in the same cut (secondary assets): derivation_chains.tsv, panini_ambiguity_by_sutra.tsv, sutra_fire_set.tsv, build reports under data/concordance/.

## Queued for the next data release (`data-v0.6.0`)

The two rows that blocked the `data-v0.6.0` cut (H3788 §5 residual 1) now carry a
statement and a `release_asset`, so the release gate has something to check:

| Dataset | Rows | Statement |
|---|---|---|
| PWG per-sense attestation window | 53,003 | [pwg-sense-attestation-window.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/pwg-sense-attestation-window.meta.md) |
| kosha combined mastery schedule | 35,517 | [kosha-mastery-schedule.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/kosha-mastery-schedule.meta.md) |

## Out of scope this pass (queued backlog)

Per [H665](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H665-Fable_kosha_dataset-data-statements_11.07.26.md),
statements were authored for the **kosha-served public tier** only. Queued for
a later pass, each citing this backlog as owner until a handoff is minted:

- **Public, repo-internal rows** ("listed for discovery", `in_release: null`):
  `indische-sprueche`, `dcs-grapheme-frequency`, `varga-series-diachrony`,
  `dcs-sintagmatic-appendix7`, `dcs-parallel-passages-full`,
  `dcs-verb-roots-by-class`, `dcs-verb-class-prefix-frequency`,
  `dcs-sintagmatic-appendix6-periods`, `stopovye-parallel-passages`,
  `dcs-verb-form-frequency-prelim`, `dcs-compound-dictionary`,
  `dcs-stem-cooccurrence-full`, `which-dictionary-routing-benchmark` (already
  has a data card at csl-guides /developers/data-cards — statement would
  cross-link, not duplicate), `correction-loci`.
- **Restricted tier** (rights-encumbered or local-only; statements would need
  the rights question settled first): `corpus-lexicon`, `sa-ru-glossary`,
  `kosha-db`, `dcs-full-sqlite`, `samudra-corpus-db`, `heritage-mirror`,
  `heritage-forms-crosswalk-extras`.
- **Intermediate tier** (not standalone-citable, statements not owed):
  `russiantranslation-src-raw-ingests`, `dcs-verb-example-ids` — explicit
  not-applicable verdict, not a backlog item.

## Provenance

Programme: metadoc census
[METADOCS_INDEX.md](https://github.com/gasyoun/Veche/blob/main/METADOCS_INDEX.md)
item 3. Authored 11-07-2026 by Fable 5 (`claude-fable-5`) under H665.

_Dr. Mārcis Gasūns_
