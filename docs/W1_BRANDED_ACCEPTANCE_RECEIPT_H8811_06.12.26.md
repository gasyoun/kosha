# W1 branded acceptance receipt — 6 December 2026 (H8811)

_Created: 06-12-2026 · Last updated: 06-12-2026_

_Dr. Mārcis Gasūns_

Agent-prepared sign-off packet for the [W1 live-smoke checklist](https://github.com/gasyoun/kosha/blob/main/docs/MG_LIVE_SMOKE_PACKET_W1E.md)
under [Q101–Q120](https://github.com/gasyoun/Uprava/blob/main/docs/PORTFOLIO_REVIEW_KOSHA_2026-12-02.md)
and the [December implementation package](https://github.com/gasyoun/Uprava/blob/main/docs/IMPLEMENTATION_PORTFOLIO_DECEMBER_2026.md#kosha-branded-acceptance-and-friday-g%C4%ABt%C4%81).
Companion: [Gītā 1.1 Friday exercise](https://github.com/gasyoun/kosha/blob/main/docs/GITA_1_1_FRIDAY_EXERCISE_H8811_06.12.26.md).

**An agent does not tick the branded-complete box.** This receipt supplies the evidence;
the sign-off table in §7 stays open until M.G. signs it.

## 1. Verdict (one look)

| Gate | Verdict 06-12-2026 | One-line reason |
|---|---|---|
| Branded route `samskrtam.ru` (W1 §1, Q107) | 🔴 **FAIL** | `GET /health` → **502**, body `kosha upstream unreachable` (external vantage); intended-audience vantage cannot open TCP 443/80 to `193.232.229.95` at all |
| Public citation resolve (W1 §6) | 🟡 **PASS live · FAIL durable** | `mw.54148.1@0.1.0-dev` → 200 `resolved_from: live` **on the live API**, but the minted `resolution_url` on the Pages base returns **404** — see §5b (new R5 finding) |
| Typed missing result (Q115) | 🟢 **PASS** | `lemma_not_found` / `sense_not_found` → HTTP 404 with a typed JSON envelope, never a 500 or HTML |
| Version-labelled Pages fallback (Q106/Q109) | 🟡 **PASS with one hole** | **12 of 13** verse-1.1 token pages are 200 with `<meta name="data-version" content="0.1.0-dev">`; `w/samaveta.html` **404** (absent from the committed `w/` tree) while SSR `/w/samaveta` is 200 — see §5c |
| Rollback (W1 §7) | 🟡 **EVIDENCE VERIFIED, DRILL NOT RE-RUN** | identities + pointers + Part IV section present and verified live on 06-12; an actual restore stops the prod unit → MG-gated |
| Lighthouse mobile L1–L3 (W1 §4) | ⚪ **NOT RE-MEASURED** | last measured 100/100/100 on 08-08-2026; pages re-confirmed 200 today, scores not re-run |
| Branded browser walkthrough from the intended audience's network (Q107) | 🔴 **NOT OBTAINABLE from this vantage** | fault is upstream of the browser: this network refuses TCP to `.95` |

**W1 exit:** unbranded product gates are green; **branded acceptance remains open**, which is
exactly the residual the packet already carried. Nothing here declares Wave 1 complete.

## 2. Vantages and environment

| # | Vantage | What it is | Why it matters |
|---|---|---|---|
| V1 | This workstation (`mac`, egress `192.168.1.43`, macOS/BSD, curl 8.x) | intended-audience browser-equivalent (MG's own network, same box a teacher would use) | Q107 wants the walkthrough from here; it cannot be made — see §4.2 |
| V2 | `https://r.jina.ai/<url>` | independent HTTPS reader outside the estate network | separates "estate network is down" from "the public route is broken" |
| V3 | `root@193.232.229.92` (known key host, read-only commands) | `samskrtam150`, the box that serves kosha | proves the API itself is healthy behind the branded proxy |

Timestamps below are UTC on **2026-12-06**, probe window 10:02Z–10:20Z.

## 3. Gate probes (replayable)

```sh
# branded route (V1)
curl -sS -o /dev/null -w 'http=%{http_code}\n' --max-time 10 https://samskrtam.ru/health
# external vantage (V2) — labelled 502 body
curl -sS --max-time 30 https://r.jina.ai/https://samskrtam.ru/health
# durable API base (V1)
B=https://kosha.193.232.229.92.sslip.io
curl -sS "$B/health"; curl -sS "$B/ready"
curl -sS "$B/api/v1/sense/mw.54148.1"
curl -sS -o /dev/null -w '%{http_code}\n' "$B/api/v1/lemma/zzzqqqXX"
curl -sS -o /dev/null -w '%{http_code}\n' https://gasyoun.github.io/kosha/w/kf.html
```

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | `GET https://samskrtam.ru/health` (V1) | **000**, `curl: (7) Connection refused` after 19 ms | TCP to `193.232.229.95:443` refused; same for `:80` and for the site root |
| 2 | `GET https://samskrtam.ru/health` (V2) | **502** `Bad Gateway`, body `kosha upstream unreachable` | the branded WP mu-plugin runs and its upstream fetch fails — the failure is *inside* the `.95`→`.92` bridge, not at DNS |
| 3 | `GET https://samskrtam.ru/` (V2) | **200** WP home, title `Книги и онлайн курсы санскрита … (est. 2005)` | WordPress itself is healthy publicly; only the kosha proxy paths are dark |
| 4 | `GET {sslip}/health` (V1) | **200** `{"status":"ok"}`, 70 ms | API process healthy |
| 5 | `GET {sslip}/ready` (V1) | **200** `ready:true`, `data_version=0.1.0-dev`; `core_db` ok, `data_version` ok, `citation_archives` ok | all required checks pass |
| 6 | `GET {sslip}/api/v1/sense/mw.54148.1` (V1) | **200**, `sense_id mw.54148.1@0.1.0-dev`, `resolved_from: live` | citation tier green |
| 7 | `GET {sslip}/api/v1/lemma/zzzqqqXX` (V1) | **404** `{"error":{"code":"lemma_not_found", …}}` | typed miss, honest envelope |
| 8 | `GET {sslip}/api/v1/sense/mw.9999999.1` (V1) | **404** `sense_not_found` | second typed miss |
| 8a | `GET https://gasyoun.github.io/kosha/api/v1/sense/mw.54148.1@0.1.0-dev` (V1) | **404** (9 379 B Pages error page) | the cite's own `resolution_url` is **not** served on the durable base — §5b |
| 8b | `GET https://gasyoun.github.io/kosha/api/` (V1) | **404** | Pages carries no `api/` tree at all; this is a missing surface, not a wrong path |
| 8c | `GET https://github.com/gasyoun/kosha/releases/download/data-v0.1.0/datasets.json` (V1) | **200**, 11 728 B | release-asset tier opens, but it is tagged **`data-v0.1.0`**, not `0.1.0-dev`, so it cannot back an `@0.1.0-dev` pin |
| 9 | `GET {sslip}/w/kf` (V1) | **200**, 64 827 B, `<meta name="data-version" content="0.1.0-dev">` | SSR head green |
| 10 | `GET https://gasyoun.github.io/kosha/w/kf.html` (V1) | **200**, 70 919 B, `data-version 0.1.0-dev` | Pages static head green (**W1E residual 2 remains closed**; was 404 on 08-08 and 13-08) |
| 11 | `GET https://gasyoun.github.io/kosha/reading/data/gita-1.js` (V1) | **200**, 185 134 B, `built 2026-07-13`, 570 tokens / 568 linked | reading pack green |
| 12 | verse-1.1 token pages on Pages (V1), swept one by one | **12/13** 200 with the `data-version` meta (`vac` 294 738 B · `kf` 70 919 B · `ca` 99 409 B · `eva` 98 262 B · `kim` 131 574 B · `ji` 209 363 B · `_44ftar_41zwra` 47 093 B · `_44armakzetra` 23 696 B · `kurukzetra` 33 049 B · `yuyutsu` 33 067 B · `m_41maka` 39 104 B · `p_41_52qava` 33 007 B) | the full 13-token sweep is §5c |
| 12a | `GET https://gasyoun.github.io/kosha/w/samaveta.html` (V1) | **404** (9 379 B Pages error page); `git ls-tree -r origin/main w/` holds **no** `samaveta*` file | the pack's token link for *samaveta* is dead **on the fallback tier only** |
| 12b | `GET {sslip}/w/samaveta` and `{sslip}/api/v1/lemma/samaveta` (V1) | **200** 16 836 B / **200** 13 846 B | the lemma exists on the live host; only the static head lacks the page |

## 4. Branded fault localisation (what is actually broken)

### 4.1 Boundary probes on the serving box (V3)

| Probe | Result | Reading |
|---|---|---|
| `systemctl is-active kosha` | `active` | unit up on `127.0.0.1:8001` |
| `ss -ltnp \| grep :800` | `127.0.0.1:8001` (uvicorn), `127.0.0.1:8002` + `192.168.200.92:8002` (nginx) | the brand-proxy listener exists |
| `curl -H 'Host: samskrtam.ru' http://127.0.0.1:8002/health` | **200** `{"status":"ok"}` | the brand-proxy vhost serves correctly when reached |
| `curl -H 'Host: samskrtam.ru' http://192.168.200.92:8002/health` (from the box itself) | **403** | `/etc/nginx/sites-enabled/kosha-from-95`: `allow 192.168.200.95; allow 127.0.0.1; deny all` — a 403 from any other address is **by design**, not the fault |
| `git -C /opt/kosha/repo log -1` | `4248b6d19` · 2026-10-12 13:34Z · `origin/main` | live **app build pin** for the exercise (§3 of the companion doc) |

### 4.2 The two independent halves of the failure

1. **Public/branded half (affects the student, V2-visible).** `.95`'s WordPress runs, but its
   kosha proxy path returns `502 … kosha upstream unreachable`. Either the `.95`→`192.168.200.92:8002`
   hop no longer leaves `.95` (LAN route/firewall), or the mu-plugin's upstream target changed.
   `.95` has **no SSH** (W1E §1b), so this cannot be confirmed from the estate side without the
   `.95` control panel — that is the unresolved dependency, named exactly.
2. **Vantage half (V1-only).** From this network, TCP to `193.232.229.95:80/443` is refused
   outright while `193.232.229.92:443` answers 200 in the same second. So the intended-audience
   browser walkthrough Q107 asks for is **not obtainable from this box at all** — the browser
   would show a connection error, not a product defect. The walkthrough is therefore replaced by
   the V2 HTTPS read of the same routes, which is strictly weaker evidence and is labelled as such.

**Do not** read 502 as "kosha is down": probes 4–12 show the API, SSR, citation tier and static
tier all healthy. The break is in the branded hop only.

## 5. Version-labelled Pages fallback (Q106 / Q109)

| Field | Value |
|---|---|
| Trigger today | branded route 502 ⇒ fallback is the **automatic** path (Q106) |
| Fallback base | `https://gasyoun.github.io/kosha/` — 200; `last-modified` was `Tue, 01 Dec 2026 17:56:27 GMT` at first probe and **is `Sun, 06 Dec 2026 10:09:45 GMT` after the merge-day rebuild** — quote the served `Last-Modified`, never a remembered date |
| Fallback version label | `<meta name="data-version" content="0.1.0-dev">` on every served word page; surface as **“Pages view · data version 0.1.0-dev · build `<served Last-Modified>`”** (today `2026-12-06`) — a hard-coded build date drifts within hours |
| Original stored citation | **`mw.54148.1@0.1.0-dev`** — unchanged by the fallback |
| Resolution URL of that citation (minted) | `https://gasyoun.github.io/kosha/api/v1/sense/mw.54148.1@0.1.0-dev` — **404 today**, see §5b |
| Why the *citation string* is safe | the version suffix `@0.1.0-dev` is what pins the sense; the branded host is never the citation string itself |
| Why the *view* is safe | Pages word page 200 + `data-version` meta is a real, durable, human-openable page |
| What must NOT happen | rewriting `samskrtam.ru` → `gasyoun.github.io` inside the saved citation string; only the *view* is relabelled (Q109) |

## 5b. New finding — the minted cite URL 404s on the durable base (R5)

| Field | Value |
|---|---|
| Observation | a live sense response carries `cite.resolution_url = https://gasyoun.github.io/kosha/api/v1/sense/mw.54148.1@0.1.0-dev`; that URL returns **404** (Pages has no `api/` tree: `/kosha/api/` is also 404) |
| Consequence | resolution requires the **production API host** (`kosha.193.232.229.92.sslip.io` → 200) — i.e. **host-only cite**, exactly the RISKS **R5** shape the W1 packet forbids for release-asset openability |
| Second consequence | `cite.release_asset` is **null**, and the one published data release is `data-v0.1.0`, so no durable asset backs an `@0.1.0-dev` pin either |
| What still holds | the sense **id** and the version suffix are stable and the word page `/w/{slp1}.html` is durable, version-labelled and 200 |
| Asked fix (not done here — out of scope for a receipt pass) | either publish a static sense-lookup tree under Pages, or mint `resolution_url` at the live host and add a `durable_fallback` field pointing at the word page; either way the R5 row in W1 §6 should stop read "PASS on release-asset tier only" |
| Recorded as | GTD residual + receipt §1 row; no product code changed in this pass |

## 5c. Second finding — the fallback tier is missing one verse-1.1 token page

| Field | Value |
|---|---|
| Observation | the reading pack's 13 token hrefs point at `../w/{token}.html`; sweeping all 13 on Pages gives **12 × 200** and **`samaveta.html` → 404**; `git ls-tree -r origin/main w/` contains no `samaveta*` page at all, so this is a build-set gap, not a deploy lag |
| Why it matters | the fallback is exactly the branded-outage path (Q106/Q109) — a student walking BhG 1.1 during a branded outage hits one dead word link mid-verse |
| Live-host half | `{sslip}/w/samaveta` **200** (16 836 B) and `/api/v1/lemma/samaveta` **200** — content exists, only the static head lacks it |
| Asked fix | regenerate the pack-token static head so every pack href has a page, or make the pack fall back to the SSR URL when the static page is absent (an honest empty state, not a silent 404) |
| Recorded as | receipt §1 row + this section + a GTD residual beside the R5 row |

## 6. Rollback evidence (W1 §7)

| Item | Verified 06-12-2026 |
|---|---|
| `previous_bundle_identity` pointer | `/opt/kosha/releases/previous_bundle_identity` → `/opt/kosha/releases/h2672-previous/bundle/BUNDLE_IDENTITY.json` |
| `current_bundle_identity` pointer | `/opt/kosha/releases/current_bundle_identity` → `/opt/kosha/releases/h2672-current/bundle/BUNDLE_IDENTITY.json` |
| Production unit | `kosha.service` **active**; API on `127.0.0.1:8001`; DB `/opt/kosha/db/kosha.db` untouched by this pass (no writes issued) |
| Env pins | `KOSHA_EXPECTED_DATA_VERSION=0.1.0-dev`, `KOSHA_ARCHIVE_DIR=/opt/kosha/archive`, `KOSHA_PUBLIC_BASE=https://gasyoun.github.io/kosha` |
| Procedure | [KOSHA_DEPLOYMENT.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DEPLOYMENT.md) Part IV + `rollback` object in [`data/manifest/deploy_bundle.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/deploy_bundle.json) (`restore_steps`, `verify_after`) |
| Last executed live drill | **2026-08-14T00:27Z (H2672)** — Part IV restore to previous, smoke, immediate re-promote; both hops `/health`+`/ready` 200 ([W1E §8f](https://github.com/gasyoun/kosha/blob/main/docs/MG_LIVE_SMOKE_PACKET_W1E.md)) |
| This pass | **not re-drilled** — a restore stops the production unit, which is MG-only (W1E §0 fence). The recipe, identities and pointers are verified present and current, so a drill is *ready to run on a human word*. |

Rollback residual for the branded hop: a restore of the API bundle does **not** repair a
`.95`→`.92` LAN/proxy break. The branded failure needs the `.95` control panel, not a rollback.

## 7. Sign-off (human only — an agent must not tick this)

| Field | Value |
|---|---|
| Receipt | this file, `docs/W1_BRANDED_ACCEPTANCE_RECEIPT_H8811_06.12.26.md` |
| Prepared by | DeepSeek v4.1 Flash (`openrouter/deepseek/deepseek-v4.1-flash`), 2026-12-06, H8811 |
| Independently verified by | **GLM-5.3 (GLM family, `zai-coding-plan`)** — 6/6 falsifiable checks PASS (fresh `/ready`, live sense carrying the `akurvata` quote, typed 404, Pages `kf` meta, manifest pins, unticked sign-off); verdict `pass`; the SSH-only rows in §4.1/§6 were marked not-re-runnable from a public vantage |
| Data version under test | `0.1.0-dev` |
| Live app build | `4248b6d19` (2026-10-12) on `.92` |
| Unbranded product exit | ☑ PASS (re-confirmed 06-12) |
| Branded route | ☐ PASS — currently **502 upstream**, needs the `.95` LAN/proxy repair |
| Branded browser walkthrough from intended-audience network | ☐ not obtainable from MG's network today (TCP refused to `.95`) |
| Lighthouse L1–L3 ≥ 90 | ☐ not re-measured (last 100/100/100, 08-08-2026) |
| Signed off by | ____________________  date __________ |
| Note | Wave 1 is complete only when the boxes above are ticked by a human |

## 8. Scope, open gates, next trigger

- **Scope of this pass:** probes only (no deploy, no unit restart, no DB write, no `.95` change).
- **Open gates:** (a) `.95`→`.92:8002` branded hop (needs `.95` panel access); (a2) the R5 cite-URL gap in §5b; (a3) the missing `w/samaveta.html` in §5c; (b) fresh
  Lighthouse L1–L3; (c) a human-triggered Part IV drill if a re-baseline is wanted; (d) §7 sign-off.
- **Next review trigger:** the next branded probe after any `.95` proxy/LAN change, or
  12-12-2026 (whichever is first). Re-run §3 probe 2 first — it is the cheapest discriminator
  between "repair worked" and "still 502".
- **Store discipline:** this receipt is the record; learner answers and lookup telemetry live in
  Systema (Q114), never here.

## 9. Citation hygiene for this receipt

Stable, versioned, and resolvable without the branded host:

- sense `mw.54148.1@0.1.0-dev` → live: `https://kosha.193.232.229.92.sslip.io/api/v1/sense/mw.54148.1@0.1.0-dev` (200);
  the minted Pages `resolution_url` **404s** (§5b), so treat the sense id + word page as the durable pair today
- word page `kṛ` → `https://gasyoun.github.io/kosha/w/kf.html` (`data-version 0.1.0-dev`)
- reading pack `gita-1` → `https://gasyoun.github.io/kosha/reading/data/gita-1.js` (built 2026-07-13)
