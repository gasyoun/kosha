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
