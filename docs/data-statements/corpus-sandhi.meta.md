# Data statement — corpus sandhi (frequency-ranked junction rules across 41 DCS texts)

_Created: 12-12-2026 · Last updated: 12-12-2026_

**Dataset:** `corpus-sandhi` — corpus-wide Sanskrit sandhi junction rules induced from
DCS gold word-splits and frequency-ranked across 41 pedagogical texts
(public tier, release `data-v0.2.0`). Registered row:
[`data/manifest/datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json);
this statement is wired into it via the `data_statement` field.

**Vendored files.**
[`data/sandhi/corpus_sandhi.tsv`](https://github.com/gasyoun/kosha/blob/main/data/sandhi/corpus_sandhi.tsv)
(the merged table: 13,012 distinct rules, 707,936 junction attestations, 3,365,973 B) and
41 per-text tables `data/sandhi/<id>_sandhi.tsv` (Gītā schema
`rule · category · count · pct · examples`). Regenerate:
`python scripts/build_corpus_sandhi.py` (needs a sibling `dcs-conllu` clone; see
Maintenance for the current portability caveat).

**What it is.** For every token boundary in a DCS text, the inducer
([`scripts/dcs_sandhi_induce.py`](https://github.com/gasyoun/kosha/blob/main/scripts/dcs_sandhi_induce.py))
compares the sandhied surface with DCS's `Unsandhied=` gold split and records the rule
`X Y → Z` in the hand Gītā notation; the sweep
([`scripts/build_corpus_sandhi.py`](https://github.com/gasyoun/kosha/blob/main/scripts/build_corpus_sandhi.py))
runs it over a curated pedagogical set and merges the counts. Texts swept (learner-difficulty
order): Hitopadeśa, Vetālapañcaviṃśatikā, Śukasaptati, Amaruśataka, Aṣṭāvakragīta,
Gītagovinda, Kathāsaritsāgara, Buddhacarita, Kumārasaṃbhava, Kirātārjunīya, Meghadūta,
Daśakumāracarita, Bhāratamañjarī, Śatakatraya, Bhallaṭaśataka, Rāmāyaṇa, Mahābhārata (full,
incl. the Bhagavadgītā), Yogasūtra + bhāṣya, Nyāyasūtra + bhāṣya, Sāṃkhyakārikā +
Tattvakaumudī, Vaiśeṣikasūtra, Mīmāṃsāsūtrabhāṣya, Tarkasaṃgraha, Sarvadarśanasaṃgraha,
Manusmṛti, Yājñavalkyasmṛti, Arthaśāstra, Kāmasūtra, Aṣṭādhyāyī, Kāśikāvṛtti, Nirukta,
Amarakośa, Nāṭyaśāstra, Kāvyādarśa, Carakasaṃhitā, Suśrutasaṃhitā, Abhidharmakośabhāṣya,
Prasannapadā (24-text śāstra/commentary core, H1492).

**Merged schema.** `rule · category · global_count · global_pct · n_texts · top_texts ·
examples`. `category` is the shared `categorise()` 4-class split (vowel coalescence ·
anusvāra/nasal · visarga · consonant); `n_texts` counts attesting texts; `top_texts` lists
the three heaviest attesting texts with counts; `examples` are attested continuous-text
spans (`split→surface`).

**Headline numbers.** The top rule is `a a → ā` (45,296 attestations, 6.4 %), then the
anusvāra family `m p → ṃ p` (26,690), `m s → ṃ s` (23,476), `m v → ṃ v` (22,649),
`m t → ṃ t` (22,119). The top 82 rules cover 80 % of all corpus sandhi; the graded
curriculum's "learn 23 rules → read 50 %, 132 → 90 %" is derived from this ranking.

**Method quality.** Method A scores **96.3 % Gītā-gold frequency-mass coverage**
(rule-string 116/161, H897) against the hand-annotated `gita_sandhi.tsv`; the roadmap exit
criterion was ≥90 %. In the A/B/C bake-off, the neural splitter C (DharmaMitra) is the
validated choice where no DCS gold exists (GRETIL path): F1 0.70–0.80 vs A on the fair
mode-1 slice, precision 0.90–0.97; Vidyut cheda (B) recovers under a third of A's rule
inventory and is not recommended as the sole splitter.

**Verified counts (12-12-2026).** Internal consistency re-checked from the committed files:
the union of the 41 per-text rule sets equals the merged 13,012 exactly (0 rules
only-in-merged, 0 only-in-per-text), and the per-text event sum equals the merged
707,936 exactly; file size matches the manifest `size_bytes`.

**Intended use.** Pedagogy and reading support: graded sandhi curricula, per-class
reference tables, drills/flashcards, reader-hover rule attestation, and junction-frequency
lookups for reading packs. Cite the dataset with the DCS attribution below.

**Known misuse.** (a) Treating an induced rule string as a gold *splitter*: the table
records what DCS's gold split implies, it does not split raw text by itself. (b) Comparing
`global_count` across DCS versions without pinning the corpus snapshot. (c) Quoting
`examples` as canonical citations rather than illustrative attestations. (d) Applying the
rules for sandhi *generation* without checking the two-sided coalescences (5–6 %).

**Limitations.** The residual 3.7 % of Gītā-gold mass is a low-frequency long tail plus
malformed hand-table entries (a stray-Cyrillic rule, notation variants `aḥ` vs `ḥ`) — a
source-side fix, not an inducer one. Vowel coalescence is induced through DCS multi-word
tokens (mode 2) and MWT right-edge visarga (mode 2b); anything DCS does not annotate as an
MWT stays invisible to those modes. GRETIL texts are **not** included (Phase 3 is parked by
design until the DCS layer's consumption demands it; each GRETIL text needs a license gate).
Examples are raw DCS spans and may contain glyph artifacts from the source (`kḷ` mojibake) —
normalise on read.

**Consumers.** Systema-Sanscriticum `/reading/sandhi` (top 147 rules = 90 % of corpus sandhi
vendored as `resources/data/corpus_sandhi/corpus_sandhi_top.json` by
`scripts/vendor_corpus_sandhi.py`, which pins the kosha commit+blob and has a `--check`
drift mode; behind `features.kosha_reader`, H4718); kosha's own curriculum
(`scripts/build_sandhi_curriculum.py`), reference pages
(`scripts/build_sandhi_reference.py`), drills (`scripts/build_sandhi_drills.py`), and the
subhāṣita reader pack (per-junction attestation counts).

**Author / credit.** Builders, curation and pedagogy layer: **Dr. Mārcis Gasūns**
(H900 Phase 2, H901 Phase 2b, H1492 Phase 2c; inducer H888/H894/H897). Source corpus:
Digital Corpus of Sanskrit (DCS), Oliver Hellwig.

**License / rights.** Manifest row license: **CC BY-SA 4.0**. Upstream DCS corpus data is
**CC BY 3.0** per the DCS impressum as recorded in
[`LICENSE-DATA.md`](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md) (attribution
required: Oliver Hellwig / DCS); redistribution of the derived table carries the
share-alike terms registered on the row. Repository code is CC BY-NC 4.0
([`LICENSE.md`](https://github.com/gasyoun/kosha/blob/main/LICENSE.md)) and does not apply
to the data.

**Maintenance & sunset plan.** Rebuilt on each sweep by the same two scripts; the schema is
the stable Gītā schema, so consumers can pin it. Manifest `regen_checked` currently reads
`2026-09-04 (H4046: FAIL)` — the H4046 audit found `build_corpus_sandhi.py` hardcodes a
Windows input path (`C:/Users/user/Documents/GitHub/dcs-conllu/files`) with no env
override, so a macOS/Linux rerun finds 0 files. That is a builder portability defect, not
evidence against the committed table (the consistency check above passes); the path fix is
a separate red-invariant unit. Release assets are pinned by the frozen manifest/envelope;
no sunset is planned while the pedagogy surfaces consume the table.

**Deprecation status:** active.

_Dr. Mārcis Gasūns_
