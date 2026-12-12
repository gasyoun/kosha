# KOSHA_RESEARCH_AGENDA — Part 1: new testable hypotheses

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Part of the [KOSHA_RESEARCH_AGENDA](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA.md) memo; the index carries the executive summary._

## 2. New testable hypotheses

Eight hypotheses, each with the committed dataset that tests it, the join key, the method with an
ACL precedent, the expected figure, both reads, the nearest existing ID with its delta, and
data-readiness. Any hypothesis resting on a human-labelled sample specifies the frozen sample and
the κ/P/R/F1 gate inside the spec.

### KH-01 — Gloss-grounded WSD: retrieval closes part of the MFS gap

- **Claim.** On fine-grained MW sense divisions, a gloss-grounded retrieval arm closes ≥ 50 % of
  the LLM→MFS accuracy gap, and the residual is concentrated in inventories with k ≥ 6.
- **Committed data.** `mw-sense-dcs-join` (303,023 rows), `kosha-sense-frequency` (116,788),
  `wn_to_mw` map [`data/frequency/wn_to_mw_map.tsv`](https://github.com/gasyoun/kosha/blob/main/data/frequency/wn_to_mw_map.tsv),
  the frozen sample [`data/eval/wsd_iscls9/items.jsonl`](https://github.com/gasyoun/kosha/blob/main/data/eval/wsd_iscls9/items.jsonl).
  **Join key:** `lemma#mw_sense_ord` (SLP1 lemma × MW sense ordinal).
- **Method.** Paired McNemar + percentile bootstrap (n_boot = 2000, seed 5877) over the frozen 300
  items; three arms (retrieval, MFS, LLM) scored under multi-label any-match. ACL precedent:
  [Hellwig et al. 2026](https://aclanthology.org/2026.iscls-1.2/) (WSD from lexicographic
  definitions) and [multi-label WSD](https://aclanthology.org/2021.eacl-main.286/).
- **Expected output.** Accuracy by k-band table with 95 % CIs, and a per-lemma scatter of
  retrieval gain vs inventory size.
- **Research read.** A reproducible CDSL-side WSD benchmark with deterministic gold (DCS
  `m_wordsem`), the comparison Hellwig's supervised system cannot make.
- **Learner read.** Sense order on the word page ranks the sense a learner actually met.
- **Nearest existing ID + delta.** ISCLS-9 B3 WSD eval (H5877): it compared LLM vs MFS only. This
  adds the retrieval arm, multi-label metrics, and a k-stratified failure analysis.
- **Data-readiness.** Ready on the Mac; `dcs_full.sqlite` is local (restricted tier), gold is
  committed.

### KH-02 — Sandhi rules transfer across texts; transfer failure is predictable

- **Claim.** Rules induced on epic Sanskrit predict classical kāvya junctions better than a
  frequency-matched shuffle, and the rules that fail to transfer are a small, nameable set.
- **Committed data.** `corpus-sandhi` ([`data/sandhi/corpus_sandhi.tsv`](https://github.com/gasyoun/kosha/blob/main/data/sandhi/corpus_sandhi.tsv),
  13,012 rule rows over 41 texts), `gita-sandhi` (161 hand rules,
  [`data/gita/gita_sandhi.tsv`](https://github.com/gasyoun/kosha/blob/main/data/gita/gita_sandhi.tsv)),
  `sandhi-curriculum` ([`data/sandhi/sandhi_curriculum.tsv`](https://github.com/gasyoun/kosha/blob/main/data/sandhi/sandhi_curriculum.tsv)).
  **Join key:** the rule notation `X Y → Z` plus junction token.
- **Method.** Leave-one-text-out coverage curves: rank rules on 40 texts, measure coverage of the
  held-out text; compare with a frequency-matched null. Bootstrap CI over texts. ACL precedent:
  [seq2(seq)²](https://aclanthology.org/D18-1530/), [char-RNN/CNN segmentation](https://aclanthology.org/D18-1295/),
  [Sanskrit Segmentation Revisited](https://aclanthology.org/2019.icon-1.12/).
- **Expected output.** A 41 × N transfer matrix, a per-text "rules needed for 50/80/90 %" table,
  and the non-transferring rule list.
- **Research read.** The first cross-text generalisation measurement of induced sandhi rules.
- **Learner read.** "To read this text you need these N rules" becomes per-text, not corpus-wide.
- **Nearest existing ID + delta.** The shipped programme's 96.3 % Gītā-gold induction
  ([`SANDHI_PROGRAMME.md`](https://github.com/gasyoun/kosha/blob/main/SANDHI_PROGRAMME.md) § Headline
  results) measures within-corpus rule induction. This measures cross-text transfer and failure.
- **Data-readiness.** Ready.

### KH-03 — Sandhi density and metre are separable difficulty predictors

- **Claim.** Reading-pack difficulty is explained by at least two separable factors (sandhi
  junction density, metrical irregularity), and their rank agreement with the shipped difficulty
  layer is only partial (Spearman ρ < 0.7).
- **Committed data.** `corpus-sandhi`, `reading-pack-difficulty`
  ([`data/difficulty/reading_pack_difficulty.tsv`](https://github.com/gasyoun/kosha/blob/main/data/difficulty/reading_pack_difficulty.tsv)),
  `reading-pack-metre` ([`data/metre/reading_pack_metre.tsv`](https://github.com/gasyoun/kosha/blob/main/data/metre/reading_pack_metre.tsv)),
  `vidyut-chandas-meters` ([`data/vidyut/chandas/meters.tsv`](https://github.com/gasyoun/kosha/blob/main/data/vidyut/chandas/meters.tsv)).
  **Join key:** text id / reading-pack id.
- **Method.** Rank correlation with permutation null, then a two-predictor model with text-level
  bootstrap. ACL precedent: [Metronome Approach to Sanskrit Meter](https://aclanthology.org/2024.ml4al-1.22/).
- **Expected output.** ρ table (difficulty vs each predictor), residual list of texts where the
  shipped score and the measured predictors disagree.
- **Research read.** A difficulty model for historical-language reading, testable on any corpus.
- **Learner read.** A better order for the reading packs and an honest "why this text is hard".
- **Nearest existing ID + delta.** The shipped `reading-pack-difficulty` layer has no hypothesis ID;
  this adds the falsifiable agreement test and the metre/sandhi decomposition.
- **Data-readiness.** Ready.

### KH-04 — MW sense order carries diachronic signal beyond frequency

- **Claim.** MW sense ordinal correlates with first-attestation era (Kendall τ > 0) after controlling
  for sense frequency, i.e. the ordering is not just a usage prior.
- **Committed data.** `sense-dating` ([`data/dating/sense_dating.tsv`](https://github.com/gasyoun/kosha/blob/main/data/dating/sense_dating.tsv)),
  `pwg-work-dating-table` ([`data/dating/work_dates.tsv`](https://github.com/gasyoun/kosha/blob/main/data/dating/work_dates.tsv)),
  `pwg-sense-attestation-window`, `kosha-sense-frequency`.
  **Join key:** `lemma#sense_ord`.
- **Method.** Partial Kendall τ with frequency as covariate; era-label permutation null. ACL
  precedent: [SemEval-2020 Task 1](https://aclanthology.org/2020.semeval-1.1/),
  [Rethinking LSC metrics](https://aclanthology.org/2026.lchange-1.13/),
  [Hariharan & Mortensen 2026](https://aclanthology.org/2026.lrec-1.81/) (the only Sanskrit LSC entry,
  morphological change).
- **Expected output.** τ per source dictionary, an era × sense-rank heat map, and the list of
  counter-examples (old senses listed late).
- **Research read.** First sense-level LSC evidence on CDSL data, under the dating layer's own
  caveat («first attestation in the cited corpus, not the origin of the meaning»).
- **Learner read.** A "this meaning is early/late" badge on the word page.
- **Nearest existing ID + delta.** ACL survey opportunity #1 (LSC pilot, H728, owned by VisualDCS)
  runs per-period DCS frequency vectors. This runs on the CDSL side with sense-level dating and MW
  sense order; the two are complementary, not duplicates.
- **Data-readiness.** Dating layers are committed; the evidence-dating caveat travels with every
  claim.

### KH-05 — Cross-dictionary sense alignment has a measurable ceiling

- **Claim.** MWSA-style gloss matching between MW, PWG and AP90 has a precision ceiling below a
  WordNet-hub baseline, and its errors concentrate in named semantic domains.
- **Committed data.** `amarakosa-mw-pwg-sense-crosswalk` ([`data/xwalk/ak_synset_mw_pwg_senses.tsv`](https://github.com/gasyoun/kosha/blob/main/data/xwalk/ak_synset_mw_pwg_senses.tsv),
  14,036 lines), `sense-alignment-pilot`, `sense-crossdict-pilot`, `pwg-mw-ap-sense-coverage`.
  **Join key:** dict siglum × headword × sense ordinal.
- **Method.** Frozen 200-pair stratified sample, two independent label passes, Cohen's κ, P/R/F1
  per matcher tier; error domains via a pre-registered category set. ACL precedent:
  [Ahmadi et al. 2020](https://aclanthology.org/2020.lrec-1.395/),
  [Patel & Kulkarni 2024](https://aclanthology.org/2024.iscls-1.1/),
  [onomasiological sense alignment](https://aclanthology.org/2026.vardial-1.10/).
- **Expected output.** κ, P/R/F1 per tier, and a domain × matcher error matrix.
- **Research read.** The MWSA application the atlas deferred, now with a frozen gold sample.
- **Learner read.** The merged multi-dictionary sense view becomes trustworthy or visibly uncertain.
- **Nearest existing ID + delta.** The W3 roadmap sense-reconciliation programme owns the pipeline;
  this supplies the frozen gold and κ gate it lacks (see
  [`docs/ROADMAP_KOSHA_2026_2027.md`](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md)
  W3).
- **Data-readiness.** Pilot data committed; the frozen sample must be built and MG-reviewed (spec'd
  here, not built).

### KH-06 — Lexicon-aware post-correction beats a character model on PWG scans

- **Claim.** A Sanskrit-lexicon-aware OCR post-corrector reduces character error rate (CER) by ≥ 30 %
  relative to a character-only model on a frozen sample of scan-derived PWG text.
- **Committed data.** `pwg-scan-index-campaign`, `pwg-print-anchors`, `akshara-mt-benchmark-full` crawl
  manifests ([`data/akshara_full/`](https://github.com/gasyoun/kosha/tree/main/data/akshara_full)).
  **Join key:** `(dict, L, page, column)` → scan URL.
- **Method.** CER before/after on a seeded 300-line stratified sample; paired bootstrap. ACL
  precedent: [Lexically Aware Semi-Supervised OCR Post-Correction](https://aclanthology.org/2021.tacl-1.76/),
  [Reusing OCRs for Romanised Sanskrit](https://aclanthology.org/K18-1034/),
  [HTR for Devanāgarī](https://aclanthology.org/2025.wsc-csdh.4/).
- **Expected output.** CER delta per source and per scan quality band, plus a confusion table.
- **Research read.** Post-OCR for printed Sanskrit lexicography at scale.
- **Learner read.** Broken example citations become readable.
- **Nearest existing ID + delta.** The akshara recovery reports
  ([`docs/AKSHARA_RECOVERY_REPROBE_H8021_29.11.26.md`](https://github.com/gasyoun/kosha/blob/main/docs/AKSHARA_RECOVERY_REPROBE_H8021_29.11.26.md))
  measure crawl completeness, not correction quality; csl-corrections C4 owns post-OCR as a lane.
  This is the eval that lane lacks.
- **Data-readiness.** Scans are upstream (Cologne, CC BY-SA); needs a rights-clean sample.

### KH-07 — A graded Sanskrit lexicon predicts reading coverage better than frequency rank

- **Claim.** A CEFR-style graded syllabus built from DCS frequency plus sense frequency predicts
  held-out reading-pack coverage better than raw frequency rank (ΔAUC > 0).
- **Committed data.** `vocab-curriculum`, `kosha-lemma-frequency`, `kosha-sense-frequency`,
  `reading-pack-difficulty`, `cohort-start-chteniya-pack-freeze`
  ([`data/cohort_start_chteniya/`](https://github.com/gasyoun/kosha/tree/main/data/cohort_start_chteniya)).
  **Join key:** SLP1 lemma.
- **Method.** Coverage@N curves on held-out packs, AUC comparison with bootstrap; genre-stratified. ACL
  precedent: [EFLLex](https://aclanthology.org/L18-1140/), [NT2Lex](https://aclanthology.org/W18-0514/),
  [GerVLPro](https://aclanthology.org/2026.lrec-1.935/).
- **Expected output.** Coverage@N table per ranker, ΔAUC with CI, and the words whose rank moves most.
- **Research read.** The first CEFR-graded Sanskrit lexical resource anchored in corpus attestation.
- **Learner read.** The curriculum order that actually unlocks the next reading pack.
- **Nearest existing ID + delta.** The pedagogy wave H947 built the curriculum; no ID measures it
  against frequency. This adds the evaluation.
- **Data-readiness.** Ready.

### KH-08 — Metrical parsability filters sandhi ambiguity beyond chance

- **Claim.** Among candidate splits of a verse, the metrically parsable one is the DCS-gold split
  ≥ 60 % of the time, beyond a length-matched chance baseline.
- **Committed data.** `corpus-sandhi`, `reading-pack-metre`, `vidyut-chandas-meters`, `gita-gold-master`
  ([`data/gita/gita_gold_master.tsv`](https://github.com/gasyoun/kosha/blob/main/data/gita/gita_gold_master.tsv)).
  **Join key:** verse id + syllable sequence.
- **Method.** Precision@1 with and without the metre filter; permutation test over verses. ACL
  precedent: [Metronome](https://aclanthology.org/2024.ml4al-1.22/),
  [Graph-Based Framework for Structured Prediction in Sanskrit](https://aclanthology.org/2020.cl-4.4/).
- **Expected output.** Precision delta overall and per metre, plus the verses where metre misleads.
- **Research read.** Joint prosody–segmentation decoding with a measurable gain.
- **Learner read.** A verse-aware splitter that never offers an unmetrical split first.
- **Nearest existing ID + delta.** `EVAL_PLAN.md` G-SEG's C6 calibration rule counts ambiguous forms;
  it does not use metre. This adds the constraint and measures it.
- **Data-readiness.** Ready; metre tables committed.

---

---

_Dr. Mārcis Gasūns_
