# CLAUDE.md

`kosha` (Gasuns Sanskrit Dictionary) is a translator-first Sanskrit dictionary web service over Cologne Digital Sanskrit Dictionaries (MW, PWG, AP90 first) with scan-anchored, sense-level citability. See [README.md](https://github.com/gasyoun/kosha/blob/main/README.md) and [`.ai_state.md`](https://github.com/gasyoun/kosha/blob/main/.ai_state.md) for current status, and [`docs/ROADMAP.md`](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP.md) / `IMPLEMENTATION_PLAN.md` for what is buildable next.

## Core commands & pointers

- **Runbook:** [docs/PIPELINE_OPERATOR_RUNBOOK.md](https://github.com/gasyoun/kosha/blob/main/docs/PIPELINE_OPERATOR_RUNBOOK.md) (stage order, deploy classes, release rituals).
- **Dev server:** copy `.env.example` → `.env`, then `uvicorn app.main:app --reload --port 8000`.
- **Tests:** `pytest`
- **Build stages:** declared in [`src/kosha/build/stages.py`](https://github.com/gasyoun/kosha/blob/main/src/kosha/build/stages.py) (`python scripts/build_db.py --plan` to inspect, `--profile fixture` for fixture tier). Do not add a stage by editing the CLI — add it to the registry.
- **Sandhi:** methods manual in [docs/SANDHI_METHODS_DEEP_MANUAL.md](https://github.com/gasyoun/kosha/blob/main/docs/SANDHI_METHODS_DEEP_MANUAL.md); hub inventory in [SANDHI_PROGRAMME.md](https://github.com/gasyoun/kosha/blob/main/SANDHI_PROGRAMME.md).
- **Decisions & risks:** `KOSHA_DECISIONS_NEEDED.md` (open `@DECIDE` items), `RISKS.md`, `EVAL_PLAN.md`.

## Irreducible domain hazards & conventions

- **Maximum-reuse rules:** check [SHARED_CODE.md](https://github.com/gasyoun/github-spine/blob/main/SHARED_CODE.md) and [PROJECT_INTERLINKS.md](https://github.com/gasyoun/Veche/blob/main/PROJECT_INTERLINKS.md) before adding a new transcoder, normalizer, or crosswalk builder.
- **Salt public-face split (H2768):** `/dicts/*` projects to the six C-SALT fields plus `csl`; `/api/v1`, cards, and SSR retain `kosha`. Changing either face requires updating [docs/DECISION_H2768_SALT_FACE_EXTENSION_CONTRACT.md](https://github.com/gasyoun/kosha/blob/main/docs/DECISION_H2768_SALT_FACE_EXTENSION_CONTRACT.md), the profile-derived key fixture, and the shared-field parity test in the same PR.
- **Licensing is two-tier:** code is CC BY-NC 4.0 (`LICENSE.md`); data is licensed per manifest row (`LICENSE-DATA.md`): a row holding Cologne dictionary data takes the licence in that dictionary's csl-orig header (CC BY-NC-SA 3.0 for most), other rows are normally CC BY-SA 4.0.
- **P5 static head (D4 / H1590):** `docs/w/` and `docs/browse/` are gitignored and deployed out-of-band by MG. Changing the head selector or page template requires re-running `python scripts/build_word_pages.py --coverage 0.95` and refreshing `docs/ARCHITECTURE_KOSHA_CONCORDANCE_Q3.md` §6 in the same PR.
- **Frozen defgen eval set:** `data/eval/defgen/frozen_sample.tsv`, `attestations.jsonl`, `gen_*.jsonl`, `judge_*.jsonl` are byte-stable by design (H730/H752). Re-score freely; never rewrite in place.
- **Eval-data sync rules (defgen):**
  - Never copy Heritage French gloss text into this repo (`heritage_dico_gloss` is LGPLLR / `tier=restricted`).
  - Adding or re-scoring an arm requires updating BOTH protocol docs ([MW](https://github.com/gasyoun/kosha/blob/main/docs/DEFGEN_MW_GLOSS_EVAL_PROTOCOL.md), [Heritage second reference](https://github.com/gasyoun/kosha/blob/main/docs/DEFGEN_HERITAGE_SECOND_REFERENCE_EVAL.md)) and `data/manifest/datasets.json` in the same PR.
  - Never quote a defgen number without its caveat: MW 1899 is in pretraining data (measures reproduction + grounding), and the human-scored subsample is still owed before any paper-grade claim.

## Routing & memory

- **FINDINGS:** infra/process → [Veche/FINDINGS.md](https://github.com/gasyoun/Veche/blob/main/FINDINGS.md); Sanskrit-data → [SanskritLexicography/FINDINGS.md](https://github.com/gasyoun/SanskritLexicography/blob/master/FINDINGS.md).
- **Operational hazards:** [Uprava DANGER_FACTS.md](https://github.com/gasyoun/Veche/blob/main/DANGER_FACTS.md) (org-private) and [AGENTS.md](https://github.com/gasyoun/kosha/blob/main/AGENTS.md) (public-safe subset).
- **Agent skills:** [issue-tracker.md](https://github.com/gasyoun/kosha/blob/main/docs/agents/issue-tracker.md) · [triage-labels.md](https://github.com/gasyoun/kosha/blob/main/docs/agents/triage-labels.md) · [domain.md](https://github.com/gasyoun/kosha/blob/main/docs/agents/domain.md).
- **Memory store:** [`.claude/projects/kosha/memory/`](https://github.com/gasyoun/kosha/tree/main/.claude/projects/kosha/memory).

_Dr. Mārcis Gasūns_
