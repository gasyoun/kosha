# H7799 — Evidence-only model / handoff backfill on legacy manifest rows (31-12-2026)

_Created: 31-12-2026 · Last updated: 31-12-2026_

_Dr. Mārcis Gasūns_

**Handoff card:** [H7799-GLM_kosha_model-backfill-legacy132_07.11.26.md](https://github.com/gasyoun/Uprava/blob/main/handoffs/H7799-GLM_kosha_model-backfill-legacy132_07.11.26.md) · **Manifest:** [data/manifest/datasets.json](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json) · **Verifier:** [tools/verify_model_backfill_legacy.py](https://github.com/gasyoun/kosha/blob/main/tools/verify_model_backfill_legacy.py).

## Before / after (live probes on `origin/main` = `cdddf7953`, 31-12-2026)

| Metric | Before (card, 07-11-2026) | Before (live, 31-12-2026) | After |
| --- | --- | --- | --- |
| Total rows | 152 | **156** | **156** (no row dropped) |
| Non-null `model` | 20 | **21** (135 null) | **138** (18 null) |
| Non-null `handoff` | 120 | **123** (33 null) | **146** (10 null) |
| Model filled of live total | 13.2 % | **13.5 %** | **88.5 %** |
| Handoff filled of live total | 78.9 % | **78.8 %** | **93.6 %** |
| Legacy set (135 null-model rows) resolved with evidence | — | 0 | **117 / 135 = 86.7 %** |

Stop-budget threshold (<30 % provable ⇒ unprovable report and stop) cleared: 86.7 % of the legacy set has a citable source. `gh pr list --repo gasyoun/kosha --state all` + `git log -- data/manifest/datasets.json` found no merged backfill PR; the only H7799-related work was the unmerged branch `origin/dot/vanya-h7799-four-provenances-20261230` (`20bdbba42`, 4 rows), which is noted as a coordination residual rather than redone wholesale.

## Method (evidence-only, no fabrication)

1. Re-parsed every `builder` string: 0 of the 135 null-model rows name an exact model directly in `builder` (the earlier H6979 `builder-parse` hits were already filled).
2. Cross-checked [Uprava handoffs](https://github.com/gasyoun/Uprava/tree/main/handoffs/archive) cards (8,197 files, indexed by `H####`) cited in the row's `handoff`, `builder`, and `notes`. Only an **exact model identifier in the card's `Model:` / `Intended executor:` / `✅ EXECUTED` / `🔵 SHIPPED` / `Registered by H####` line** was accepted; bare tier names (`Opus`, `Sonnet`, `OxAlpha`) or `A or B` ambiguity were rejected.
3. For each filled row set `model` and `provenance_source = handoff-H####` (and `handoff` where it was null and the card explicitly registered/built the row). Every other field (`rows`, `sha256`, `tier`, `license`, …) is byte-identical to `origin/main`; no row was added, dropped, or reordered.
4. 117 models filled, 23 handoffs filled, 118 rows touched (1 handoff-only: `tamil-fold` → `H4178`, whose card names no exact model).

## Checks

- `python3 tools/verify_model_backfill_legacy.py --base origin_main_datasets.json --self-test` → **PASS** (exit 0; 138/138 non-null models carry a resolving `provenance_source`; scope check green; 3 negative controls rejected missing card, null provenance, and unresolving builder).
- `python3 -m pytest -q tests/test_dataset_catalog.py tests/test_layer_sidecar.py tests/test_directory.py tests/test_freeze_release_manifest.py` → **59 passed**.

## Honest residuals (18 rows left with `model: null`)

- **Ambiguous or tier-only handoff cards:** `mw-heritage-crosswalk`, `heritage-mirror`, `heritage-forms-crosswalk-extras` (H099 says “Sonnet 5 or Opus 4.8”); `sandhi-curriculum` (H902, bare “Opus”); `sandhi-drills` (H918, bare “Sonnet”); `tamil-fold` (H4178, bare “OxAlpha” — `handoff` filled, model left null); `pwg-ls-additions-215` (H5465/H5466 cards absent).
- **No handoff/model source in builder or notes:** `mw-roots`, `mw-etymology`, `dcs-cdsl-xref`, `union-headwords`, `kosha-lemma-frequency`, `indische-sprueche`, `sundarakanda-two-tier-apparatus`, `akshara-mt-benchmark-pilot`, `reverse-dictionary-sanskrit`, `sanskritgrammar-whitney-dcs-vidyut-crosswalk`.
- **Intentional skip:** `ashtadhyayi-com-data` — `H7815` (GLM 5.3) consumed this upstream dataset as an input; attributing the upstream data to GLM would be fabrication.
- **Coordination:** unmerged parallel branch `origin/dot/vanya-h7799-four-provenances-20261230` (`20bdbba42`) backfilled 4 of the same rows; reconcile before merging that branch. Handoff card H7799 close is left to the coordinator.
