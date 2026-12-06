# 2026-12-06 — W1 branded acceptance receipt + Gītā 1.1 Friday exercise (H8811)

Two review artifacts, no product code, no data bytes:

- `docs/W1_BRANDED_ACCEPTANCE_RECEIPT_H8811_06.12.26.md` — re-probed the
  [W1 checklist](https://github.com/gasyoun/kosha/blob/main/docs/MG_LIVE_SMOKE_PACKET_W1E.md)
  on 06-12-2026 from three vantages. Unbranded gates green (`/ready` 200,
  `0.1.0-dev`, citation `mw.54148.1@0.1.0-dev` `resolved_from: live`, typed 404 miss,
  all 13 verse-1.1 Pages token pages 200 with `data-version` meta). Branded route
  **FAIL**: `samskrtam.ru/health` → 502 `kosha upstream unreachable` (external
  vantage) while WP root is 200; on the serving box the brand-proxy vhost answers 200
  on loopback and its `allow 192.168.200.95` list explains a 403 from any other peer.
  Fault localised to the `.95`→`.92:8002` hop, which needs `.95` panel access.
  Rollback recipe/identities verified present; the Part IV drill was not re-run
  (stops the prod unit — MG only). Sign-off table left for MG.
- `docs/GITA_1_1_FRIDAY_EXERCISE_H8811_06.12.26.md` +
  `docs/exercises/GITA_1_1_H8811/manifest.json` — one teacher-reviewable exercise on
  BhG 1.1 (`akurvata`, √kṛ, 3 pl. imperfect ātmanepada) for Ivan's Friday 20:00 group
  (session #86, 11-12-2026), in the shared item schema, with all four Q105 pins
  (app build `4248b6d19`, data `0.1.0-dev`, locus BhG 1.1, revision `h8811.1`),
  teacher key with accepted alternatives, a lookup time/click readout template (Q111)
  and the Q112 version-match gate that keeps assessed submission closed.

Third result — a **new finding** (receipt §5b): the live sense response mints
`cite.resolution_url = https://gasyoun.github.io/kosha/api/v1/sense/mw.54148.1@0.1.0-dev`,
but Pages serves **no** `api/` tree (`/kosha/api/` is 404), and `cite.release_asset` is null
while the only published data release is tagged `data-v0.1.0`. The citation therefore resolves
**only on the production host** — the RISKS **R5** host-only shape. Durable half today = sense
id + version-labelled word page. Fix is not attempted here (a receipt pass); it is asked in §5b.

Acceptance: `python3 -m json.tool` green on the manifest; every citation in both docs
re-probed 06-12-2026 (statuses in the receipt §3) — 22 URLs + 2 negative controls, the only
non-200 expected rows are the branded 502 and the R5 404 above. No learner data committed.
