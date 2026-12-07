# Article generation vs Cologne gold — metrics report

_Created: 18-11-2026 · Last updated: 03-12-2026_

**Executed under H6253 by Hy4 flash Free (`opencode-go/hy4-flash-free`);
filename tier OxAlpha retained as provenance (H3688).**

**Sample:** 100 main headwords × 2 models + 5 MG-canary rows.
Reference = frozen Cologne MW v02 gold; negative class = mutated wrong article.

## Metrics (main split, with 95% paired bootstrap CIs, n=100, 2,000 resamples, seed=6253)

| Metric | GLM 5.3 Flash [95% CI] | DeepSeek 4.1 Flash [95% CI] | Δ (GLM − DS) | p (two-sided) |
|---|---:|---:|---:|---:|
| Gloss token F1 | 0.1437 [0.1231, 0.1663] | 0.1470 [0.1266, 0.1699] | -0.0032 | 0.7806 |
| Gloss char-3 F1 | 0.1303 [0.1111, 0.1509] | 0.1541 [0.1322, 0.1772] | -0.0238 | 0.0090 |
| Gloss chrF2 (0–1) | 0.1668 [0.1517, 0.1824] | 0.1989 [0.1815, 0.2175] | -0.0321 | 0.0005 |
| Example F1 | 0.1923 [0.1257, 0.2667] | 0.1017 [0.0567, 0.1517] | +0.0907 | 0.0045 |
| Example recall | 0.2146 [0.1379, 0.2996] | 0.1333 [0.0733, 0.2000] | +0.0813 | 0.0280 |
| Citation attestation (Cologne inventory) | 0.5800 [0.4800, 0.6800] | 0.7433 [0.6667, 0.8183] | -0.1633 | 0.0115 |
| Citation gold-entry precision | 0.1017 [0.0550, 0.1600] | 0.0767 [0.0417, 0.1150] | +0.0250 | 0.3723 |
| Citation gold-entry recall | 0.0967 [0.0483, 0.1550] | 0.1117 [0.0600, 0.1700] | -0.0150 | 0.6787 |
| Citation gold-entry F1 | 0.0934 [0.0498, 0.1457] | 0.0858 [0.0475, 0.1283] | +0.0076 | 0.7901 |
| Citation gold-entry F0.5 | 0.0968 [0.0512, 0.1517] | 0.0790 [0.0435, 0.1190] | +0.0177 | 0.4933 |
| Root–headword ok | 0.9700 [0.9300, 1.0000] | 0.9800 [0.9500, 1.0000] | -0.0100 | 1.0000 |
| Gloss present | 1.0000 | 1.0000 | — | — |
| Examples present | 1.0000 | 1.0000 | — | — |

Parse failures: GLM 0 · DeepSeek 0

## Hallucination / harm rates (per model, with explicit denominators)

| Failure mode | Denominator | GLM 5.3 Flash | DeepSeek 4.1 Flash | Pooled |
|---|---|---:|---:|---:|
| `example_not_in_gold` | generated examples (GLM 213, DS 218) | 172 (80.8%) | 195 (89.5%) | 389 |
| `citation_not_in_entry` | generated citations (GLM 79, DS 176) | 62 (78.5%) | 127 (72.2%) | 201 |
| `unattested_citation` | generated citations (GLM 79, DS 176) | 3 (3.8%) | 34 (19.3%) | 41 |
| `root_headword_mismatch` | main items (n=100/model) | 3 (3.0%) | 2 (2.0%) | 6 |
| Items with ≥1 hallucination | main items (n=100/model) | 95.0% | 99.0% | — |

Note: pooled taxonomy counts include all 105 sampled rows (100 main + 5 canary); per-model rates above are computed strictly over the 100 main items.

Full per-item evidence: [hallucination_taxonomy.tsv](hallucination_taxonomy.tsv).

## Canary (MG human act)

5 canary rows are held out. The scoring script reproduces the evaluation only after
MG fills `canary/mg_labels.tsv`; until then the canary verdict is **INCONCLUSIVE**
and no PASS is claimed.

_Dr. Mārcis Gasūns_
