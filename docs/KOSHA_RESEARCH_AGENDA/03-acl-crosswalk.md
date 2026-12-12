# KOSHA_RESEARCH_AGENDA — Part 3: ACL-Anthology method crosswalk

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Part of the [KOSHA_RESEARCH_AGENDA](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA.md) memo; the index carries the executive summary._

## 4. ACL-Anthology method crosswalk

Real, live-verified Anthology links only; the org survey
[`ACL_METHOD_OPPORTUNITIES_SANSKRIT_2026.md`](https://github.com/gasyoun/Uprava/blob/main/ACL_METHOD_OPPORTUNITIES_SANSKRIT_2026.md)
was reused where it covers the ground, and new searches filled the kosha-specific gaps. "Now"
means the committed dataset exists today; "Derive" means a net-new derivation is needed first.

| # | Method | ACL paper(s) | Committed dataset + join key | Enables | Nearest repo thing (gap delta) | State |
|---|---|---|---|---|---|---|
| 1 | WSD from lexicographic definitions | [2026.iscls-1.2](https://aclanthology.org/2026.iscls-1.2/) | `mw-sense-dcs-join`; lemma#sense_ord | KH-01 | ISCLS-9 B3 eval (LLM vs MFS only) — adds retrieval | Now |
| 2 | Multi-label WSD evaluation | [2021.eacl-main.286](https://aclanthology.org/2021.eacl-main.286/), [U03-1011](https://aclanthology.org/U03-1011/), [RoDEval](https://aclanthology.org/2025.emnlp-main.864/) | DCS `m_wordsem` multi-label gold; token id | KH-01 | any-match re-derivation 09-12-2026 — adds graded metrics | Now |
| 3 | Neural sandhi splitting | [D18-1530](https://aclanthology.org/D18-1530/), [D18-1295](https://aclanthology.org/D18-1295/), [2019.icon-1.12](https://aclanthology.org/2019.icon-1.12/), [2025.winlp-main.35](https://aclanthology.org/2025.winlp-main.35/) | `corpus-sandhi`; rule notation | KH-02 | A/B/C splitter bake-off — adds held-out-text benchmark | Now |
| 4 | Sandhi benchmark corpora | [L18-1712 (SandhiKosh)](https://aclanthology.org/L18-1712/), [L18-1264](https://aclanthology.org/L18-1264/) | `corpus-sandhi`, `gita-sandhi` | KH-02 | Gītā 161 hand rules — 13,012 rules at release scale | Now |
| 5 | Compound segmentation | [2026.iscls-1.6](https://aclanthology.org/2026.iscls-1.6/), [C16-1048](https://aclanthology.org/C16-1048/), [SanskritShala](https://aclanthology.org/2023.acl-demo.10/) | `dcs-compound-dictionary`; compound string | KH-02 extension | sandhi/compound programme — isolated-compound eval | Now |
| 6 | Dictionary citation modelling (TEI / OntoLex-FrAC) | [2024.lrec-main.1084](https://aclanthology.org/2024.lrec-main.1084/) | entry `<ls>` citations; entry id | §5 KL-4 | Salt facade; OntoLex export is csl-standards boundary | Now |
| 7 | Quotation extraction from dictionaries | [2026.lt4hala-1.5](https://aclanthology.org/2026.lt4hala-1.5/) | `pwg-ls-counts`, `indische-sprueche`; citation label | §5 KL-4 | Bloomfield RV concordance — adds PWG quotation corpus | Now |
| 8 | Treebank ↔ WordNet formula study | [2020.lrec-1.632](https://aclanthology.org/2020.lrec-1.632/), [2023.gwc-1.16](https://aclanthology.org/2023.gwc-1.16/) | `parallel-passage-concordance`; verse id | KV-05 | parallel concordance page — adds formula/sense layer | Now (SWN asset unverified → Deferred) |
| 9 | CEFR graded lexicons | [L18-1140](https://aclanthology.org/L18-1140/), [W18-0514](https://aclanthology.org/W18-0514/), [2026.lrec-1.935](https://aclanthology.org/2026.lrec-1.935/) | `vocab-curriculum`, `kosha-lemma-frequency`; SLP1 lemma | KH-07 | pedagogy wave H947 — adds evaluation | Now |
| 10 | Metrical analysis / prosody-aware decoding | [2024.ml4al-1.22](https://aclanthology.org/2024.ml4al-1.22/), [Pingala](https://aclanthology.org/2026.findings-aacl.132/), [2020.cl-4.4](https://aclanthology.org/2020.cl-4.4/) | `reading-pack-metre`, `vidyut-chandas-meters`; verse id | KH-08 | metre-in-reading integration (H951) — adds segmentation constraint | Now |
| 11 | Computational etymology | [2020.lrec-1.397](https://aclanthology.org/2020.lrec-1.397/) | `mw-etymology`, the lineage layer; SLP1 lemma | §5 KL-2 | `gita-etymology` — adds predictive check | Now |
| 12 | Lexicon-aware OCR post-correction | [2021.tacl-1.76](https://aclanthology.org/2021.tacl-1.76/), [K18-1034](https://aclanthology.org/K18-1034/) | `pwg-scan-index-campaign`; (dict,L,page,col) | KH-06 | akshara recovery (crawl completeness) — adds correction eval | Now |
| 13 | Graded / soft sense labels | [S12-1027](https://aclanthology.org/S12-1027/), [L16-1267](https://aclanthology.org/L16-1267/) | `kosha-sense-frequency`; lemma#sense_ord | KH-01 | 2-model agreement pilot (κ 0.706) — adds graded labels | Now |
| 14 | LLM-as-judge gates | [JUDGE-BENCH 2025.acl-short.20](https://aclanthology.org/2025.acl-short.20/), [replace-vs-augment](https://aclanthology.org/2025.acl-long.782/) | defgen/articlegen judge runs; item id | eval hardening | judge~chrF gates already in the protocols | Now |
| 15 | Inter-annotator agreement | [Artstein & Poesio 2008](https://aclanthology.org/J08-4004/) | `selective-risk` adjudication files; item id | KH-05 | selective-risk reports — adds the κ gate to alignment | Now |
| 16 | Lexical semantic change detection | [2020.semeval-1.1](https://aclanthology.org/2020.semeval-1.1/), [2026.lchange-1.13](https://aclanthology.org/2026.lchange-1.13/), [2026.lrec-1.81](https://aclanthology.org/2026.lrec-1.81/) | per-period DCS vectors (VisualDCS) + `kosha-lemma-frequency`; lemma × period | KH-04 | R2608-01-adjacent; VisualDCS owns the derivation | Derive |
| 17 | Bilingual lexicon induction | [TIAD 2022](https://aclanthology.org/2022.gwll-1.4/), [Körber et al. 2026](https://aclanthology.org/2026.starsem-conference.18/) | `sa-ru-glossary` (restricted), `ru-gloss-layer`; SLP1 lemma | §5 KL-6 | RU lane H1278 — blocked on the RU rights ruling | Derive + rights |
| 18 | Definition generation | [2025.emnlp-main.1321](https://aclanthology.org/2025.emnlp-main.1321/), [LM-Lexicon 2026.eacl-long.1](https://aclanthology.org/2026.eacl-long.1/) | defgen frozen 500; SLP1 lemma | KH-01 sibling | H730/H972/H2408 already run it — no new lane | Now |
| 19 | Dictionary example generation | [2024.naacl-long.194](https://aclanthology.org/2024.naacl-long.194/), [2024.alta-1.5](https://aclanthology.org/2024.alta-1.5/) | DCS attestation sentences; sentence id | §5 KL-1 | Gītā reading packs use examples, none selected by GDEX-style criteria | Derive |
| 20 | Sanskrit corpus consolidation | [Sanskrit Travelogue 2026.lrec-1.535](https://aclanthology.org/2026.lrec-1.535/) | `corpus-lexicon` (1,093,391); text id | §5 KL-7 | our corpus ingest layer exists; method adds dedup/metadata audit | Derive |

**What to adopt first and why.** Adopt row 2 (multi-label WSD metrics) first: it costs one
offline script over already-committed per-item files and immediately re-scores the existing arms
without a new model call. Row 3 (held-out sandhi benchmark) second: the corpus is the largest
rights-clean asset in the repo and the benchmark is a release, not a research gamble. Row 9
(graded lexicon) third: it is the only row that upgrades a learner surface with the same script
that validates it. Rows 16, 17 and 19 wait on derivations or rights and are routed in §7.

---

---

_Dr. Mārcis Gasūns_
