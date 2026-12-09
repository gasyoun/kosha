# ADR 0001: NLP Grounding, Deterministic WSD Folds, and Multi-Hypothesis Segmentation

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Three linguistic/NLP subsystems in `kosha` showed structural defects or low ceilings under evaluation:
1. **WSD (`scripts/wsd_core.py`)**: `fold_of_sentence` used Python's per-process randomized `hash()`, making train/test splits non-reproducible across runs, and `primary_synset` truncated multi-label `m_wordsem` annotations to the first tag.
2. **Segmentation (`app/segmenter.py`)**: Returned only top-1 `vidyut-cheda` splits (or `[]` when local `model.msgpack` is absent), with no ambiguity handling or fallback.
3. **Lexicographic generation (`articlegen_*`, `defgen_*`)**: Ungrounded LLM prompting produced 95–99% item-level hallucinations on ArticleGen and lost to MFS on WSD (`0.5433` vs `0.8433`), while `root_ok` used a 3-char substring heuristic.

## Decision

1. **Deterministic WSD & multi-label any-match**: Pin `wsd_core.fold_of_sentence` to `zlib.crc32(str(sentence_id).encode("utf-8")) % FOLD_MOD` and preserve all comma-separated `m_wordsem` synsets under any-match evaluation semantics.
2. **Multi-hypothesis segmentation with local-first Heritage fallback**: Evolve `app/segmenter.py` to return top-$K$ splits for ambiguous forms and fall back to a local Heritage lexicon/engine first, with optional UoHyd Heritage HTTP fallback gated behind an explicit environment flag.
3. **RAG-grounded generation & attested dhātu validation**: Replace ungrounded prompting with retrieval-augmented generation grounded in DCS attestations and the Cologne MW/PWG citation inventory, and validate inferred roots against attested `DhatuRoot` inventories (`data/roots/roots_frequency.tsv` and `data/e1/dhatu_crosswalk.json`).

## Consequences

- **Positive**: Reproducible WSD splits, honest multi-label evaluation, graceful degradation when `vidyut` data is absent, and verifiable dhātu/citation grounding.
- **Trade-offs**: Optional UoHyd HTTP fallback must remain strictly opt-in (off by default) to preserve offline/sandboxed runtime guarantees; multi-label any-match requires tracking full synset sets in WSD pipelines.
