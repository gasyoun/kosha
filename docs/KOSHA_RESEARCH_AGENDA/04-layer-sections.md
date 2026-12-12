# KOSHA_RESEARCH_AGENDA — Part 4: new sections mining additional layers

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Part of the [KOSHA_RESEARCH_AGENDA](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA.md) memo; the index carries the executive summary._

## 5. New sections mining additional layers

Per layer: what it surfaces · reuse asset and join key · the Claim → Evidence → Source chain ·
derivation needed and the owning repo (boundary check) · research read · learner read.

### KL-1 — Sense dating: "when did this meaning enter the record?"

- **Surfaces.** The committed era buckets and sense portraits
  ([`data/dating/sense_dating.tsv`](https://github.com/gasyoun/kosha/blob/main/data/dating/sense_dating.tsv),
  [`data/dating/sense_portraits.tsv`](https://github.com/gasyoun/kosha/blob/main/data/dating/sense_portraits.tsv)).
- **Reuse asset + join key.** `pwg-work-dating-table` and the DCS text dates
  ([`data/dating/evidence/dcs-text-dates-2021.tsv`](https://github.com/gasyoun/kosha/blob/main/data/dating/evidence/dcs-text-dates-2021.tsv));
  join `lemma#sense_ord` → work → date.
- **Claim → Evidence → Source.** Claim: "sense s is first attested in era E". Evidence: PWG citation
  works for s, dated by the work table. Source: the committed TSVs with their evidence snapshots.
- **Derivation + owner.** Aggregate to era histograms and per-lemma portraits: kosha owns the
  aggregation; the underlying dating evidence stays where it is.
- **Research read.** KH-04's substrate. **Learner read.** KV-01's badge.

### KL-2 — Kośa lineage: "which dictionary descends from which?"

- **Surfaces.** The SKD/VCP/AMAR headword lineage and its quotation census
  ([`data/lineage/LINEAGE_REPORT.md`](https://github.com/gasyoun/kosha/blob/main/data/lineage/LINEAGE_REPORT.md)).
- **Reuse asset + join key.** `mw-etymology`, `gita-etymology`, and the Cologne kośas via
  `form_key()`; join on normalized SLP1 headword.
- **Claim → Evidence → Source.** Claim: "x % of SKD headwords occur in VCP". Evidence: the frozen
  k1-minus-visarga intersection (20,084 shared). Source: the committed lineage pairs with the
  manifest SHA-16 recorded in
  [`data/lineage/lineage_manifest.json`](https://github.com/gasyoun/kosha/blob/main/data/lineage/lineage_manifest.json).
- **Derivation + owner.** A page + one crosswalk row: kosha. Content research beyond the page routes
  to csl-atlas.
- **Research read.** Lineage as a measurable majority-derivation. **Learner read.** KV-04.

### KL-3 — Cross-script headwords: Tamil and Sanskrit overlap

- **Surfaces.** The Tamil fold and extended overlap matrix
  ([`data/tamil/headword_overlap_matrix_ext.tsv`](https://github.com/gasyoun/kosha/blob/main/data/tamil/headword_overlap_matrix_ext.tsv),
  `tamil-fold` 325,838 rows).
- **Reuse asset + join key.** SLP1/IAST normalization via `form_key()`; join on folded headword.
- **Claim → Evidence → Source.** Claim: "N shared lemmas between Tamil and Sanskrit dictionaries".
  Evidence: the overlap matrix ext rows. Source: the committed matrix + fold statistics
  ([`data/tamil/overlap_matrix_ext_stats.json`](https://github.com/gasyoun/kosha/blob/main/data/tamil/overlap_matrix_ext_stats.json)).
- **Derivation + owner.** None needed for a page; further Indic cross-script work is kosha's hub
  role, Tamil source corrections route to their owning repo.
- **Research read.** Loanword and shared-stock measurement. **Learner read.** "Words you already
  know from Tamil".

### KL-4 — Citation layer: every `<ls>` as a first-class object

- **Surfaces.** `pwg-ls-counts`, the citation inventory in
  [`data/eval/articlegen/citation_inventory.json`](https://github.com/gasyoun/kosha/blob/main/data/eval/articlegen/citation_inventory.json)
  (38,672 unique abbreviations), and the Bloomfield RV cross-reference.
- **Reuse asset + join key.** Cologne `<ls>` abbreviations; join abbreviation → work → DCS/GRETIL text
  id where resolvable.
- **Claim → Evidence → Source.** Claim: "citation c resolves to work w". Evidence: abbreviation
  inventory + resolved text id. Source: the committed inventories.
- **Derivation + owner.** Citation resolution table: kosha. TEI/OntoLex-FrAC serialization of it:
  **csl-standards boundary** (row 6 of §4).
- **Research read.** Quotation corpus (§4 row 7). **Learner read.** Click a citation → the source text.

### KL-5 — Upasarga semantics

- **Surfaces.** `upasarga-atlas` (34 rows), `sanskrit-upasarga-semantics`,
  `dcs-upasarga-prefixus`
  ([`data/upasarga/dcs_upasarga_prefixus.tsv`](https://github.com/gasyoun/kosha/blob/main/data/upasarga/dcs_upasarga_prefixus.tsv)).
- **Reuse asset + join key.** DCS token table (root + prefix); join `(prefix, root)`.
- **Claim → Evidence → Source.** Claim: "prefix p shifts the gloss of root r toward g". Evidence:
  DCS occurrences of p+r with WordSem tags. Source: the committed prefixus TSV.
- **Derivation + owner.** Aggregation: kosha; teaching widget: SanskritGrammar consumes.
- **Research read.** Prefix sense inventory grounded in corpus. **Learner read.** KV-07.

### KL-6. Confidence section: "how sure is the merged sense?"

- **Surfaces.** `sense-alignment-pilot`, `selective-risk` reports
  ([`data/concordance/selective_risk/SELECTIVE_RISK_REPORT.md`](https://github.com/gasyoun/kosha/blob/main/data/concordance/selective_risk/SELECTIVE_RISK_REPORT.md)),
  `sense_review_queue.tsv`.
- **Reuse asset + join key.** MWSA-style dictionary senses; join `dict × headword × sense`.
- **Claim → Evidence → Source.** Claim: "this alignment is high/medium/low confidence". Evidence:
  the risk-tier assignment. Source: the committed adjudication files and canary key.
- **Derivation + owner.** A confidence column on the senses page: kosha. RU publication of the
  underlying glosses stays rights-gated (publish-safety-check).
- **Research read.** KH-05. **Learner read.** The merge shows its uncertainty instead of hiding it.

### KL-7 — Reading cohort instrumentation

- **Surfaces.** `kosha-mastery-schedule`, `kosha-srs-deck-b1-demo`, the cohort pack
  ([`data/cohort_start_chteniya/MANIFEST.json`](https://github.com/gasyoun/kosha/blob/main/data/cohort_start_chteniya/MANIFEST.json)).
- **Reuse asset + join key.** SLP1 lemma; join to `kosha-lemma-frequency` and the reading packs.
- **Claim → Evidence → Source.** Claim: "learning item i unlocks j % of pack tokens". Evidence: the
  coverage computation over the pack freeze. Source: the committed MANIFEST + frequency TSV.
- **Derivation + owner.** Coverage report: kosha; SRS scheduling: Systema-Sanscriticum owns.
- **Research read.** KH-07's learner-side endpoint. **Learner read.** "This week's items unlock N
  pages".

---

---

_Dr. Mārcis Gasūns_
