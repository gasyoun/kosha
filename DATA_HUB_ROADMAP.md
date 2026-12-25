# DATA_HUB_ROADMAP.md — kosha as the Sanskrit data-hub

_Created: 06-07-2026 · Last updated: 16-12-2026_

> **Truth-pass 16-12-2026.** The [data-v0.6.0 release](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.0) was published on 13-12-2026 with 15 datasets and a frozen manifest ([#780](https://github.com/gasyoun/kosha/pull/780)). The Whitney crosswalk was licensed after that cut and remains outside it ([#782](https://github.com/gasyoun/kosha/pull/782)). A GitHub release is not the separate P-D4 hosting decision. On 25-12-2026 [data-v0.6.1](https://github.com/gasyoun/kosha/releases/tag/data-v0.6.1) published the 18 Cologne-based datasets again under CC BY-NC-SA 3.0; it adds no dataset.

> **Verdict 01-10-2026 ([H5575](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H5575-OxAlpha_kosha_roadmap-verdict-w2-kosha-five-drain-first_01.10.26.md), wave 2) — REFRESH.**
> The hub is live (data releases `data-v0.1.0`/`data-v0.2.0`, public
> [directory page](https://gasyoun.github.io/kosha/directory/), `kosha.db` layers (P-D5),
> API tier (P-D6, shipped 13-08-2026)), so this stays the working roadmap. Both then-open
> phases were gated; P-D2 re-verified ✅ same day (01-10-2026 drain A05), so
> **P-D4 (MG deploy gate) is the only open phase** — checkboxes below, mirrored into Uprava
> [GTD_NEXT_ACTIONS.md](https://github.com/gasyoun/Veche/blob/main/GTD_NEXT_ACTIONS.md)
> per ruling 10 of [GRILL_ROADMAP_CLOSEOUT_OXALPHA_MASS_MINT_21-09-2026.md](https://github.com/gasyoun/Veche/blob/main/docs/GRILL_ROADMAP_CLOSEOUT_OXALPHA_MASS_MINT_21-09-2026.md).

## What is left (01-10-2026) — gated

- [x] P-D2 restricted-tier backup of the 19.2 GB local-only census giants — **re-verified
  DONE 01-10-2026** (this line was a re-verify order; its "H233" ref was wrong — H233 is a
  csl-apidev code review; the real handoff is
  [H235](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H235-Sonnet_kosha_data_hub_restricted_backup_06.07.26.md)):
  [H3389](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H3389-OxAlpha_Uprava_kosha-guhya-restricted-backup-upload_23.08.26.md)
  promoted **14/14 targets to `samskrtam.ru/guhya/` LIVE 23-08-2026** — 3,845,301,497 B,
  server-side sha256 proofs, remote-LIST size parity 15/15, one round-trip re-download
  hash MATCH; excluded with reasons: `corpus.db` (0-byte local stub — not a backup;
  regenerable from git-tracked jsonl per H691), 13 underscore-spelled renou names
  (absent-on-disk ghosts; dot-variants canonical — this resolved the H235 dedup @DECIDE).
  Manifest `backup` blocks landed same day on `corpus-lexicon` / `sa-ru-glossary` /
  `kosha-db` / `dcs-full-sqlite`; status row ✅ in Uprava
  [BACKUPS.md](https://github.com/gasyoun/Veche/blob/main/BACKUPS.md) (restricted-tier
  census giants, "re-run on store growth"). The 11 GB `archive_stopword.sqlite`:
  the split-or-exclude ruling is **made — exclude as regenerable** (`import_archive.py
  stopword`; H1989/H1998 retain/discard policy in BACKUPS.md; manifest row note
  "deliberately unshipped and regenerable", H3596), and the Mac copy is weekly-restic
  covered anyway (W4-Mac lane, LIVE 10-09-2026). MG-gated leftover: the 13 ghost names +
  stub `corpus.db` remain in `deploy_guhya.py` MANIFEST pending MG's
  no-other-machine-holds-them confirmation (H3389 residual 3) — they now SKIP with a
  printed ledger instead of uploading/MISSING silently (fail-closed source guard added
  01-10-2026, closing the AGENTS danger-fact gap behind the corpus.db stub incident)
- [ ] P-D4 samskrtam.ru canonical hosting (upload public-tier files, manifest URLs flip
  from GitHub Releases to the server; restricted tier gets a non-public server path) —
  human-only (MG deploy gate; GTD @DO)

## Why this exists

The org has four *catalogues* of reusable data
([`REUSE_INDEX.md`](https://github.com/gasyoun/Veche/blob/main/REUSE_INDEX.md),
[`PROJECT_INTERLINKS.md`](https://github.com/gasyoun/Veche/blob/main/PROJECT_INTERLINKS.md),
[`FEATURES_INDEX.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/FEATURES_INDEX.md),
[`DATA_LAYERS_CENSUS.md`](https://github.com/gasyoun/Veche/blob/main/DATA_LAYERS_CENSUS.md))
— yet derived data still goes unreused, because the catalogues describe assets that are
**not served anywhere**: per the census, **70 % of derived data (19.2 GB) is local-only,
gitignored, single-copy, unbackuped**. A fresh session (or an outside researcher) that
finds `corpus_lexicon` in an index has no URL to fetch it from. The fix is not a fifth
index — it is a **hub that hosts the bytes**.

## Locked decisions (MG rulings, 06-07-2026, elicited by Fable 5 `claude-fable-5`)

| # | Decision | Ruling |
|---|---|---|
| D-HUB-1 | Where the hub lives | **kosha is the Sanskrit data-hub** — the existing gh-pages site ([features](https://gasyoun.github.io/kosha/features/) / [questions](https://gasyoun.github.io/kosha/questions/)) is not enough on its own; kosha grows the hub role. All four hub forms apply over time: data releases, one queryable DB, web API, merged machine-readable manifest. |
| D-HUB-2 | Observed reuse failures | (a) data unreachable (gitignored/local-only), (b) sessions don't consult the indexes, (c) one-shot deliverables never wired to consumers. Storage first, then discovery/enforcement. |
| D-HUB-3 | First cargo | All four families — Sa→Ru translation stack, kosha + frequency layer, crosswalks + headwords, DCS derivatives — with the ambition of being **the first place on the internet for Sanskrit NLP data + tools**. |
| D-HUB-4 | Primary consumer | **Agent sessions** in the ~85 repos: the hub must be reachable by URL/clone and advertised in the spine so `/prior-art` lands on it automatically. External researchers second. |
| D-HUB-5 | Byte hosting (big files) | **Own server, samskrtam.ru** (canonical home, alongside the kosha deploy). Interim, until the MG deploy gate opens: small clean assets ship as **kosha GitHub Releases** (`data-v*` tags) so agents have stable URLs today. |
| D-HUB-6 | Rights handling | **Two-tier hub.** Public tier = clean assets (crosswalks, headwords, frequency, roots), each past `/publish-safety-check`. Restricted tier = rights-encumbered data (corpus_lexicon over published RU translations, Heritage LGPLLR-pending mirror, SamudraManthanam corpus.db) backed up privately, reachable by our agents, never published. |
| D-HUB-7 | Directory scope | **Yes** — kosha's public site also becomes a curated **Sanskrit NLP data + tools directory** (our datasets downloadable + external tools/APIs: vidyut, Heritage, SCL/Samsaadhanii, DharmaMitra, DCS…). Content ~80 % exists in `FEATURES_INDEX.md` + `REUSE_INDEX.md` §5 + `SAMSAADHANII_INDEX.md`; the win is publishing it. |
| D-HUB-8 | First slice (06-07-2026) | Roadmap + machine-readable manifest + first public data release (small, already-public assets). |

## Architecture

```
                       ┌─ public tier ──────────────────────────────┐
 source repos          │  kosha GitHub Releases (data-v*, interim)  │   consumers
 (csl-orig, SanLex,    │  → samskrtam.ru/kosha/data/ (canonical,    │   agent sessions (/prior-art)
  VisualDCS, kosha…) ─▶│    after MG deploy)                        │─▶ external NLP researchers
                       │  + public directory page (data + tools)   │   DharmaMitra / SCL / vidyut users
                       └────────────────────────────────────────────┘
                       ┌─ restricted tier ──────────────────────────┐
                       │  private backup (private repo releases /   │─▶ our own agents + apps only
                       │  private storage) for rights-encumbered    │
                       │  and oversize single-copy data             │
                       └────────────────────────────────────────────┘
 manifest: data/manifest/datasets.json — ONE machine-readable list of every canonical
 dataset (both tiers), with location, keying, rights, consumers. Agents read this file.
```

## Phases

| Phase | What | Status |
|---|---|---|
| **P-D0** | Roadmap + locked decisions (this file) + machine-readable manifest [`data/manifest/datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json) + spine/hub registration (PROJECT_INTERLINKS row, GTD wiring) | ✅ 06-07-2026 |
| **P-D1** | First public data release `data-v0.1.0`: mw_roots · mw_etymology · dcs_cdsl_xref · union_headwords · mw_heritage_crosswalk · lemma_frequency · headword_index (all already public in their source repos; CC BY-SA 4.0 per [`LICENSE-DATA.md`](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md)) | ✅ 06-07-2026 |
| **P-D1a** | Manifest schema hardened (D8): `in_release` closed vocabulary (`"<tag>"` / `"unreleased"` / `"not-applicable"`), `release_asset` required on every public released row, schema test failing CI on violation. Catch-up release [`data-v0.2.0`](https://github.com/gasyoun/kosha/releases/tag/data-v0.2.0) clears the 33-row backlog that an optional field let accumulate unnoticed. | ✅ 19-07-2026 (H1264) |
| **P-D2** | Restricted-tier backup of the 19.2 GB local-only census giants (private storage) — kills the single-copy risk | ✅ 23-08-2026 ([H3389](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H3389-OxAlpha_Uprava_kosha-guhya-restricted-backup-upload_23.08.26.md), executing [H235](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H235-Sonnet_kosha_data_hub_restricted_backup_06.07.26.md); re-verified 01-10-2026) — 14/14 targets live at `samskrtam.ru/guhya/` (sha256 sidecars, round-trip-verified; ✅ row in Uprava [BACKUPS.md](https://github.com/gasyoun/Veche/blob/main/BACKUPS.md)); 11 GB `archive_stopword.sqlite` ruled regenerable-exclude (H1989/H1998; W4-Mac restic covers a copy) |
| **P-D3** | Public **Sanskrit NLP data + tools directory** page on the kosha site (our datasets + external stacks), from FEATURES_INDEX/REUSE_INDEX/SAMSAADHANII_INDEX content | ✅ 06-07-2026 (H236) — [`directory/`](https://gasyoun.github.io/kosha/directory/), rendered by [`scripts/build_directory.py`](https://github.com/gasyoun/kosha/blob/main/scripts/build_directory.py) from [`datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json) + [`external_tools.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/external_tools.json); schema.org `Dataset` JSON-LD per public asset |
| **P-D4** | samskrtam.ru canonical hosting: upload public-tier files, manifest URLs flip from GitHub Releases to server; restricted tier gets a non-public server path | ⛔ MG deploy gate (GTD @DO) |
| **P-D5** | Queryable-DB integration: the manifest's join-table assets ingested into `kosha.db` as attached layers (frequency already done — DCS M9 pattern); one SQLite an agent can query cross-asset | ✅ 24-07-2026 (H1589) — `python scripts/build_db.py --stage layers` loads public `sense_frequency` · `roots_frequency` · `dict_corpus_coverage` (+ optional `mw_roots` / `mw_etymology`); G-SIZE tripwire `scripts/check_g_size.py`; operator query surface in [`docs/PIPELINE_OPERATOR_RUNBOOK.md`](https://github.com/gasyoun/kosha/blob/main/docs/PIPELINE_OPERATOR_RUNBOOK.md). D5-4 core/inflections ATTACH split remains optional follow-on. |
| **P-D6** | API tier: C-SALT/Kosh-style dataset endpoints on the kosha API, csl-apidev alignment | ✅ 13-08-2026 (H2347) — `GET /api/v1/datasets` + `GET /api/v1/datasets/{id}` over [`datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json); public tier only; restricted/intermediate → 404; surface `api-v1-datasets`. P-D4 canonical hosting remains a separate MG deploy gate |

## Rules

- **Every changed/new derived dataset ends its session with a manifest row** — a
  deliverable that isn't in `datasets.json` doesn't exist for reuse purposes (this is
  the anti-"one-shot deliverable" enforcement, D-HUB-2c).
- **Public tier only via `/publish-safety-check`** — rights-encumbered assets are
  restricted-tier, no exceptions (D-HUB-6).
- **Release tags are `data-vX.Y.Z`**, separate from kosha code versions; the data license
  is stated per row (`LICENSE-DATA.md`), never the code license.
- **D7 — rolling release cadence.** Every wave that adds a new `tier: public` manifest
  row cuts a `data-vX.Y.Z` release **in the same pass** — a row left at
  `in_release: "unreleased"` past the wave that created it is how the 33-row D8 backlog
  accumulated silently. "Add the row" and "release it" are one step, not two.
- Citation durability rule (RISKS.md R1/R5) applies: manifest `canonical_url`s may point
  at samskrtam.ru, but citation/DOI-facing URLs must survive a server move — DOIs (P-D4+)
  attach to versioned releases, not to the live server.

_Dr. Mārcis Gasūns_
