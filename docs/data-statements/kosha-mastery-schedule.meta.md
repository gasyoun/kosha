# Data statement — kosha combined mastery schedule (`kosha-mastery-schedule`)

_Created: 13-12-2026 · Last updated: 13-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`kosha-mastery-schedule` dataset served by the kosha data-hub. Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
Not yet in a published `data-v*` release (`in_release: unreleased`).

## Composition & counts

One JSON document, 35,517 schedule rows, 5,504,065 bytes, epoch
`2026-09-01T00:00:00Z`:

| Top-level key | Content |
|---|---|
| `_doc` | one-line self-description pointing at `data/MASTERY_WEIGHTS_SPEC.md` |
| `epoch` | the clock the schedule was seeded from (`2026-09-01T00:00:00Z`) |
| `families` | item count per family: sandhi 396 · samasa 3,865 · morphology 12,000 · vocab 13,334 · thematic_vocab 5,922 |
| `total_items` | 35,517 (equals `len(rows)`; re-counted) |
| `rows` | one row per drill item |

Row fields:

| Field | Content |
|---|---|
| `family` | one of the five families above |
| `id` | the item id inside its family's items file |
| `ease` | mastery weight 0..1, higher = easier (0.4–1.0 observed), seeded from each family's `drill_weights.json` `mastery` block |
| `stability_days` | initial FSRS-style stability seed (3.0–6.0 observed) |
| `due` | the epoch for every row — no review history exists yet, so nothing is scheduled earlier than anything else |

## Source provenance

Built inside kosha from kosha's own five drill families:
`data/{sandhi,samasa,morphology,frequency}/*drill_weights.json` plus each family's items
file, by [scripts/build_mastery_schedule.py](https://github.com/gasyoun/kosha/blob/main/scripts/build_mastery_schedule.py)
(H3742, `--check` mode available). The mastery semantics are documented once in
[data/MASTERY_WEIGHTS_SPEC.md](https://github.com/gasyoun/kosha/blob/main/data/MASTERY_WEIGHTS_SPEC.md).

## Curation rationale

Every drill family already had curriculum-order tunables (what order to *teach* items in).
This adds a second, comparable layer: one shared 0..1 `ease` per item so items from
different families can be mixed into a single due queue on a fair footing. The rank-based
families share one clamped formula (`ease = clamp(1.0 - (rank - 1)/max(rank_max - 1, 1) * 0.6,
0.4, 1.0)`), and the 0.6 span keeps every family's tail above sandhi's hardest bucket, so no
family is scheduled as radically harder than another.

## Language variety

Sanskrit teaching material (the drill items are Sanskrit forms, words and compounds with
their pedagogical keys). The schedule carries no text itself, only ids and weights.

## Annotator / process information

Fully deterministic build from committed weights; no LLM-generated content and no human
annotation. `ease` seeds a new item's starting difficulty only — once a learner reviews an
item, the review history overrides the seed.

## Known biases & limitations

- **A seed, not a model of learning.** `ease` is a prior derived from curriculum rank or
  task cost, not from measured learner performance; `stability_days` is an initial value.
- **All `due` values are the epoch** because no review state exists. Any consumer that
  sorts by `due` alone gets file order, not a meaningful order; ties are broken by the
  seeded shuffle in `due_items(schedule, clock, n, seed)`.
- **`data/cohort_start_chteniya/` is deliberately excluded** — it is a frozen lesson≤3
  subset of `sandhi_drills.json` and would double-count sandhi items.
- Family sizes are uneven (396 sandhi vs 13,334 vocab), so a uniform draw over
  `rows` is dominated by vocab; consumers should draw per family or by `due`.

## Intended use / known misuse

**For:** kosha's static reader surfaces (SanskritKaraoke, SanskritGrammar) drawing a
mixed-family practice queue; reproducible tests of the mixer. **Misuse:** treating it as a
learner model, as an SRS review log, or as an export path into Systema-Sanscriticum's
course delivery.

## Not a second SRS engine

This is a data layer only, with no UI and no per-learner review state. It does not schedule
reviews for Systema-Sanscriticum's course delivery (whose Saraswati engine is FSRS-based),
holds no per-learner state, and has no export path into Systema. The standing kosha↔Systema
ruling ("not a new SRS engine") is untouched.

## License

CC BY-SA 4.0, as registered in the manifest row.

## Maintenance & sunset plan

Rebuilt with `python scripts/build_mastery_schedule.py` whenever a family's weights or
items move (`--check` verifies the committed file); re-mirrored at each `data-v*` release
cut. Sunset: if a family is retired or the reader surfaces move to a review-history store,
this seed layer is superseded rather than patched.

## Deprecation status

`active`.

## Citation

Not yet in a published data release. Until `data-v0.6.0` ships, cite the manifest row and
the builder; after the cut, cite the kosha data release with asset `combined_schedule.json`.

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the
named W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md) (H3788 §5), from the manifest row, `data/MASTERY_WEIGHTS_SPEC.md`, the builder docstring, and
direct inspection of the live JSON (35,517 rows, family counts re-counted and equal to the
`families` block, ease 0.4–1.0, one `due` value).

_Dr. Mārcis Gasūns_
