# Data statement — Whitney roots × DCS × vidyut crosswalk (`sanskritgrammar-whitney-dcs-vidyut-crosswalk`)

_Created: 13-12-2026 · Last updated: 13-12-2026_

Data statement (Bender & Friedman 2018 / Gebru et al. 2021 datasheet form) for the
`sanskritgrammar-whitney-dcs-vidyut-crosswalk` dataset registered in the kosha data-hub.
Manifest row:
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json).
**Not queued for `data-v0.6.0`**: the row's `license` field is unset and the rights call is
open (see *License*). The fields below are filled so the row is one decision away from a
release.

## Composition & counts

876 data rows × 11 columns, CSV, 40,297 bytes:

| Column | Content |
|---|---|
| `whitney_no`, `root_iast`, `root_slp1`, `homonym`, `gloss` | the Whitney *Roots* entry |
| `dcs_lemma_attested`, `dcs_freq_band` | is the root a DCS lemma, and its frequency band |
| `vidyut_aupadeshika`, `vidyut_dhatupatha_code` | the vidyut root string and dhātupāṭha code |
| `vidyut_match_count`, `vidyut_ambiguous` | how many distinct aupadeśika the root string maps to; whether that is >1 |

Recorded outcome: 720 rows DCS-attested (82.2 %), 541 vidyut-matched (61.8 %), of which 70
are ambiguous. Ambiguity is reported, never resolved silently.

## Source provenance

Built in the
[SanskritGrammar](https://github.com/gasyoun/SanskritGrammar) sibling repo by
`scripts/build_whitney_dcs_vidyut_crosswalk.py` (roadmap item Q4.4). It joins the existing
876-root TolchelnikovTalmud_2026 Whitney crosswalk against VisualDCS
`dcs_lemma_summary.json` and kosha `data/e1/dhatu_crosswalk.json` via IAST→SLP1
transliteration. Both sources are consumed **read-only**; neither is re-derived.

## Curation rationale

Three root lists (Whitney's, DCS's lemma inventory, vidyut's dhātupāṭha) use different
identifiers for the same roots. One table that names the mapping and its ambiguity per row
replaces three ad-hoc lookups, and the ambiguity column is the honest part: a root string
that maps to several aupadeśika is not a single answer.

## Language variety

Sanskrit roots; romanized (IAST display, SLP1 computational key).

## Annotator / process information

Deterministic scripted join with transliteration; no LLM-generated content. Regenerate
manually after either source updates (sibling checkouts needed).

## Known biases & limitations

- Whitney's root list is 19th-century; absence from DCS is corpus coverage, not language
  fact.
- `vidyut_ambiguous` rows carry the first match in the code column while flagging the
  ambiguity; do not treat the code as settled on those 70 rows.
- The crosswalk is only as fresh as the three source snapshots it was built from.

## Intended use / known misuse

**For:** root-identity joins between the three systems, ambiguity triage, dhātupāṭha work.
**Misuse:** treating a matched row as proof the three sources agree on a root's identity or
class.

## License

**Open item.** The hosting repo SanskritGrammar is MIT, but the join consumes DCS data
(CC BY-SA 4.0) and kosha's own `dhatu_crosswalk` (CC BY-SA 4.0), so the combined table's
rights are a real call, not a default. The manifest row's `license` is deliberately left
unset until a human rules; the candidate conservative answer is CC BY-SA 4.0. Until then
this row is not released.

## Maintenance & sunset plan

Regenerate manually after any of the three sources updates. Sunset: if vidyut or DCS
publishes a stable root-id registry, this crosswalk is re-keyed from it.

## Deprecation status

`active` (unreleased, parked on the licence decision).

## Citation

Not in any published data release. Cite the manifest row and the SanskritGrammar builder
until a licence is ruled and the row ships.

## Provenance of this statement

Authored 13-12-2026 by SubQ Savant 1.4 Free (`subq-savant-1.4-free`) executing the named
W2 residuals of [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
(H3788 §5), from the manifest row, its notes, and a direct read of the CSV header and rows
in the sibling clone.

_Dr. Mārcis Gasūns_
