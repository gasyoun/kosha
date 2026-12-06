# Gītā 1.1 inflected-form exercise — Friday 20:00 group (H8811)

_Created: 06-12-2026 · Last updated: 06-12-2026_

_Dr. Mārcis Gasūns_

One teacher-reviewable exercise for Ivan's Friday Bhagavadgītā group, built on
[Q101–Q120](https://github.com/gasyoun/Uprava/blob/main/docs/PORTFOLIO_REVIEW_KOSHA_2026-12-02.md)
and the [December package](https://github.com/gasyoun/Uprava/blob/main/docs/IMPLEMENTATION_PORTFOLIO_DECEMBER_2026.md#kosha-branded-acceptance-and-friday-g%C4%ABt%C4%81).
Companion receipt: [W1 branded acceptance 06-12-2026](https://github.com/gasyoun/kosha/blob/main/docs/W1_BRANDED_ACCEPTANCE_RECEIPT_H8811_06.12.26.md).
Machine pins: [`docs/exercises/GITA_1_1_H8811/manifest.json`](https://github.com/gasyoun/kosha/blob/main/docs/exercises/GITA_1_1_H8811/manifest.json).

**Fallback caveat:** in the branded-outage path one of the 13 verse-1.1 token pages
(`samaveta`) is **404** on Pages while it is 200 on the live host — send the learner to
`https://kosha.193.232.229.92.sslip.io/w/samaveta` if that word comes up
([receipt §5c](https://github.com/gasyoun/kosha/blob/main/docs/W1_BRANDED_ACCEPTANCE_RECEIPT_H8811_06.12.26.md)).

**Status: prepared, not delivered, not assessed.** Assessed submission stays closed until the
version-match gate in §7 is green **and** the receipt is signed (Q112).

## 1. Pins (all four, as Q105 requires)

| Pin | Value | How it was fixed |
|---|---|---|
| Application build | `4248b6d19` (2026-10-12 13:34Z, `origin/main` on the serving box) | `git -C /opt/kosha/repo log -1` |
| Lexical data version | `0.1.0-dev` | `/ready` → `data_version`; `data-version` meta on every word page |
| Passage locus | **Bhagavadgītā 1.1** (`BhG 1.1`), pack `gita-1`, built 2026-07-13, 570 tokens / 568 linked (99.6 %) | `reading/data/gita-1.js` |
| Exercise revision | **`h8811.1`** | this file + manifest `revision` |

Session target: **Friday 11-12-2026, 20:00–22:00 MSK**, group «Избранные главы из
Бхагавадгиты, 4 цикл», session **#86**, teacher **Толчельников Иван Евгеньевич**
([course page](https://samskrte.ru/k/izbrannye-glavy-iz-bxagavadgity-4-cikl), read 06-12-2026: "по пятницам
в 20:00 МСК … Ближайшее занятие — 11 декабря, пт, 20:00"). If the group calendar moves, the
exercise stays valid — only the delivery date changes.

## 2. The passage

> धर्मक्षेत्रे कुरुक्षेत्रे समवेता युयुत्सवः ।
> मामकाः पाण्डवाश्चैव किमकुर्वत सञ्जय ॥

`dharmakṣetre kurukṣetre samavetā yuyutsavaḥ | māmakāḥ pāṇḍavāś caiva kim akurvata sañjaya ||`

SLP1 (pack token order, 13 tokens): `DftarAzwra vac Darmakzetra kurukzetra samaveta yuyutsu mAmaka pARqava ca eva kim` **`kf`** `ji`

The pack links **citation forms, not surfaces** — the `kf` token is the surface **`akurvata`**
(अकुर्वत) at the verse's pivot, and the pack's own gloss for it is "they did".

**Target form: `akurvata` (अकुर्वत)** — a finite verbal form rather than a nominal (Q110).

## 3. Learner task (one assessed answer, Q102)

1. Identify the **form**: person, number, tense, pada/voice, and the root.
2. Give the **lemma** in citation form, with its class.
3. **Cite** the versioned source you used, exactly as printed on the page (the `mw.…@0.1.0-dev` string).
4. **Use it** in one full translation of the verse — the form must be rendered correctly there.

## 4. Teacher key (authority: the lexicon, not the model)

| Field | Answer |
|---|---|
| Form | **akurvata** — 3rd person **plural**, **imperfect** (laṅ), **ātmanepada** (Ā.) |
| Root | **√kṛ** "do, make, perform", class **8** (ubhayapada: P. *karoti* / Ā. *kurute*) |
| Gloss in context | "did they do / act" → *"…what did they do, Sañjaya?"* |
| Lexicon evidence (quoted) | MW, `kṛ` sense 1: *"impf. akaravam, akaros, akarot, akurva, &c.; **Ā. 3. sg. akuruta pl. akurvata**"* |
| Stable versioned citation | **`mw.54148.1@0.1.0-dev`** — resolves on the live API `https://kosha.193.232.229.92.sslip.io/api/v1/sense/mw.54148.1@0.1.0-dev` (200, `resolved_from: live`). The minted Pages `resolution_url` **404s** (receipt §5b) — so cite the **id**, and give the word page as the durable human link |
| Word page (durable, revision-labelled) | `https://gasyoun.github.io/kosha/w/kf.html` — `data-version 0.1.0-dev`, 70 919 B, 200 on 06-12-2026 |
| Scan page | MW **p. 300, col. 3** (entry opening, as the CSL metadata names it) → [Cologne scan](https://sanskrit-lexicon.uni-koeln.de/scans/MWScan/2020/web/webtc/servepdf.php?page=300). The `akurvata` line follows a page break in the digitized text, so expect it at the **p. 300/301 turn**, not on the opening line |

### Legitimate alternate analyses (accept, Q108)

- Calling √kṛ **ubhayapada** and naming this occurrence as the ātmanepada 3 pl. — **accepted**;
  what must be right is *ātmanepada*, not the label "Ā.-only".
- Gloss variants: "did they do", "did they perform", "did they act" — **accepted**.
- Splitting the compound *kim akurvata* as interrogative *kim* + verb — **accepted**.

### Not accepted (record as errors, Q113)

present *karoti/kurvanti* · 3 sg. *akuruta* · passive *kriyate* · causative *kārayati* ·
future *kariṣyanti* · participle *kurvanta/kurvāṇa* · root *kṛ* confused with *kṛ* "scatter"
(homonym, `mw.54683.1`).

## 5. Rubric (5 points, teacher-owned)

| Band | Criterion |
|---|---|
| 2 | Form identification: 3 pl. + imperfect + ātmanepada (all three; 1 point each, cap 2) |
| 1 | Lemma √kṛ with class 8 (class optional if the form is right) |
| 1 | Citation present, versioned, and **matching the version actually read** |
| 1 | Translation uses the form correctly in the verse |

Accepted alternatives per §4 earn full marks. Partial credit is expected; do not score the
citation as wrong because the branded host is down — §6 is the labelled fallback.

## 6. Lookup readout (Q111) — record beside the answer, never instead of it

Collected by the teacher from the Systema lesson record, one row per learner:

| Field | Example |
|---|---|
| `lookup_started_utc` / `lookup_ended_utc` | 2026-12-11T17:04:12Z / 2026-12-11T17:07:35Z |
| `seconds_on_lookup` | 203 |
| `link_clicks` (total) | 4 |
| `links_clicked[]` | `w/kf.html`, `api/v1/sense/mw.54148.1@0.1.0-dev`, … |
| `pages_visited` | 2 |
| `citation_used` | `mw.54148.1@0.1.0-dev` |
| `fallback_used` + label | `yes` · "Pages view · data version 0.1.0-dev · build 2026-12-01" |
| `submitted_utc` | 2026-12-11T17:09:02Z |

If a lookup page is unavailable, the learner must see **the reason, the dataset version and the
verified fallback link** (Q115) — that is the Pages URL above, not a blank error.

## 7. Version-match gate (Q112) — the reason assessed use is held

Assessed submission opens only when these four strings agree, and the teacher signs the line:

| Check | Expected |
|---|---|
| Word page `data-version` | `0.1.0-dev` |
| `/ready` → `data_version` | `0.1.0-dev` |
| Citation string the learner copied | `…@0.1.0-dev` |
| Exercise revision | `h8811.1` |

Mismatch ⇒ **unscored lookup only**; assessed submission stays closed. Unscored use is allowed
today. Assessed use additionally waits for the branded receipt (§7 there) to be signed — the
branded route is currently `502` upstream, which is a *labelled fallback* situation, not a stop.

Preserve the original saved citation through any fallback: the string stays
`mw.54148.1@0.1.0-dev`; only the view is relabelled (Q109). Note the honest limit found on
06-12: the citation's *minted* `resolution_url` on the Pages base **404s** (receipt §5b), so
the durable half of a citation today is the **sense id + the version-labelled word page**;
the resolve itself needs the live API host.

## 8. After the first measured lesson (Q113)

Review answers and lookup behaviour **together**; fix any repeated obstacle before a second
measured lesson. Record the error summary source-linked and de-identified against revision
`h8811.1`; teacher corrections come back as evidence-bearing annotations tied to the sense ID
above (Q120). Learner answers stay in Systema (Q114) — nothing learner-identifying is committed here.

## 9. Open items for the teacher

1. Confirm 11-12-2026 #86 is the delivery session, or name another.
2. Confirm the form `akurvata` is the right difficulty for this cohort (the alternate pivot is
   `yuyutsavaḥ`, desiderative from √yudh, if a nominal is preferred).
3. Name the review slot for the first measured lesson (Q103's "teacher review time").
