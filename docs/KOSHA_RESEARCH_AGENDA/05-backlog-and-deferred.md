# KOSHA_RESEARCH_AGENDA — Part 5: build backlog and deferred appendix

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Part of the [KOSHA_RESEARCH_AGENDA](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA.md) memo; the index carries the executive summary._

## 6. Prioritised build backlog

Ranked by leverage (enabling data × venue fit × novelty). Effort S/M/L. Model tier is a
recommendation for the future executor: Fable 5 (`claude-fable-5`) analysis-heavy, Sonnet 5
(`claude-sonnet-5`) mechanical build, Opus 4.8 (`claude-opus-4-8`) ambiguous judgment. Build
handoffs are **not** minted this session; starter lines use the `H###` placeholder form.

| Rank | Leverage | Effort | Dependencies | Owning repo | Model tier | Starter line |
|---|---|---|---|---|---|---|
| 1 | `docs/HYPOTHESIS_INDEX.md` + KH registry (stops prose hypotheses) | S | none | kosha | Sonnet 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_hypothesis-index_12.12.26.md and execute it.` |
| 2 | Multi-label WSD metric re-score (KH-01, row 2) | S | committed per-item TSVs | kosha | Sonnet 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_wsd-multilabel-metrics_12.12.26.md and execute it.` |
| 3 | Sandhi held-out benchmark release (KH-02) | M | corpus-sandhi | kosha | Sonnet 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_sandhi-heldout-benchmark_12.12.26.md and execute it.` |
| 4 | Sense-era timeline on the word page (KV-01, KH-04) | M | sense-dating | kosha | Sonnet 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_sense-era-timeline_12.12.26.md and execute it.` |
| 5 | Graded lexicon evaluation (KH-07, row 9) | M | vocab-curriculum | kosha | Fable 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_graded-lexicon-eval_12.12.26.md and execute it.` |
| 6 | ACL crosswalk durable classification (`/findings-append`) | S | this memo | Uprava | Haiku 4.5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_Uprava_acl-crosswalk-finding_12.12.26.md and execute it.` |
| 7 | Metre-filtered segmentation (KH-08) | M | metre tables | kosha | Fable 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_metre-filtered-segmentation_12.12.26.md and execute it.` |
| 8 | MWSA frozen gold + κ (KH-05) | M | pilot files, MG review slot | kosha | Opus 4.8 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_mwsa-frozen-gold_12.12.26.md and execute it.` |
| 9 | Parallel-passage network (KV-05) | M | concordance TSV | kosha | Sonnet 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_kosha_parallel-network_12.12.26.md and execute it.` |
| 10 | Per-period LSC pilot (KH-04 sibling, row 16) | L | DCS per-period vectors | VisualDCS | Fable 5 | `Read ~/Documents/GitHub\Uprava\handoffs\H###-<Model>_VisualDCS_sanskrit-lsc-pilot_12.12.26.md and execute it.` |

---

## 7. Deferred / out-of-scope appendix

Boundary-routed items and unverified reuse assets. Nothing here is a refusal; each names where it
belongs.

- **TEI/OntoLex-FrAC serialization of citations** → csl-standards owns the standard layer
  ([`csl-standards`](https://github.com/sanskrit-lexicon/csl-standards)). kosha contributes the resolved
  citation table only (§4 row 6, KL-4).
- **DCS corpus derivations** (per-period vectors, new corpus statistics) → VisualDCS owns the corpus
  side ([`VisualDCS`](https://github.com/gasyoun/VisualDCS)); kosha consumes. Row 16 waits on that.
- **Content research** beyond kosha pages → csl-atlas owns it
  ([`csl-atlas`](https://github.com/sanskrit-lexicon/csl-atlas)). KL-2's narrative part routes there.
- **RU gloss publication and the Sa→Ru glossary** → rights-gated: `sa-ru-glossary` is restricted
  tier and the RU bulk layers align published translations. Publication needs `/publish-safety-check`
  and an MG GO/NO-GO; rows 17 and KL-6 stay local until then.
- **Heritage mirror / Heritage forms** → rights pending (LGPLLR), restricted tier; no new derivation
  on it in this agenda.
- **Sanskrit WordNet asset** (needed by row 8): **unverified** on this machine in Phase 0. If it
  exists, the join key is the synset id; until then the row stays a method note, not a build.
- **Vedic accent hypothesis** (§4 of the org survey) → requires the GRA/VedaWeb axis; GRA exists
  locally, VedaWeb is not installed → deferred.
- **Manuscript HTR training data** ([2025.bhasha-1.8](https://aclanthology.org/2025.bhasha-1.8/),
  [2026.acl-long.671](https://aclanthology.org/2026.acl-long.671/)) → needs image data and rights
  clearance; csl-corrections owns the correction lane. Not a kosha build now.
- **Interlinear Sa→Ru MT benchmark** (org survey opportunity #2) → rights-gated; owned by the RU
  programme, not this memo.

---

_Dr. Mārcis Gasūns_
