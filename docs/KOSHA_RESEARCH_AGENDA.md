# KOSHA_RESEARCH_AGENDA.md

_Created: 12-12-2026 · Last updated: 12-12-2026_

## What this is

The repo-anchored research-agenda memo and spec for **kosha**, the org's Sanskrit data-hub and
dictionary platform. It answers the five standing questions of the `/dh-memo` contract, grounded
on the committed tree at `origin/main` `7923ccd3f` (fetched 12-12-2026), and it is **memo-only**:
every item ends in a spec and a future starter line, never in a half-built pipeline.

- **Q1** new testable hypotheses → §2 · **Q2** visualisations → §3 · **Q3** reuse from non-Cologne
  dictionary repos → §4 and §5 · **Q4** new sections mining committed layers → §5 ·
  **Q5** ACL-Anthology methods → §4.

**Provenance.** Authored by **SubQ Savant 1.4 Free** (`subq-savant-1.4-free` on `opencode-go`),
12-12-2026, via `/dh-memo`. Ground truth read in Phase 0, not trusted from a brief: the
manifest [`data/manifest/datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
(155 datasets: 133 public · 19 restricted · 3 intermediate), the SQLite floors in
[`data/census/ingest_census.json`](https://github.com/gasyoun/kosha/blob/main/data/census/ingest_census.json),
the sandhi programme [`SANDHI_PROGRAMME.md`](https://github.com/gasyoun/kosha/blob/main/SANDHI_PROGRAMME.md),
the evaluation gates [`EVAL_PLAN.md`](https://github.com/gasyoun/kosha/blob/main/EVAL_PLAN.md), and
the shipped eval protocols
[`docs/ISCLS9_B3_WSD_GOLD_EVAL.md`](https://github.com/gasyoun/kosha/blob/main/docs/ISCLS9_B3_WSD_GOLD_EVAL.md),
[`docs/DEFGEN_MW_GLOSS_EVAL_PROTOCOL.md`](https://github.com/gasyoun/kosha/blob/main/docs/DEFGEN_MW_GLOSS_EVAL_PROTOCOL.md),
[`docs/ARTICLEGEN_COLOGNE_EVAL_PROTOCOL.md`](https://github.com/gasyoun/kosha/blob/main/docs/ARTICLEGEN_COLOGNE_EVAL_PROTOCOL.md).
Reuse assets were globbed in the owning repo on this machine, never asserted from memory.

**Registry note (needed for the nearest-ID field).** kosha has no `docs/HYPOTHESIS_INDEX.md`; the
nearest hypothesis registry is the org log
[`QUESTIONS_LOG.md`](https://github.com/gasyoun/Uprava/blob/main/QUESTIONS_LOG.md) (T-/R- rows) plus
this repo's own eval protocols. Proposed kosha hypothesis IDs below are `KH-01`…`KH-08`; the first
build item in §6 is a `docs/HYPOTHESIS_INDEX.md` so they stop living in prose.

---

## 1. Executive summary

Five highest-leverage moves, one line each, tagged by priority layer.

1. **[research]** Ship a gold-scored, multi-label WSD benchmark with a retrieval baseline next to
   the existing LLM and MFS arms (KH-01) — the data is committed, and the honest negative already
   stands ([`docs/ISCLS9_B3_WSD_GOLD_EVAL.md`](https://github.com/gasyoun/kosha/blob/main/docs/ISCLS9_B3_WSD_GOLD_EVAL.md):
   LLM 0.5500 vs MFS 0.8467 on n = 300).
2. **[research]** Release a held-out-text sandhi benchmark from the 41-text induced rule corpus
   (KH-02) — 13,012 rule rows and ~708k junctions already exist with zero rights friction
   ([`data/sandhi/corpus_sandhi.tsv`](https://github.com/gasyoun/kosha/blob/main/data/sandhi/corpus_sandhi.tsv)).
3. **[learner]** Turn the vocabulary curriculum into a measured graded lexicon (KH-07) against
   CEFR-style construction methods, so "learn N → read X %" becomes a published coverage curve,
   not a claim ([`data/frequency/lemma_frequency.tsv`](https://github.com/gasyoun/kosha/blob/main/data/frequency/lemma_frequency.tsv),
   83,277 lemmas).
4. **[diachronic]** Draw the first sense-era timeline over the committed dating buckets (KH-04,
   §3 KV-01) — first-attestation eras already ship with their caveat
   ([`data/dating/README.md`](https://github.com/gasyoun/kosha/blob/main/data/dating/README.md)).
5. **[infrastructure]** Register the hypotheses and the ACL crosswalk durably: a kosha
   `docs/HYPOTHESIS_INDEX.md` plus one `/findings-append` classification of the §4 crosswalk, so
   the next session cites instead of re-deriving.

---

## Memo map (the file is split to respect the 20 KB token-size gate)

Each part keeps the section numbers referenced from the others.

- [01-hypotheses.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA/01-hypotheses.md) — §2, KH-01…KH-08.
- [02-visualisations.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA/02-visualisations.md) — §3, KV-01…KV-07.
- [03-acl-crosswalk.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA/03-acl-crosswalk.md) — §4, the 20-row method table.
- [04-layer-sections.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA/04-layer-sections.md) — §5, KL-1…KL-7.
- [05-backlog-and-deferred.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_RESEARCH_AGENDA/05-backlog-and-deferred.md) — §6 backlog, §7 deferred.

---

_Dr. Mārcis Gasūns_
