# Gasuns Sanskrit Dictionary

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21965599.svg)](https://doi.org/10.5281/zenodo.21965599)

_Created: 02-07-2026 · Last updated: 08-11-2026_

> **Status: pre-alpha — the lookup API + UI run locally and the public
> dictionary URL is not deployed yet, but the data-hub tier already is live.**
> Phase 1 (data + API against real MW/PWG/AP90 data) is complete; the P2
> static-cache generator is built and the project's GitHub Pages tier is
> serving ([data + tools directory](https://gasyoun.github.io/kosha/directory/)
> and [features index](https://gasyoun.github.io/kosha/features/) both live).
> P3 (evidence layer), P4 (nominal + verb inflection ingest, reverse-lookup
> cascade, and the vidyut⇄Cologne comparison), and the P5 crawlable word page
> are all done — latest release
> [v0.117.17](https://github.com/gasyoun/kosha/releases/tag/v0.117.17). What remains
> for the first public **dictionary lookup** URL is MG's samskrtam.ru deploy
> step — see
> [PHASE1_PLAN.md](https://github.com/gasyoun/kosha/blob/main/PHASE1_PLAN.md)
> and [.ai_state.md](https://github.com/gasyoun/kosha/blob/main/.ai_state.md)
> for the exact resume point; no file in this repo claims to be "ready" unless
> its check actually runs.

**A translator-first Sanskrit dictionary: every major dictionary on one page,
every sense anchored to the scanned print, every word findable as it actually
appears in a text — open, API-first, versioned, citable.**

*kosha* is the working codename and deployment path (`samskrtam.ru/kosha`);
the public brand is **Gasuns Sanskrit Dictionary** — which also sidesteps the
name collision with Ambuda's `vidyut-kosha`. Naming and identity review:
[POSITIONING.md](https://github.com/gasyoun/kosha/blob/main/POSITIONING.md) ·
one-page distillation:
[POSITIONING_SUMMARY.md](https://github.com/gasyoun/kosha/blob/main/POSITIONING_SUMMARY.md).

**The org's Sanskrit data-hub.** Beyond the dictionary, kosha is the
`sanskrit-lexicon` ecosystem's canonical hub for reusable *derived* data — the
place that actually **hosts the bytes** the org's reuse catalogues point at
(MG rulings D-HUB-1..8,
[DATA_HUB_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/DATA_HUB_ROADMAP.md)).
It is a **two-tier** store:

- **Public tier** — openly-licensed assets (crosswalks, union headwords, MW
  roots, frequency layers) shipped as versioned `data-v*` GitHub Releases
  (first cut
  [data-v0.1.0](https://github.com/gasyoun/kosha/releases/tag/data-v0.1.0); Cologne-based
  datasets: [data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1)), each
  with its own stated licence and past `/publish-safety-check`. samskrtam.ru becomes the
  canonical host once MG opens the deploy gate.
- **Restricted tier** — rights-encumbered or oversize single-copy data (corpus
  alignments over published translations, the Heritage mirror, private corpora)
  backed up privately and reachable only by the project's own agents, **never
  published**.

Every canonical dataset in **either** tier has one machine-readable row in
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
— currently <!-- dataset_count_start -->**155 datasets** (133 public · 19 restricted · 3 intermediate)<!-- dataset_count_end --> — the
single source agents read to discover and fetch data; a new or changed derived
dataset ends its session with a manifest row or it does not exist for reuse.

**Sanskrit NLP data & tools directory** — the public face of that manifest and
the project's entry point for Sanskrit computational linguistics: our
downloadable datasets plus the <!-- external_tools_count_start -->**8 external stacks**<!-- external_tools_count_end --> it builds on (vidyut,
Heritage, DCS, SCL/Samsaadhanii, DharmaMitra…), each with what-each-does /
how-to-call / license. Live at
[gasyoun.github.io/kosha/directory](https://gasyoun.github.io/kosha/directory/),
rendered by
[scripts/build_directory.py](https://github.com/gasyoun/kosha/blob/main/scripts/build_directory.py)
from
[data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
+ [data/manifest/external_tools.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/external_tools.json)
(the single sources — no facts hand-copied into the page), with schema.org
`Dataset` JSON-LD per public asset.

## What it will do

Fast lookup over the [Cologne Digital Sanskrit
Dictionaries](https://www.sanskrit-lexicon.uni-koeln.de/) — Monier-Williams
(MW), the large Petersburg lexicon (PWG), and Apte 1890 (AP90) first, with the
rest of the collection to follow. Primary audience: **translators**, then
learners, then scholars.

- **Multi-dictionary view** — one headword, all dictionaries collapsed onto
  one page.
- **Scan-anchored print truth** — per-entry links to the scanned page of the
  printed edition, so the digital text is always one click from its source.
- **Meet the form, not the lemma** — diacritic-free typing (`krsna` finds
  *kṛṣṇa*), inflected-form lookup, and eventually paste-anything: a sandhied,
  compounded verse segmented at query time.
- **Evidence-graded entries** — frequency bands and attestation from the
  [Digital Corpus of Sanskrit](http://www.sanskrit-linguistics.org/dcs/):
  what a second-year should memorise vs look up and forget. A third witness,
  Sanskrit Heritage (INRIA) coverage, links out per headword: 25,140 of
  185,803 MW entries are attested in Heritage's hand-built lexicon (24,549
  anchor-resolved, 591 covered but unresolved — H345).
- **Corpus-attested sandhi tables for reading** — every recurring sandhi in a
  text, frequency-ranked with real attested examples, not a textbook's abstract
  list. The [Bhagavadgītā sandhi page](https://github.com/gasyoun/kosha/blob/main/reading/sandhi/index.html)
  ranks 161 rules over 3,412 junctions; a corpus-wide extractor
  ([`scripts/dcs_sandhi_induce.py`](https://github.com/gasyoun/kosha/blob/main/scripts/dcs_sandhi_induce.py))
  generalises it to any DCS text by inducing the rule notation (`aḥ a → o '`,
  `a a → ā`) from DCS's gold word-splits — feeding reader hover, a graded
  curriculum, and drills. Plan: [ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md).
- **Generated paradigms + a compact grammar token** modelled on Zaliznyak's
  index from the Russian lexicographic tradition.
- **Concordance program** — a Bloomfield-style portfolio of Sanskrit
  concordances, each shipped as both a citable dataset and a web viewer. Live
  so far: dictionary entry ↔ DCS corpus occurrence
  ([`/concordance/dict/`](https://github.com/gasyoun/kosha/blob/main/concordance/dict/index.html),
  74,520 asserted links) and a corpus-wide parallel-passage/repeated-verse
  concordance
  ([`/concordance/parallels/`](https://github.com/gasyoun/kosha/blob/main/concordance/parallels/index.html),
  153,045 GOOD/PARTLY links across 245 texts), with the Ṛgveda subset
  cross-linked to Marco Franceschini's digital edition of Bloomfield's 1906
  *A Vedic Concordance* (used by direct permission); a corpus-grounded Pāṇinian
  concordance
  ([`/concordance/panini/`](https://github.com/gasyoun/kosha/blob/main/concordance/panini/index.html),
  893,482 sūtra→form→locus rows); and generated-vs-attested morphology
  ([`/concordance/morphology/`](https://github.com/gasyoun/kosha/blob/main/concordance/morphology/index.html)
  — every generated paradigm cell marked attested or not against the DCS corpus,
  with the evidence behind each attestation and the forms DCS attests that the
  generator never produced). Full plan:
  [CONCORDANCE_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/CONCORDANCE_ROADMAP.md).
- **Trilingual glosses** — English (MW) · German (PWG) · Russian (pwg_ru
  translation layer) side by side; unique worldwide.
- **Offline PWA** — the static cache tier makes offline lookup nearly free.
- **Citable, not just browsable** — persistent sense-level IDs
  (`dict.L.senseN@version`), versioned data releases mirrored on Zenodo with
  DOIs; a citation from 2026 still resolves in 2036.

The formula, distilled from a twelve-platform live survey
([COMPARISON.md](https://github.com/gasyoun/kosha/blob/main/COMPARISON.md),
02-07-2026): **meyer's collapse + Heritage's morphology + DCS's evidence +
Logeion's sidebar + Cologne's corrections loop + the trilingual DE/EN/RU
layer.** No existing project occupies that intersection.

## Roadmap

**Live status roadmap:** [docs/ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP.md)
(W0 stabilization freeze active, per the
[2026–2027 plan of record](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_ARCHITECTURE_ROADMAP_2026_2027.md)).

**Roadmap verdicts, wave 2 (01-10-2026, [H5575](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H5575-OxAlpha_kosha_roadmap-verdict-w2-kosha-five-drain-first_01.10.26.md)):** [DATA_HUB_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/DATA_HUB_ROADMAP.md), [ROADMAP_INFLECT_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_INFLECT_2026_2027.md), [ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md) and [CONCORDANCE_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/CONCORDANCE_ROADMAP.md) — REFRESH (live plans); [ROADMAP_GITA_GOLD_EXTRACTION_2026.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_GITA_GOLD_EXTRACTION_2026.md) — finished, archived as a tombstone (full copy: [archive/ROADMAP_GITA_GOLD_EXTRACTION_2026.md](https://github.com/gasyoun/kosha/blob/main/archive/ROADMAP_GITA_GOLD_EXTRACTION_2026.md)).
The P1–P7 table below is **COMPLETED/SUPERSEDED historical evidence** of the
build phases that got kosha to its current pre-alpha state — kept for the
record, not the current plan.

Full plan with exit checks:
[IMPLEMENTATION_PLAN.md](https://github.com/gasyoun/kosha/blob/main/IMPLEMENTATION_PLAN.md) ·
scenarios it must serve:
[USE_CASES.md](https://github.com/gasyoun/kosha/blob/main/USE_CASES.md) (UC1–UC13).

| Phase | Deliverable | State |
|---|---|---|
| **P1** Data + API | `kosha.db` (MW+PWG+AP90) + API v1 running locally, tests green | **done** — 115/115 tests green (see [D5_MEASUREMENTS.md](https://github.com/gasyoun/kosha/blob/main/D5_MEASUREMENTS.md)) |
| **P2** Public alpha | first live URLs: static lookup on GitHub Pages + API on samskrtam.ru | **generator built** ([v0.5.0](https://github.com/gasyoun/kosha/releases/tag/v0.5.0)) — **next: MG deploy** |
| **P3** Evidence layer | DCS frequency badges, corpus example per lemma | **done** ([v0.7.0](https://github.com/gasyoun/kosha/releases/tag/v0.7.0)) |
| **P4** Forms & grammar | paste-anything segmentation, paradigm tables, grammar token | **Waves K1–K2 + E1 done** — nominal + verb inflection ingest, reverse-lookup cascade, inflection UI, and the vidyut⇄Cologne divergence comparison (90.5% agreement); K3 folded into K2b ([v0.9.0](https://github.com/gasyoun/kosha/releases/tag/v0.9.0)/[v0.10.0](https://github.com/gasyoun/kosha/releases/tag/v0.10.0), [ROADMAP_INFLECT_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_INFLECT_2026_2027.md)); E1 hybridize remainder + verb comparison queued |
| **P5** Advanced UI | the project's own UI at samskrtam.ru/kosha | **word page + D4 static head shipped** — crawlable SSR + prerender + Svelte SPA ([v0.16.0](https://github.com/gasyoun/kosha/releases/tag/v0.16.0)); **H1590** D4 head N=11,148 (10,370 pages / 184.9 MB) via `build_word_pages.py --coverage 0.95`, exit packet [docs/P5_WORD_PAGE_EXIT_PACKET.md](https://github.com/gasyoun/kosha/blob/main/docs/P5_WORD_PAGE_EXIT_PACKET.md) ([v0.91.0](https://github.com/gasyoun/kosha/releases/tag/v0.91.0)). Public URL + live Lighthouse/walkthrough still **MG deploy-gated** |
| **P6** Trilingual RU | Russian gloss layer beside DE/EN | gated on human review + rights |
| **P7** v1.0 citable | DOI'd data release, dumps, "Cite" everywhere | gated on P2+P3 |

Optimistic elapsed total to v1.0 ≈ 4–6 weeks, dominated by human-side gates
(deploys, design sign-off, translation review), not coding time.

## Licenses

| What | License | Why |
|---|---|---|
| Code | CC BY-NC 4.0 — [LICENSE.md](https://github.com/gasyoun/kosha/blob/main/LICENSE.md) | attribution required, non-commercial |
| Data from the Cologne dictionaries | CC BY-NC-SA 3.0 — [LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md) | the licence stated in the header of MW, PWG, PW, AP90 and most others |
| Other data | stated per dataset, mostly CC BY-SA 4.0 | corpus counts, reading packs, our own gold data |

## FAQ

### Using it

**Which dictionaries are included?**
MW, PWG, and AP90 first — deliberately, because their page-reference formats
are the three hardest cases, so the pipeline generalises. The lemma spine
(the union headword index, 323,422 rows) already spans the whole Cologne
collection, so further dictionaries are an ingestion task, not a redesign.

**Do I need to type diacritics?**
No. `krsna` finds *kṛṣṇa*. IAST, SLP1, and Devanagari input are all planned,
with auto-detection of the input scheme — the bar set by
sanskritdictionary.com.

**Can I paste a whole sandhied verse?**
That is the P4 flagship: query-time segmentation of sandhied, compounded,
inflected text, turning the dictionary into a reading companion. Until P4,
lookup is by headword and inflected form.

**Will it work offline?**
Yes — from P2 the static cache tier ships as a progressive web app: repeat
lookups work with no connection.

**What about Russian?**
P6 adds a Russian gloss layer beside the German and English, built on the
pwg_ru translation project. It is explicitly gated on human review of the
translated cards and on rights clarification for the Kochergina layer — it
ships when those clear, not before.

**Can I cite an entry in a paper?**
That is a founding requirement, not an afterthought: every sense has a
persistent ID (`dict.L.senseN@version`), data releases are versioned and
mirrored on Zenodo with DOIs from the first citable release, and an old
citation resolves to the exact version it named — in a browser, no tooling.

**Why do entries link to page scans?**
Because the digital text is a transcription and transcriptions drift. Every
entry links to the scanned page of the printed edition, so the print remains
the court of appeal — the same discipline the Cologne project itself follows.

### Compared to what exists

**Why another Sanskrit dictionary site?**
Because the composite doesn't exist. Each ingredient exists somewhere —
multi-dictionary collapse (michaelmeyer.fr), form lookup
(sanskritdictionary.com), morphology (Heritage/Ambuda), corpus evidence (DCS)
— but no site combines them, and none is simultaneously open-source,
API-first, versioned, and citable. The full survey is in
[COMPARISON.md](https://github.com/gasyoun/kosha/blob/main/COMPARISON.md).

**How is this different from [michaelmeyer.fr/sanskrit](https://michaelmeyer.fr/sanskrit)?**
Meyer's site is the closest thing to "Logeion for Sanskrit" — 41 dictionaries
on one page, per-sense scan links for 19 of them, remarkable speed. It is also
read-only, closed-source, and single-maintainer. This project adds the open
API, morphology, corpus evidence, the Russian layer, and citability — and
treats meyer's collapse as the bar to clear, not a rival to displace (see
[RELATIONS.md](https://github.com/gasyoun/kosha/blob/main/RELATIONS.md)).

**How is this different from [sanskritdictionary.com](https://www.sanskritdictionary.com/)?**
That site is the feature benchmark: input auto-detection, `sandhi:`/`root:`
operators, per-sense permalinks. But it is closed to programmatic use
(Cloudflare-walled) and unversioned. This project is API-first and open by
construction.

**Is this competing with Cologne / CDSL?**
No — Cologne is the substrate, not a competitor. The work runs on three
tracks: (1) correcting the source texts upstream in
[csl-orig](https://github.com/sanskrit-lexicon/csl-orig), (2) improving the
shared Cologne tooling for everyone, (3) this project — the opinionated
integration layer that doesn't belong in Cologne's conservative frontend.
Corrections found here flow back upstream.

**What about Ambuda / vidyut?**
The strongest modern neighbour, and a dependency rather than a rival: this
project consumes the [vidyut](https://github.com/ambuda-org/vidyut) toolkit
(paradigms, form lookup fallback) and never re-implements it. The public
brand "Gasuns Sanskrit Dictionary" exists partly because `vidyut-kosha`
already owns the *kosha* name in that ecosystem.

### Status & timeline

**Can I use it today?**
Not at a public URL yet. The API runs locally against real MW/PWG/AP90 data
(Phase 1 complete, 115/115 tests green) and the P2 static-cache generator is
built; the first public URL arrives once MG runs the deploy step.

**Why is the repo all Markdown?**
Deliberately. An audit of this project's earlier planning corpus found
fabricated figures (invented latency numbers, wrong attributions), and the
lesson became policy: plan first, write the quality gates before the code
([EVAL_PLAN.md](https://github.com/gasyoun/kosha/blob/main/EVAL_PLAN.md)),
enumerate the risks
([RISKS.md](https://github.com/gasyoun/kosha/blob/main/RISKS.md)), and never
mark anything done without a runnable artifact. The planning layer was
finished and released as
[v0.2.0](https://github.com/gasyoun/kosha/releases/tag/v0.2.0) before the
first real line of application code.

**When will something be usable?**
P1 (data + API, local) is done. The P2 static-cache generator is built; the
first public URLs come as soon as MG runs the deploy step. The optimistic path
to a citable v1.0 is 4–6 weeks from there, and the long poles are human gates,
not code.

### Licensing & reuse

**Can I use the data?**
Yes, with attribution and share-alike. Data derived from the Cologne
dictionaries is CC BY-NC-SA 3.0, so not for commercial use: that is what the
dictionary headers state. Most other datasets are CC BY-SA 4.0. Each
dataset's licence is in
[`datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
and on the directory page.

**Why do code and data have different licences?**
Because they have different sources. Data takes the terms of what it was
derived from; the code is original work under CC BY-NC 4.0, free for
scholarship and teaching, commercial use by permission.

**Can I self-host it?**
Yes — the architecture is local-first by contract (everything builds and runs
on one machine; deployment is a copy step). The server reference
(systemd/nginx/cron) is
`KOSHA_DEPLOYMENT.md`.

## For contributors & agents

Everything below is the engineering spine. All product and architecture
decisions are **locked — do not re-litigate**; the documents are the contract.

> **Running the pipeline?** Start from the operator runbook —
> [docs/PIPELINE_OPERATOR_RUNBOOK.md](https://github.com/gasyoun/kosha/blob/main/docs/PIPELINE_OPERATOR_RUNBOOK.md):
> stage order, per-stage verification, failure symptoms, deploy classes,
> release rituals, the never-touch list.

### Build rule: reuse-first

kosha is **glue over existing ecosystem assets**, not a rebuild. Canonical
inputs — consume, never regenerate:

| Concern | Owned by | What we consume |
|---|---|---|
| Lemma spine | [union_headwords.tsv](https://github.com/gasyoun/SanskritLexicography/blob/master/HeadwordLists/union/union_headwords.tsv) | 323,422 rows, `slp1/iast/n_dicts/dicts/gender` |
| Dict entry text | [csl-orig](https://github.com/sanskrit-lexicon/csl-orig) / CDSL downloads | per-dict source, `<L>`/`<k1>`/`<pc>` keyed; **csl-sqlite releases are the primary entry source**, text parse is fallback |
| Existing dict API | [csl-apidev](https://github.com/sanskrit-lexicon/csl-apidev) (C-SALT **Kosh** API, `api1/salt_*.php`) + [csl-websanlexicon](https://github.com/sanskrit-lexicon/csl-websanlexicon) (`getword`/`servepdf`/`serveimg`) | endpoints + patterns; kosha builds *on*, not beside — Salt reuse is **required**. `/dicts/*` is the [strict §9 projection](https://github.com/gasyoun/kosha/blob/main/docs/DECISION_H2768_SALT_FACE_EXTENSION_CONTRACT.md); `/api/v1` retains `kosha` |
| Scan links | [ls_resolver.py](https://github.com/gasyoun/SanskritLexicography/blob/master/RussianTranslation/src/ls_resolver.py) | Cologne scan URL resolution (port of csl-app `ls_service.dart`) |
| Form → lemma | [RussianTranslation/glossary/](https://github.com/gasyoun/SanskritLexicography/tree/master/RussianTranslation/glossary) | DCS + vidyut.kosha fallback, 86.6 % token coverage — no live Sanskrit Heritage calls |
| Transliteration | sanskrit-util (Py + JS) | IAST ⇄ SLP1 ⇄ Devanagari — no transcoder #63 |
| Corpus evidence | `corpus_lexicon.jsonl` (RussianTranslation/src) | 1.09 M aligned Sa→Ru pairs (Phase 4) |

Per-dict `<pc>` ground truth (02-07-2026 audit — a naive comma-split parser
fails on 2 of 3): MW `720,1` = page,column, single volume · PWG `1-0001` =
volume-page, hyphen, 7 volumes · AP90 `0001-a` = page-column-letter.

### Architecture (decided)

- **API tier**: FastAPI + SQLite (single `kosha.db`) on samskrtam.ru
  (`/kosha/api/…`).
- **Static tier**: precomputed top-N lemma cache on this repo's GitHub Pages,
  cache-first JS with API fallback.
- **A1–A4 contract** ([ARCHITECTURE.md](https://github.com/gasyoun/kosha/blob/main/ARCHITECTURE.md)):
  raw-markup storage + ported transforms · `dict.L.senseN@version` sense IDs ·
  local-first, M.G. deploys · execution by a Sonnet/Opus session.
- Builds never call live third-party services (RISKS R12); Heritage
  integration, when it comes, uses the UoHyd mirror (Inria host is
  bot-walled).
- Repo `vX.Y.Z` tags and `data_version` are **separate tracks**; sense
  citations pin to the latter.

### Ground rules

- **No ✅ without an artifact.** A phase or task is done when its exit check
  runs green, not when its code exists. Gates live in
  [EVAL_PLAN.md](https://github.com/gasyoun/kosha/blob/main/EVAL_PLAN.md)
  (start at §0, the anti-gaming rules).
- **Model provenance**: every session records the model tier + exact version
  that did the work.
- **Changelog discipline**: SemVer, Keep-a-Changelog; every changelog edit
  promotes `[Unreleased]` to the next version + tag + GitHub release in the
  same pass.
- **Session state** lives in
  [.ai_state.md](https://github.com/gasyoun/kosha/blob/main/.ai_state.md);
  open decisions (update cadence, latency SLO, etymology depth) get settled
  with real measurements at the end of Phase 1, recorded in
  [KOSHA_DECISIONS_NEEDED.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DECISIONS_NEEDED.md)
  (D5 settled the first three — see
  [D5_MEASUREMENTS.md](https://github.com/gasyoun/kosha/blob/main/D5_MEASUREMENTS.md)).

### Document map

| In this repo | What it holds |
|---|---|
| [docs/ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP.md) | **the sole live roadmap** — thin pointer to the twelve-month portfolio below |
| [ARCHITECTURE.md](https://github.com/gasyoun/kosha/blob/main/ARCHITECTURE.md) | A1–A4 contract, SQLite DDL, API v1, Salt max-reuse rules; points to the integrated platform architecture below |
| [docs/PLAN_KOSHA_ARCHITECTURE_ROADMAP_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/PLAN_KOSHA_ARCHITECTURE_ROADMAP_2026_2027.md) | 2026–2027 architecture/roadmap plan of record: 23 rulings, W0 freeze, Claude-only execution, and autonomy contract |
| [docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md) · [docs/ARCHITECTURE_KOSHA_PLATFORM.md](https://github.com/gasyoun/kosha/blob/main/docs/ARCHITECTURE_KOSHA_PLATFORM.md) | Twelve-month W0–W4 portfolio and modular target architecture |
| [PHASE1_PLAN.md](https://github.com/gasyoun/kosha/blob/main/PHASE1_PLAN.md) | D1–D5 work order — **the next thing to execute** |
| [IMPLEMENTATION_PLAN.md](https://github.com/gasyoun/kosha/blob/main/IMPLEMENTATION_PLAN.md) | P1–P7 full plan with exit checks |
| [EVAL_PLAN.md](https://github.com/gasyoun/kosha/blob/main/EVAL_PLAN.md) | quality gates, anti-gaming rules, T-UC1…T-UC13 acceptance tests — **lookup-service gates only**; the research eval line is the protocols below |
| [docs/DEFGEN_MW_GLOSS_EVAL_PROTOCOL.md](https://github.com/gasyoun/kosha/blob/main/docs/DEFGEN_MW_GLOSS_EVAL_PROTOCOL.md) · [docs/DEFGEN_HERITAGE_SECOND_REFERENCE_EVAL.md](https://github.com/gasyoun/kosha/blob/main/docs/DEFGEN_HERITAGE_SECOND_REFERENCE_EVAL.md) | definition-generation + gloss-grounded WSD benchmark: frozen 500-headword MW sample, 5 arms, gated LLM judge (H730/H752/H972) — plus Huet's French glosses as an **independent second reference** on the 333-item overlap, which shows the arm ranking is reference-invariant and the MW-familiarity premium small (H2408). Read before quoting any defgen number: MW 1899 is in pretraining data, so these measure reproduction + grounding |
| [docs/ARTICLEGEN_COLOGNE_EVAL_PROTOCOL.md](https://github.com/gasyoun/kosha/blob/main/docs/ARTICLEGEN_COLOGNE_EVAL_PROTOCOL.md) | article-generation eval (H6253): 105 A55-union headwords × GLM/DeepSeek, full articles scored against Cologne MW gold on gloss/examples/citations/root, with a hallucination taxonomy and an MG-labeled 5-article canary (INCONCLUSIVE until filled). Distinct from the gloss-only defgen line above |
| [USE_CASES.md](https://github.com/gasyoun/kosha/blob/main/USE_CASES.md) | UC1–UC13 scenarios mapped to phases |
| [RISKS.md](https://github.com/gasyoun/kosha/blob/main/RISKS.md) | R1–R12 pre-mortem, citability commitments |
| [RELATIONS.md](https://github.com/gasyoun/kosha/blob/main/RELATIONS.md) | ecosystem diplomacy — Meyer, Cologne, Ambuda, C-SALT |
| [POSITIONING.md](https://github.com/gasyoun/kosha/blob/main/POSITIONING.md) · [POSITIONING_SUMMARY.md](https://github.com/gasyoun/kosha/blob/main/POSITIONING_SUMMARY.md) | identity, audience, the UI decision |
| [COMPARISON.md](https://github.com/gasyoun/kosha/blob/main/COMPARISON.md) | 12-platform live survey (02-07-2026) with feature matrix |
| [D5_MEASUREMENTS.md](https://github.com/gasyoun/kosha/blob/main/D5_MEASUREMENTS.md) · [KOSHA_DECISIONS_NEEDED.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DECISIONS_NEEDED.md) | D5 measurement report + the SLO/cadence/cache-N decisions it settled |
| [DATA_HUB_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/DATA_HUB_ROADMAP.md) · [data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json) | data-hub rulings D-HUB-1..8, two-tier phases P-D0..P-D6, and the machine-readable dataset manifest agents read |
| [CONCORDANCE_ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/CONCORDANCE_ROADMAP.md) | 1-year concordance program (dict↔corpus, parallel-passage, morphology audit, Pāṇinian sūtra↔corpus) — schema, build order, open `@DECIDE`s |
| [SANDHI_PROGRAMME.md](https://github.com/gasyoun/kosha/blob/main/SANDHI_PROGRAMME.md) | **the sandhi programme hub** — what exists & how to use it: inducer (96.3 % gold), 17-text corpus, A/B/C splitter bake-off (method C ≫ B), teaching surfaces, datasets, scripts, rebuild steps, cross-repo consumers |
| [ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.md) · [.meta.md](https://github.com/gasyoun/kosha/blob/main/ROADMAP_CORPUS_SANDHI_PEDAGOGY_2026_2027.meta.md) | corpus-wide sandhi extraction for pedagogy — DCS junction-rule inducer (mode 1 edge + mode 2 MWT coalescence), A/B/C split-method bake-off, per-text + merged tables, four teaching surfaces |
| [docs/PIPELINE_OPERATOR_RUNBOOK.md](https://github.com/gasyoun/kosha/blob/main/docs/PIPELINE_OPERATOR_RUNBOOK.md) | operator runbook: stage order, per-stage verification, deploy classes, release rituals, never-touch list |
| [docs/SANSKRITABHYAS_VERB_VERIFICATION_2026-10-18.md](https://github.com/gasyoun/kosha/blob/main/docs/SANSKRITABHYAS_VERB_VERIFICATION_2026-10-18.md) | external check on our present-system verb forms against sanskritabhyas.in — live URL grammar (`/<slug>-Conjugation`, ten lakāras), join contract, browser-console grabber, and the AGREE/DIFF comparator [`scripts/sanskritabhyas_compare.py`](https://github.com/gasyoun/kosha/blob/main/scripts/sanskritabhyas_compare.py); gaṇas 2/3/5/7/8/9 are a coverage census, not diffs |
| [CHANGELOG.md](https://github.com/gasyoun/kosha/blob/main/CHANGELOG.md) | SemVer history |

| In [SanskritLexicography](https://github.com/gasyoun/SanskritLexicography) | What it holds |
|---|---|
| `KOSHA_FOLDER_SETUP.md` | post-audit truth doc, meta-decisions M1–M4 |
| `KOSHA_REFERENCE_ANALYSIS.md` | feature-by-feature reference-site analysis |
| `KOSHA_DEPLOYMENT.md` | samskrtam.ru deployment reference (systemd/nginx/cron) |

> The application deliberately lives outside SanskritLexicography (a
> data/research workspace whose charter forbids source code — meta-decision
> M2). This repo's GitHub Pages will host the static cache tier (M4). Treat
> the older planning docs' timeline/latency/cadence figures as historical;
> each carries a triage banner saying so — trust only the dated live survey.

### Lineage

Böhtlingk–Roth → Monier-Williams → Cologne digitization (1994–) → correction
infrastructure (csl-orig) → API-ification (Kosh/C-SALT) → **integration =
this project**. It writes no dictionary content and corrects nothing at
source; it adds the join + access layer — the public face of a decade of
private plumbing (union headwords, pwg_ru, frequency bands, the Zaliznyak
index, the scan resolver).

---

_Dr. Mārcis Gasūns_
