# 2026-12-03 — eval/nlp: ACL field-standard metrics uplift, CONTEXT.md, ADR 0001, and RAG prompts

Added shared `scripts/_eval_metrics.py` (`fbeta`, `cohen_kappa`, `bootstrap_ci`,
`paired_comparison`) and uplifted four committed evaluation scripts
(`articlegen_score.py`, `wsd_iscls9_eval.py`, `abbrev_wsd_h6464_eval.py`,
`defgen_score.py`) plus their protocol docs with 95% bootstrap CIs, paired
sign-flip permutation tests, citation F0.5/recall, per-model hallucination
denominators, and fail-closed input SHA-256 verification. Added `CONTEXT.md`,
`docs/adr/0001-nlp-grounding-and-segmentation.md`, deterministic `zlib.crc32`
fold + multi-label `all_synsets()` in `scripts/wsd_core.py`, attested dhātu
fallback in `root_ok()`, and gold-free RAG prompt builder
`scripts/articlegen_rag_prompts.py`.

Multi-label any-match wiring (09-12-2026): added `mapped_gold_senses()` to
`wsd_core.py`; `wsd_iscls9_eval.py` and `wsd_h6048_hybrid.py` now score
LLM/MFS/hybrid picks against the full `m_wordsem` sense set instead of the
first synset only. Re-derived: ISCLS-9 llm `0.5500` / mfs `0.8467` (was
`0.5433` / `0.8433`); H6048 llm 62.7% / mfs 84.7% / hybrid 83.3%. `validate`
PASS on both lanes.

Dependency hygiene (11-12-2026): the eval/NLP scripts no longer import the
undeclared `indic_transliteration`; `wsd_core`, `articlegen_score` and
`articlegen_rag_prompts` use the canonical pinned `sanskrit_util`
transliteration instead (equivalence measured on 84k SLP1 and 20k IAST
strings). ArticleGen scores regenerated (gloss chr3/chrF2 shift ≤ 0.004,
paired p 0.009→0.022); WSD scores numerically unchanged; `validate` PASS on
both WSD lanes.
