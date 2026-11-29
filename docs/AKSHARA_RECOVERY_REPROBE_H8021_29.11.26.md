_Created: 29-11-2026 · Last updated: 29-11-2026_
_Dr. Mārcis Gasūns_

Executed 29-11-2026 by DeepSeek v4.1 Flash (`openrouter/deepseek/deepseek-v4.1-flash`) via opencode, worker 1 on executor DeepSeek/opencode. Mission: [H8021](https://github.com/gasyoun/Uprava/blob/main/handoffs/H8021-DeepSeek_kosha_akshara-raw-recover-recrawl_11.11.26.md) — D18/D19 re-verification of the 27-11 honest partial ([PR #754](https://github.com/gasyoun/kosha/pull/754), [report](https://github.com/gasyoun/kosha/blob/main/docs/AKSHARA_RECOVERY_H8021_27.11.26.md)).

# H8021 — re-probe 29-11-2026: still no bodies, Drive lane needs configuring on the holding box

## 1. Verdict

**HONEST PARTIAL — re-confirmed, no new corpus content.** The 27-11 ledger recovery stands (15,268 sha256-pinned `pwg_ru` heads, 29.55% of the 51,663-head census; 0 bodies). Two things changed this pass: (a) the local MSI-side leftover probe is now **conclusive — empty** on this box (the 27-11 Mac-side SSH probe had been inconclusive because the tailnet node was down); (b) the site's block is **still engaged** (one live probe → HTTP 403), so the 11-11 "block lifted, 200 OK" premise no longer holds. The D19 archive precondition was **never triggered** — there is no raw HTML here to delete, and none was deleted.

## 2. D18 step 1 — MSI leftovers probe, LOCAL (was inconclusive, now empty here)

This box carries the crossbox SSH alias `Host msi → 127.0.0.1` (`~/.ssh/config`), so the leftovers check was run directly against its filesystem (hostname `DESKTOP-8N57E9U`, user `COMPUTER`) rather than over the down tailnet link:

| Path / channel | 29-11-2026 result |
| --- | --- |
| `D:\ClaudeTools\evidence\` | present; holds only `H*_drain_tree` snapshots (27-11), **no** akshara raw/parsed payload |
| `C:\Users\COMPUTER\Documents\GitHub\kosha\data\raw_akshara_full\` | absent (0 files) |
| `D:\ClaudeTools\profiles\claude1\Documents\GitHub\kosha\data\raw_akshara_full\` | absent |
| `C:\Users\user\Documents\GitHub\kosha\data\raw_akshara_full\` | absent |
| `parsed_corpus*.jsonl` in any kosha worktree | absent |
| bounded scan of `Documents`, `.codex`, `D:\ClaudeTools` for `raw_akshara*` / `parsed_corpus*.jsonl` | no hits |

So no surviving bodies are recoverable **from this box**. The 27-11 Mac-side probe of the same named paths remains the complementary half; this result does not contradict it (different host, both empty/unreachable). Neither half found content.

## 3. Live site re-probe (D18 step 2) — 403, stop

Single identified-UA probe, 29-11-2026 14:38 UTC:

```
curl -A 'Mozilla/5.0 (compatible; akshara-kosha-research/1.0; contact: mg@samskrtam.ru)' \
  'https://akshara.ru/kosha?q=Gfta&dict=pwg_ru&script=slp1'
→ HTTP 403, 206 bytes: "Automated collection of this site is not permitted without the owner's consent."
```

Per [FINDINGS §701](https://github.com/gasyoun/Uprava/blob/main/FINDINGS.md) an active block must not be hammered. The prior session already spent its 3 tries (200 → 403 → 2 blackholed probes); this pass adds one confirmation probe and stops. The handoff's "live 200 OK 11-11-2026" premise is stale — re-entry is only through the once-a-week success-gated [`pwgru_retry_probe.ps1`](https://github.com/gasyoun/kosha/blob/main/scripts/pwgru_retry_probe.ps1) (kosha PR #538), never a loop from a worker box.

## 4. D19 — Google Drive raw archive lane is NOT configured on this box

`rclone listremotes` here → `gdrive:` and `yadisk:` only; there is **no `gcrypt:` section** (the prior session's encrypted remote lives on the other box), and `rclone ls gdrive:kosha` → `directory not found`. Consequently no archive was created — but none was required: **no `--delete-raw`, worktree GC or cleanup ran, and zero raw files existed**, so MG's 11-11 D19 precondition ("archive raw before any deletion") never fired. Nothing was deleted; local copies stay per MG's same-day clarification.

Residual for the next lawful recrawl: the box that actually holds the new raws must have a verified Drive remote configured **before** any `--delete-raw`; do not assume `gcrypt:` exists on every executor box.

## 5. Manifest re-verification (on our data)

| Check | Result | Verdict |
| --- | --- | --- |
| `crawl_manifest_pwgru_recrawl.jsonl` sha256 | `07d85685c2bf2416a62312930cd80f9a9bde091f8707642cbef5161c84c8cdcb`, 8,749,877 B | matches 27-11 report |
| rows / `http:200` / `http:0` | 28,923 / 15,268 / 13,655 | matches |
| unique 200 heads (strip `\|pwg_ru` suffix) | 15,268; all carry 64-hex sha256 | matches |
| fetched bytes accounted | 599,126,930 | matches |
| 200 heads ⊂ frozen census | 15,268 / 15,268, **0 outside** | matches |
| `head_manifest_h8021_missing.jsonl` = census − 200 heads | 36,395 / 36,395, exact set equality | matches |
| `akshara_full_parse.py --selftest` | `selftest OK` | parse path unchanged |

Note for future sessions: the recrawl log's `slp1` field is `head|pwg_ru`; strip the `|pwg_ru` suffix before intersecting with `head_manifest.jsonl` (plain heads) or the subset check falsely reports 0.

## 6. Reconciliation vs frozen census

| Quantity | Count |
| --- | --- |
| Census heads (frozen 27-08-2026) | 51,663 |
| Heads with sha256-pinned 200 fetch metadata | 15,268 (29.55%) |
| Heads with body recovered (27-11 + 29-11) | 0 |
| Heads with parsed row recovered | 0 |
| Heads still to fetch | 36,395 (70.45%) |
| Raw files on disk / parsed corpus rows | 0 / absent |

## 7. Rights and deletion posture

RESTRICTED tier ([H3597 rights posture](https://github.com/gasyoun/kosha/blob/main/docs/AKSHARA_FULL_COVERAGE_H3597_27.08.26.md)): this report publishes only counts, URLs, hashes and timestamps — no card bodies, parsed rows or Drive contents. No deletion, no GC, no reclaim, no corpus writes.

## 8. Delivery (five fields)

- **Changed:** this dated re-probe report + changelog fragment. No scripts, no manifests, no corpus content.
- **Unchanged:** recovered manifests on `main`, H3597 crawl contract and UA, weekly retry-probe discipline, the four 27-11 GTD residuals, H3743's parked benchmark verdict.
- **Checks:** manifest sha256/row counts/census subset/missing-complement re-derived above; `akshara_full_parse.py --selftest` exit 0; live 403 probe logged; local filesystem probe logged empty.
- **Risks:** block still engaged → no lawful recrawl path until the weekly probe goes green; Drive remote mismatch could bite the next archive-before-delete step; H3743 still lacks its full-corpus input.
- **Inspect:** this report §2–§6 → the 27-11 report §4–§6 → the recovered manifest → the weekly probe script.
