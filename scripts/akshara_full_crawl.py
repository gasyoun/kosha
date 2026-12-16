#!/usr/bin/env python3
"""H3597 - FULL akshara.ru kosha crawl over the frozen census manifest.

Reads the frozen head manifest. Network is off by default and must follow
current robots rules on the authorized route. Respect block signals without
retries; at most one in-flight request. Existing successful rows are resumable.

Passes:
  pass 1 (default): dict=all originals, crawl_manifest.jsonl
  pass 2 (--ru):    dict=mw_ru|apte_ru|pwg_ru, crawl_manifest_ru.jsonl

Authorized use only (operator must first confirm current site access):
  python scripts/akshara_full_crawl.py --cache-dir NEW_CACHE --limit 1
Set --ru for the second pass; a fresh output directory preserves prior runs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from urllib.error import HTTPError
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from akshara_access import AccessStopped, require_owner_authorization
from akshara_pilot_crawl import THROTTLE_S, guarded_fetch
from akshara_pilot_parse import extract_card

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "akshara_full" / "head_manifest.jsonl"
CRAWL_LOG = ROOT / "data" / "akshara_full" / "crawl_manifest.jsonl"
CRAWL_LOG_RU = ROOT / "data" / "akshara_full" / "crawl_manifest_ru.jsonl"
RAW_DIR = ROOT / "data" / "raw_akshara_full"

RU_DICTS = ("mw_ru", "apte_ru", "pwg_ru")


def raw_filename(key: str) -> str:
    """Case-collision-proof raw filename.

    SLP1 case is phonemic (dvipAd != dvipad) and the census contains case
    twins, but NTFS is case-insensitive: flat <safe>.html names made one
    twin's card silently overwrite the other's (incident 28-08-2026). A
    case-sensitive hash of the EXACT key is appended to every name."""
    slp1, _, dictpart = key.partition("|")
    safe = re.sub(r"[^A-Za-z0-9_.~-]", "_", slp1)[:80] or "_"
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
    return f"{safe}__{h}.html" if not dictpart else f"{safe}__{h}.{dictpart}.html"

def verify_head(body: bytes, slp1: str) -> str:
    """Record a different served head, without requesting it again."""
    _articles, head = extract_card(body.decode("utf-8", "replace"))
    return head if head and head != slp1 else ""


def done_keys(log: Path) -> set[str]:
    """Keys already fetched OK in `log`; ru-pass keys carry the dict suffix."""
    done: set[str] = set()
    if log.exists():
        with open(log, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("http") == 200:
                    done.add(r["slp1"])
    return done


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="smoke-run cap")
    ap.add_argument("--ru", action="store_true",
                    help="pass 2: dict=mw_ru|apte_ru|pwg_ru per headword")
    ap.add_argument("--dict", dest="dict_filter", default="", choices=("", *RU_DICTS),
                    help="restrict --ru to one MT dict (H3743 recrawl: --dict pwg_ru "
                         "cuts pass-2 volume from 3x to 1x per headword)")
    ap.add_argument("--workers", type=int, default=1,
                    help="legacy option retained; fetching always uses one stream")
    ap.add_argument("--cache-dir", type=Path,
                    help="new raw cache plus append-only manifests; never replaces the historical cache")
    ap.add_argument("--manifest", default="",
                    help="alternate head manifest (repair passes), relative to repo root")
    ap.add_argument("--log", dest="log_override", default="",
                    help="alternate crawl log (repair passes), relative to repo root")
    args = ap.parse_args()
    workers = 1
    try:
        require_owner_authorization()
    except AccessStopped as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.cache_dir is None:
        ap.error("--cache-dir is required; keep the historical cache unchanged")
    if (args.cache_dir.resolve().is_relative_to(RAW_DIR.resolve())
            or args.cache_dir.resolve().is_relative_to(CRAWL_LOG.parent.resolve())
            or args.log_override):
        ap.error("Use a separate cache; per-run log files are kept in --cache-dir")
    cache_dir = args.cache_dir

    manifest_path = Path(args.manifest) if Path(args.manifest).is_absolute() \
        else ROOT / args.manifest if args.manifest else MANIFEST

    rows = [json.loads(l) for l in open(manifest_path, encoding="utf-8")]
    heads = [r["slp1"] for r in rows]
    cache_dir.mkdir(parents=True, exist_ok=True)

    if sys.platform == "win32":
        # Network I/O alone does not hold off Windows sleep; ask the OS to
        # keep the system awake for as long as this process lives.
        try:
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
        except Exception:  # noqa: BLE001 - best-effort keep-awake
            pass

    if not args.ru:
        log = cache_dir / CRAWL_LOG.name
        done = done_keys(log)
        todo = [(h, "all",
                 f"https://akshara.ru/kosha?q={urllib.parse.quote(h)}&dict=all&script=slp1")
                for h in heads if h not in done]
    else:
        log = cache_dir / CRAWL_LOG_RU.name
        done = done_keys(log)
        todo = []
        dicts = (args.dict_filter,) if args.dict_filter else RU_DICTS
        for h in heads:
            for d in dicts:
                key = f"{h}|{d}"
                if key in done:
                    continue
                todo.append((key, d,
                             f"https://akshara.ru/kosha?q={urllib.parse.quote(h)}&dict={d}&script=slp1"))
    if args.limit:
        todo = todo[: args.limit]
    print(f"pass={'ru' if args.ru else 'all'} census {len(rows)}, "
          f"already-done {len(done)}, to-crawl {len(todo)}, workers={workers}",
          flush=True)

    progress = {"i": 0, "ok": 0, "fail": 0}
    t0 = time.monotonic()

    def task(item: tuple[str, str, str]) -> bool:
        key, _tag, url = item
        slp1, _, dictpart = key.partition("|")
        fname = raw_filename(key)
        t = time.monotonic()
        halted = False
        try:
            status, body = guarded_fetch(url)
            misresolved = verify_head(body, slp1)
            raw = cache_dir / fname
            if not raw.exists():
                tmp = raw.with_suffix(".part")
                tmp.write_bytes(body)
                raw.hardlink_to(tmp)
                tmp.unlink()
            elif raw.read_bytes() != body:
                raise OSError("Existing raw preserved; archive differs, use a new cache run")
            rec = {
                "slp1": key, "dict": dictpart or "all", "url": url,
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "http": status, "bytes": len(body),
                "ms": int((time.monotonic() - t) * 1000),
                "sha256": hashlib.sha256(body).hexdigest(),
            }
            if misresolved:
                rec["misresolved"] = misresolved
            good = True
        except (AccessStopped, HTTPError, OSError) as e:
            halted = isinstance(e, AccessStopped)
            rec = {"slp1": key, "dict": dictpart or "all", "url": url,
                   "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "http": getattr(e, "http", getattr(e, "code", 0)),
                   "bytes": 0, "error": str(e)[:200]}
            good = False
        with open(log, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        progress["i"] += 1
        progress["ok" if good else "fail"] += 1
        i, ok, fail = progress["i"], progress["ok"], progress["fail"]
        if i % 50 == 0 or i == len(todo):
            rate = i / max(1e-9, time.monotonic() - t0)
            print(f"[{i}/{len(todo)}] ok={ok} fail={fail} rate={rate:.2f}/s "
                  f"last={rec['http']} {key}", flush=True)
        if halted:
            print(rec["error"], file=sys.stderr)
            return False
        time.sleep(THROTTLE_S + random.uniform(0, 1.0))
        return True

    for item in todo:
        if not task(item):
            return 2
    print(f"DONE ok={progress['ok']} fail={progress['fail']}")
    return 1 if progress["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
