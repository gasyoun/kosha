# Architecture contract — Gasuns Sanskrit Dictionary (kosha)

_Created: 02-07-2026 · Last updated: 13-08-2026_

The engineering contract for Phase 1, locking the four decisions M.G. took on
02-07-2026 (A1–A4 below) on top of the product meta-decisions M1–M4
(`KOSHA_FOLDER_SETUP.md`).
An execution session (Sonnet 5 `claude-sonnet-5` / Opus 4.8 `claude-opus-4-8`)
implements [PHASE1_PLAN.md](https://github.com/gasyoun/kosha/blob/main/PHASE1_PLAN.md)
against this document; deviations get recorded here first.

**Integrated platform contract (30-07-2026):** the twelve-month W0–W4
programme supersedes this document as the current target-architecture index —
see
[docs/ARCHITECTURE_KOSHA_PLATFORM.md](https://github.com/gasyoun/kosha/blob/main/docs/ARCHITECTURE_KOSHA_PLATFORM.md)
for the modular target architecture and
[docs/ROADMAP.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP.md)
for the live roadmap. A1–A4 below remain the historical Phase-1 decisions of
record and are preserved in place, not moved — sense-ID citation format (A2)
and the local-first deploy rule (A3) remain load-bearing and are carried
forward unchanged into the platform contract.

## Locked decisions (A1–A4, M.G. 02-07-2026)

| # | Decision |
|---|---|
| A1 | **Storage = raw csl-orig markup, verbatim; display = ported transforms.** Entry bodies stored exactly as in csl-orig (provenance-perfect); rendering is a pure Python function ported from csl-websanlexicon's `basicadjust.php`/`basicdisplay.php` (SHARED_CODE family #5 — port from the makotemplates *template*, not a per-dict copy). Rendering bugs are fixed in code, never by rebuilding data |
| A2 | **Sense IDs = `{dict}.{L}.{senseN}` + data-release version**, e.g. cite form `mw.142512.3@v0.2.0`. Anchored on Cologne's stable per-entry L-numbers; sense counter minted within the entry; the `@version` suffix makes citations survive Cologne corrections (old versions stay downloadable as release assets) |
| A3 | **Local-first; M.G. deploys manually.** Agents develop and test everything locally (SQLite + uvicorn + pytest). Server deployment to samskrtam.ru is M.G. running the documented steps in `KOSHA_DEPLOYMENT.md`. No agent holds SSH, ever |
| A4 | **Execution queued to Sonnet/Opus.** This contract is the judgment-tier deliverable; D1–D4 run in a cheaper session; D5's measurement-based decisions return to a judgment tier |

## Data model (SQLite, single file `kosha.db`)

```sql
-- Build provenance
CREATE TABLE meta    (key TEXT PRIMARY KEY, value TEXT);
-- keys: data_version (semver), built_at, builder
CREATE TABLE sources (dict TEXT PRIMARY KEY,          -- 'mw' | 'pwg' | 'ap90'
                      title TEXT, edition TEXT,
                      csl_orig_commit TEXT NOT NULL,  -- provenance per dict
                      source_path TEXT,
                      pc_format TEXT NOT NULL,        -- 'page,col' | 'vol-page' | 'page-col-letter'
                      pc_coverage REAL,               -- measured in D2, not assumed
                      entry_count INTEGER);

-- Lemma spine: vendored union_headwords.tsv (323,422 rows), unchanged
CREATE TABLE lemmas  (slp1 TEXT PRIMARY KEY, iast TEXT NOT NULL,
                      n_dicts INTEGER, dicts TEXT, gender TEXT);

-- One row per Cologne record; body is VERBATIM csl-orig markup (A1)
CREATE TABLE entries (id INTEGER PRIMARY KEY,
                      dict TEXT NOT NULL REFERENCES sources(dict),
                      L TEXT NOT NULL,                -- Cologne <L>; TEXT (suffixed L-numbers exist)
                      slp1_key TEXT NOT NULL,         -- <k1>
                      k2 TEXT,                        -- <k2> (print form)
                      pc_raw TEXT,                    -- <pc> verbatim
                      vol INTEGER, page INTEGER, col TEXT,  -- parsed per pc_format
                      body TEXT NOT NULL,
                      UNIQUE(dict, L));
-- Covering index for the lemma lookup (WHERE dict=? AND slp1_key=? ORDER BY L):
-- serves the equality seek AND the ordering, so the planner never scans the
-- whole dict via the UNIQUE(dict,L) autoindex. D5 measured that scan at ~240 ms
-- vs ~0.3 ms with this index (D5_MEASUREMENTS.md §3).
CREATE INDEX entries_dict_key ON entries(dict, slp1_key, L);

-- Sense map for ID minting (A2): senseN -> byte span in body.
-- Segmentation rule is PER-DICT, defined and golden-tested in D2
-- (MW: numbered sense markers; PWG: dash/number dividers; AP90: numbered).
-- Fallback when segmentation is unclear: single sense 1 spanning the body —
-- an entry-level citation is always mintable.
CREATE TABLE senses  (entry_id INTEGER NOT NULL REFERENCES entries(id),
                      sense_n INTEGER NOT NULL,
                      span_start INTEGER NOT NULL, span_end INTEGER NOT NULL,
                      PRIMARY KEY (entry_id, sense_n));

-- Form -> lemma layer, imported from RussianTranslation/glossary (D3) +
-- Heritage/INRIA third witness (H111). `source` trust ordering, highest
-- first: 'dcs' (corpus-attested) > 'vidyut' (generated, DCS-miss fallback)
-- > 'heritage' (rule-generated FULL paradigm -- over-generates unattested
-- forms; H105 also found occasional stem mis-assignment). A heritage-only
-- form/lemma is corroborating evidence only, never surfaced as authoritative
-- without a dcs/vidyut row for the same form_slp1. Per the R7 ruling
-- (10-07-2026, Uprava docs/DECISIONS_roadmap_forks_2026H2.md; implemented
-- H696) heritage rows are DEFAULT-OFF in every lookup path (live API and
-- static tier) -- served only on explicit opt-in (`?heritage=1`). `category` is NULL for
-- dcs/vidyut; heritage rows carry the coarse Heritage grammatical category
-- (nominal/finite-verb/participle/iic-compound/...) so consumers can filter
-- the compound-initial categories, the largest hypergeneration source.
CREATE TABLE forms   (form_slp1 TEXT NOT NULL, lemma_slp1 TEXT NOT NULL,
                      source TEXT NOT NULL,           -- 'dcs' | 'vidyut' | 'heritage'
                      category TEXT,                  -- heritage only; NULL for dcs/vidyut
                      PRIMARY KEY (form_slp1, lemma_slp1, source));
CREATE INDEX forms_lemma ON forms(lemma_slp1);
```

Scan URLs are **computed, not stored**: the ls_resolver port is a
deterministic function of `(dict, vol, page, col)` — no table, no staleness.

**Versioning (A2):** every published rebuild bumps `meta.data_version` and
ships as a GitHub release with the SQLite file + per-table dumps as assets.
A citation `mw.142512.3@v0.2.0` resolves against that release forever, even
after Cologne corrects the entry and v0.3.0 renumbers senses. `sources`
records the exact csl-orig commit per dictionary per release.

## Rendering (A1)

`app/render.py`: pure function `render(dict, body) -> html`, ported from
[csl-websanlexicon `v02/makotemplates/web/webtc/`](https://github.com/sanskrit-lexicon/csl-websanlexicon)
`basicadjust.php` + `basicdisplay.php` (the canonical template — per
SHARED_CODE §5, never port one of the ~37 drifted per-dict copies).
Transliteration of `<s>` spans via **sanskrit-util** (no new transcoder).
**Golden tests**: ≥10 sample entries per dictionary with committed HTML
snapshots; the renderer cannot merge without them.

## API v1 contract

Prefix `/api/v1/`. JSON only. Every response carries the envelope:

```json
{ "data_version": "0.2.0", "query": { ... }, "results": [ ... ] }
```

| Endpoint | Behavior |
|---|---|
| `GET /api/v1/lemma/{key}?in=auto&out=iast&dicts=mw,pwg,ap90` | Entries across requested dicts for one lemma. `in`: `auto` (default; detect SLP1/IAST/HK/Devanagari — the sanskritdictionary.com lesson) or explicit. `out`: `iast` (default), `deva`, `slp1`, `hk`. Each entry: `sense_id`s, rendered HTML, raw body on `?raw=1`, scan URL + label |
| `GET /api/v1/form/{form}?in=auto&heritage=0` | Form→lemma(s) via `forms`, then as lemma lookup. Misses return `lemmas: []` plus fuzzy suggestions. `source` trust ordering: `dcs` > `vidyut` > `heritage` (H111) — a `heritage`-only result is corroborating evidence, not attested usage. `heritage` rows are **default-off** (R7 ruling 10-07-2026, H696): pass `heritage=1` to opt in; same flag on `/api/v1/forms/{form}/analyze` |
| `GET /api/v1/search?q=&mode=prefix&limit=50&offset=0` | Headword search over `lemmas`; `mode`: `exact`/`prefix`/`fuzzy`. Paginated: `limit` ≤ 200, `offset`, `total` in envelope |
| `GET /api/v1/sense/{dict}.{L}.{n}` | The citable unit: sense text (raw + rendered), parent entry, scan link, and a `cite` object (formatted string + BibTeX + CSL-JSON) pinned to `data_version` — the Gandhāri Cite button, versioned |
| `GET /api/v1/meta` | `data_version`, per-dict `sources` rows, counts |
| `GET /api/v1/datasets` | **Catalog lane (W2B / P-D6), not the lemma envelope.** Public-tier rows from `data/manifest/datasets.json` (`schema: kosha-dataset-catalog-v1`). Restricted/intermediate omitted |
| `GET /api/v1/datasets/{id}` | One public catalog row. Restricted, intermediate, and unknown ids share `dataset_not_found` 404 |
| `GET /health` | `{"status":"ok"}` (unversioned, for probes) |
| `GET /ready` | H2343 readiness (core / version / archives / optional writables). 200 or 503. Never 500 for history disabled |
| `GET /metrics` | W2C Prometheus text. Low-cardinality labels only (route template, status class, H2343 check names). `X-Request-ID` on every response |

**Errors** (uniform): HTTP status + `{"error": {"code": "lemma_not_found",
"message": "...", "suggestions": [...]}}`. Codes: `bad_input_scheme`,
`lemma_not_found`, `form_not_found`, `sense_not_found`, `dataset_not_found`,
`bad_request`.

**Encoding policy:** SLP1 is the internal key everywhere; IAST is the default
display; conversion at the boundary only, via sanskrit-util.

### Relation to the C-SALT / Salt API (asked 02-07-2026)

kosha API v1 is **not** the Salt/Kosh contract, deliberately. Salt
([SALT_API_PROFILE.md](https://github.com/sanskrit-lexicon/csl-standards/blob/main/docs/SALT_API_PROFILE.md),
implemented in [csl-apidev/api1/](https://github.com/sanskrit-lexicon/csl-apidev),
run-verified vs real MW) is **per-dictionary, entry-level**:
`GET /dicts/{id}/restful/entries|ids` + GraphQL, with a
`csl.{lnum,page,column,scanUrl}` block; its `sense` face is TODO upstream.
kosha's differentiators — cross-dict merged lemma view, form→lemma, fuzzy
input, **versioned sense-level IDs**, evidence layer, cite payloads — have no
Salt equivalent, so v1 is its own contract.

**Maximum-reuse rules (upgraded 02-07-2026 from "optional" to required — M.G.):**

1. **Salt entry model = kosha's internal interchange model.** Inside `/api/v1`
   responses, each per-dictionary entry is serialized as a **Salt-profile
   entry** (id in `lemma-…`/`-L{lnum}` form, headword fields, and the
   `csl.{lnum,page,column,scanUrl,references,accentedKey}` block verbatim per
   [SALT_API_PROFILE.md](https://github.com/sanskrit-lexicon/csl-standards/blob/main/docs/SALT_API_PROFILE.md)),
   extended with namespaced kosha-only fields (`kosha.sense_ids`,
   `kosha.rendered_html`, `kosha.evidence`, `kosha.cite`). One full internal
   model serves both consumers; the strict `/dicts/*` boundary projects only the six
   C-SALT fields plus `csl`, exactly as profile §9 permits. This is a field
   projection, not a second query or serializer.
2. **Same addressing.** Cologne L-numbers everywhere; kosha's `mw.142512.3`
   nests under Salt entry IDs. Never mint an identity Salt cannot express.
3. **Same data source.** Entry data is imported from the
   [csl-sqlite releases](https://github.com/sanskrit-lexicon/csl-sqlite/releases)
   (`{dict}.zip`, e.g. `mw.sqlite`, 286,560 records — the exact data layer
   csl-apidev's run-verified Salt implementation reads via `Dal`), falling
   back to parsing csl-orig text only for dicts absent from csl-sqlite.
   `sources` records both the csl-sqlite release tag and the underlying
   csl-orig commit.
4. **Salt facade REST faces ship in Phase 1 (D4):**
   `GET /dicts/{id}/restful/entries` + `/restful/ids` served from `kosha.db`
   per the profile — strict-wire-key tested and content-parity-tested against csl-apidev's run-verified
   envelopes for `agni`, `indra`, `ka` (incl. the `-L{lnum}` homonym
   disambiguation rule). The **GraphQL face ships by P7** (port reference:
   `csl-apidev/api1/salt_graphql*.php`). kosha thereby becomes the second
   independent implementation of the org standard and a drop-in provider for
   C-SALT consumers; its working sense IDs are offered upstream for Salt's
   TODO `sense` face.

## Dev/deploy boundary (A3)

- **Local:** `pip install -r requirements.txt`; build DB with
  `scripts/build_db.py` (D1–D3); `uvicorn app.main:app`; `pytest` must be
  green incl. golden renders before anything is called done.
- **Deploy:** M.G. only, following KOSHA_DEPLOYMENT.md Part II (systemd
  `Type=exec`, nginx with explicit `proxy_pass` blocks). Agents prepare
  artifacts and instructions; they never touch the server.
- **Static tier (Phase 2):** generated into `docs/` from the same DB; size
  measured against the GitHub 100 MB file limit in D5 before enabling Pages.

## Standing rule — Pages static head (D4, Concordance-Q3 / H1586)

> **Standing rule (D4).** Any static Pages tier in kosha ships a **head chosen by
> measured corpus token coverage (~95%)** with the tail served by SSR at
> `/w/{slp1}`. The head size **N is measured from the current frequency data at
> build time**, never carried forward as a constant and never rounded to a
> pleasing number. The build logs N, the coverage it achieves, the byte total,
> and the resulting share of the Pages soft cap (~1 GB).

**Today's re-measure (24-07-2026, H1586):** from
[`data/frequency/lemma_frequency.tsv`](https://github.com/gasyoun/kosha/blob/main/data/frequency/lemma_frequency.tsv)
(`count_all` > 0): **59,282** lemmas · **4,550,704** tokens → **N = 11,148** at
**95.00%** coverage. Append-only budget log:
[`docs/ARCHITECTURE_KOSHA_CONCORDANCE_Q3.md`](https://github.com/gasyoun/kosha/blob/main/docs/ARCHITECTURE_KOSHA_CONCORDANCE_Q3.md) §6
(W4b table). Full rationale and the Zipf curve:
[`docs/ARCHITECTURE_KOSHA_CONCORDANCE_Q3.md`](https://github.com/gasyoun/kosha/blob/main/docs/ARCHITECTURE_KOSHA_CONCORDANCE_Q3.md) §6
(D4 standing rule). Do **not** overwrite the historical **~60% headroom** note for
the card-only deployed tier (402 MB / 39% of 1,024 MB on 03-07-2026) — append
later measurements beside it, labelled by tier and date.

## Explicitly still open (parked, with owner)

| Item | Owner / when |
|---|---|
| ~~Latency SLO + rebuild cadence~~ | ✅ Resolved 03-07-2026 (D5): SLO p50<20ms / p95<100ms / p99<250ms server-side; cadence change-triggered (~monthly), not nightly — [KOSHA_DECISIONS_NEEDED.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DECISIONS_NEEDED.md) D5-1/D5-2, measured in [D5_MEASUREMENTS.md](https://github.com/gasyoun/kosha/blob/main/D5_MEASUREMENTS.md) |
| ~~Static-cache N (top lemmas)~~ | ✅ Resolved 03-07-2026 (D5): ~50,355 attested-with-entry lemmas, sharded per-lemma (~155 MB), frequency-ranked — [KOSHA_DECISIONS_NEEDED.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DECISIONS_NEEDED.md) D5-3 |
| ~~Code license~~ | ✅ Resolved 02-07-2026: code CC BY-NC 4.0 ([LICENSE.md](https://github.com/gasyoun/kosha/blob/main/LICENSE.md)); data per dataset, CC BY-NC-SA 3.0 where it comes from a Cologne dictionary ([LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md), changed 24-12-2026) |
| ~~Sense-segmentation rule details per dict~~ | ✅ Resolved 03-07-2026: `<div>`-division rule in [`app/segment.py`](https://github.com/gasyoun/kosha/blob/main/app/segment.py) (fallback = single sense); see [`data/SOURCES.md`](https://github.com/gasyoun/kosha/blob/main/data/SOURCES.md) §D2 |
| ~~`render()` port + golden tests~~ | ✅ Resolved 03-07-2026: faithful basicdisplay port ([`app/render.py`](https://github.com/gasyoun/kosha/blob/main/app/render.py)) + 38 frozen golden snapshots ([`tests/golden/`](https://github.com/gasyoun/kosha/tree/main/tests/golden)) |
| Etymology depth (links-first) | Phase 3 |

---

_Dr. Mārcis Gasūns_
