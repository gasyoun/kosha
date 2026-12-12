# KOSHA_RESEARCH_AGENDA — Part 2: visualisation proposals

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Part of the [KOSHA_RESEARCH_AGENDA](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA.md) memo; the index carries the executive summary._

## 3. Visualisation proposals

Seven proposals. Each names a new path or an existing page to upgrade (upgrade preferred), the
dataset and loader, the chart type in kosha's own stack (static HTML + vanilla JS built by Python
scripts; Svelte only for the local UI), an ASCII mockup, both reads, and effort.

### KV-01 — Sense-era timeline (diachronic; upgrade the word page)

- **Page.** Upgrade the SSR word page [`/w/{slp1}`](https://github.com/gasyoun/kosha/blob/main/app/word_page.py)
  (surface `ssr-word-page`).
- **Dataset + loader.** `sense-dating` + `pwg-work-dating-table`; loader `scripts/build_dating_era_timeline.py`
  (new, reads the committed TSVs).
- **Chart type.** Horizontal stacked bars (era buckets), one row per sense, with the "first attestation,
  not origin" caveat printed under the axis.
- **Mockup.**
  ```text
  MW senses of  dharma  (era buckets)
  s1  ██████████ Vedic      s2  ███ Epic
  s3  ██ Classical          s4  █ Purāṇa
       0 AD ................ 1800 CE ...... 2026
       «first attestation in the cited corpus, not the origin»
  ```
- **Research read.** A per-word diachronic portrait that KH-04 aggregates.
- **Learner read.** "This meaning is ancient / late" on the page a translator already uses.
- **Effort.** M.

### KV-02 — Sandhi coverage-curve explorer (upgrade the curriculum page)

- **Page.** Upgrade [`reading/sandhi/curriculum/`](https://github.com/gasyoun/kosha/blob/main/reading/sandhi/curriculum/index.html)
  (surface `reading-sandhi`).
- **Dataset + loader.** `corpus-sandhi`; loader `scripts/build_sandhi_coverage_explorer.py` (new).
- **Chart type.** Line chart, one line per text, rules-learned (x) vs % coverage (y), with a text picker.
- **Mockup.**
  ```text
  100% |..........................==================  Rāmāyaṇa
       |....................========                  Meghadūta
   50% |..........========
       |  ======
    0% +-----+-----+-----+-----+----
          23    79   132   N rules
  ```
- **Research read.** The cross-text transfer of KH-02 becomes inspectable.
- **Learner read.** "Read this text after N rules" instead of a corpus-wide average.
- **Effort.** S.

### KV-03 — Dataset-disciplines treemap (upgrade the directory; committed-but-unsurfaced layer)

- **Page.** Upgrade [`directory/index.html`](https://github.com/gasyoun/kosha/blob/main/directory/index.html)
  (surface `directory-page`).
- **Dataset + loader.** `dataset-disciplines`
  ([`data/disciplines/dataset_disciplines.json`](https://github.com/gasyoun/kosha/blob/main/data/disciplines/dataset_disciplines.json));
  loader `scripts/build_directory.py` (extend, no new script).
- **Chart type.** Treemap: discipline → tier → dataset count, colored by tier.
- **Mockup.**
  ```text
  ┌───────────────────────────────┐
  │      sanskritology 115        │
  │ ┌─────────┐ ┌──────┐ ┌──────┐ │
  │ │public 98│ │ int 2│ │ res17│ │
  │ └─────────┘ └──────┘ └──────┘ │
  │ literature 20 │ linguistics 2 │
  └───────────────────────────────┘
  ```
- **Research read.** Estate coverage by discipline, reproducible from the crosswalk.
- **Learner read.** Browse the hub by field instead of by file name.
- **Effort.** S.

### KV-04 — Kośa lineage matrix (orphaned/unsurfaced dataset)

- **Page.** New static page `/lineage/` registered as a surface; the data ships but has no page
  ([`data/lineage/lineage_pairs.tsv`](https://github.com/gasyoun/kosha/blob/main/data/lineage/lineage_pairs.tsv)).
- **Dataset + loader.** The unregistered lineage layer ([`data/lineage/`](https://github.com/gasyoun/kosha/tree/main/data/lineage)); loader `scripts/build_lineage_page.py` (new).
- **Chart type.** Headword-overlap heat matrix (dictionaries × dictionaries) with Jaccard cells.
- **Mockup.**
  ```text
            SKD    VCP    AMAR
     SKD    --    0.337  0.085
     VCP   0.337   --     n/a
     AMAR  0.085   n/a    --
     (20,084 shared heads SKD↔VCP)
  ```
- **Research read.** The Caturakarāti lineage finding, now a live artifact.
- **Learner read.** Which classical kośa a modern dictionary silently absorbs.
- **Effort.** M.

### KV-05 — Parallel-passage network (upgrade the parallels page)

- **Page.** Upgrade [`concordance/parallels/index.html`](https://github.com/gasyoun/kosha/blob/main/concordance/parallels/index.html)
  (surface `concordance-parallels`).
- **Dataset + loader.** `parallel-passage-concordance`
  ([`data/concordance/parallel_passage_concordance.tsv`](https://github.com/gasyoun/kosha/blob/main/data/concordance/parallel_passage_concordance.tsv));
  loader the existing `scripts/build_parallel_passage_concordance.py` (extend an export).
- **Chart type.** Text-pair adjacency matrix + top-pairs bar, not a force graph (static, cheap).
- **Mockup.**
  ```text
   MBh ████ 12,430
   Rām ███ 8,102
   BhG █ 1,220
       MBh Rām BhG Hit
   MBh  -- ███ ██  █
   ```
- **Research read.** Intertextuality measurable per text pair.
- **Learner read.** "This verse also occurs in Mahābhārata" with a count.
- **Effort.** M.

### KV-06 — Attestation grid upgrade (upgrade the morphology page)

- **Page.** Upgrade [`concordance/morphology/index.html`](https://github.com/gasyoun/kosha/blob/main/concordance/morphology/index.html)
  (surface `concordance-*`).
- **Dataset + loader.** `morphology-attestation-audit`
  ([`data/concordance/morph_attest_AG.tsv`](https://github.com/gasyoun/kosha/blob/main/data/concordance/morph_attest_AG.tsv));
  loader `scripts/build_morphology_page.py` (existing page builder).
- **Chart type.** Case × number grid per gender with three-state shading (attested & generated /
  generated-only / attested-only) plus DCS token counts.
- **Mockup.**
  ```text
   deva-  Sg     Du     Pl
   Nom    ███2   █1     ███4
   Acc    ██1    ░      ██2
   Ins    ▓      ·      █1
   █ attested+generated  ▓ generated-only  ░ attested-only
  ```
- **Research read.** Over-generation and grammar gaps in one view (KH-02-adjacent).
- **Learner read.** Which paradigm cells are real.
- **Effort.** M.

### KV-07 — Upasarga semantic map (upgrade the upasarga page)

- **Page.** Upgrade [`reading/upasarga/index.html`](https://github.com/gasyoun/kosha/blob/main/reading/upasarga/index.html)
  (surface `reading-upasarga`).
- **Dataset + loader.** `upasarga-atlas` + `dcs-upasarga-prefixus`
  ([`data/upasarga/upasarga_atlas.tsv`](https://github.com/gasyoun/kosha/blob/main/data/upasarga/upasarga_atlas.tsv));
  loader `scripts/build_upasarga_page.py` (existing).
- **Chart type.** Prefix × verb-class matrix with gloss tooltips; sortable table fallback.
- **Mockup.**
  ```text
        pra-  anu-  upa-  ...
   bhū   ███    █     █
   gam   ██     ██    █
   sad   █      ·     █
   (cell = DCS token count; hover = gloss)
  ```
- **Research read.** Which prefix senses are corpus-grounded.
- **Learner read.** One page to see "pra- does what to this verb".
- **Effort.** M.

---

---

_Dr. Mārcis Gasūns_
