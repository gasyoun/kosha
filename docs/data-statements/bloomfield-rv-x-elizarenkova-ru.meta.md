# Data statement — Bloomfield Ṛgveda citations × Elizarenkova's Russian translation (`bloomfield-rv-x-elizarenkova-ru`)

_Created: 13-12-2026 · Last updated: 13-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`bloomfield-rv-x-elizarenkova-ru` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Queued for `data-v0.6.0` (`in_release: unreleased` at authoring); release asset
`bloomfield_rv_x_elizarenkova_ru.tsv`.

## Composition & counts

36,680 pada-level rows × 9 columns, TSV, 5,907,419 bytes, joining 10,374 distinct verse
keys:

| Column | Content |
|---|---|
| `mandala`, `sukta`, `verse`, `pada_letter` | the Ṛgveda address |
| `pratika` | Bloomfield's citation opening, as printed |
| `match_status` | how the verse joined (`joined` / other classes) |
| `elizarenkova_ref` | address into the Elizarenkova translation (e.g. `samudra:01_rigveda.no_tags#1.1`) |
| `rvlinks_anchor` | the addressable rvlinks URL for the verse |
| `pratika_verified_in_elizarenkova` | `y`/`n` — is Bloomfield's pratika actually found in the translation |

## Source provenance

Built by `scripts/build_bloomfield_rv_elizarenkova_join.py` (H4731, 15-09-2026, Census C4,
OxAlpha `glm-5.3-flash`) reading two sibling repos read-only: **SamudraManthanam** (the
H2863 digitization of Elizarenkova's published Russian translation, mandalas I–II) and
**rvlinks** (per-verse anchors). Deterministic seed 42.

## Curation rationale

Bloomfield's *Vedic Concordance* is a citation index; Elizarenkova's translation is a
page-addressable Russian witness to the same verses. Joining them turns "this hymn exists"
into "this citation is findable in a specific translation" — the join is the product, not
either side. The `pratika_verified_in_elizarenkova` column keeps the uncertain joins
visible instead of inflating the match rate.

## Language variety

Ṛgvedic Sanskrit source addresses, romanized; the target is a Russian translation cited by
address. No translation text is carried.

## Annotator / process information

Deterministic scripted join, no LLM-generated content in the asset. The underlying
translation is Elizarenkova's (copyright her and the publisher) and the digitization is
SamudraManthanam's.

## Known biases & limitations

- Only mandalas I–II are digitized, so the translation side covers a fraction of the RV;
  rows outside it carry no `elizarenkova_ref`.
- Pada-level Bloomfield citations do not always align 1:1 with a translated verse; the
  `match_status` and verification columns are the honest record of that.
- `rvlinks` anchors are a separate address space from the translation references; they
  are joined per verse, not per page.

## Intended use / known misuse

**For:** finding a translated verse for a Bloomfield citation, coverage studies of the
digitized translation, reader-surface deep links. **Misuse:** treating a joined row as
proof that Elizarenkova translated that exact pada, or redistributing translation text
(this dataset carries addresses only).

## License

CC BY-SA 4.0 for this alignment data, as registered in the manifest row. The underlying
translation remains under its own rights and is not redistributed here.

## Maintenance & sunset plan

Regenerate when the SamudraManthanam digitization extends to further mandalas or rvlinks
changes; the deterministic seed makes reruns comparable. Sunset: if the translation is
re-digitized with stable page anchors, the address scheme is superseded, not patched.

## Deprecation status

`active`.

## Citation

Not yet in a published data release. Cite the manifest row until `data-v0.6.0` ships;
after the cut, cite the kosha data release with asset
`bloomfield_rv_x_elizarenkova_ru.tsv`.

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, its notes, and a direct read of the TSV header and rows.

_Dr. Mārcis Gasūns_
