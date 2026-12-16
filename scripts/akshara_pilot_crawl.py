#!/usr/bin/env python3
"""H3455 lane A step 2 - polite bounded crawl of akshara.ru dict=all card pages.

Network requires owner authorization, live robots rules and successful access.
No retry on denial or challenge. Existing URL scope and append-only log retained.

Usage:
  python scripts/akshara_pilot_crawl.py --cache-dir NEW_CACHE --limit 1
Requires documented owner authorization and successful current robots checks.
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
from urllib.error import HTTPError
from datetime import datetime, timezone
from pathlib import Path

from akshara_access import AccessStopped, fetch_allowed, require_owner_authorization

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "akshara_pilot" / "sample_manifest.jsonl"
CRAWL_LOG = ROOT / "data" / "akshara_pilot" / "crawl_manifest.jsonl"
CRAWL_LOG_RU = ROOT / "data" / "akshara_pilot" / "crawl_manifest_ru.jsonl"
RAW_DIR = ROOT / "data" / "raw_akshara_pilot"

RU_DICTS = ("mw_ru", "apte_ru", "pwg_ru")

ALLOWED_URL = re.compile(r"^https://akshara\.ru/kosha\?q=[^&]+&dict=(all|mw_ru|apte_ru|pwg_ru)&script=slp1$")
THROTTLE_S = 2.0
JITTER_S = 1.0


def guarded_fetch(url: str) -> tuple[int, bytes]:
    """Only the documented historical card route is in scope."""
    if not ALLOWED_URL.fullmatch(url):
        raise AccessStopped("URL outside the supported card route")
    return 200, fetch_allowed(url, ("text/html",))


def done_keys(log: Path) -> set[str]:
    """Keys already fetched OK in `log`. For the ru pass the key carries the dict suffix."""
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
                    help="second pass: fetch dict=mw_ru|apte_ru|pwg_ru per headword")
    ap.add_argument("--cache-dir", type=Path, help="separate append-only cache")
    args = ap.parse_args()

    try:
        require_owner_authorization()
    except AccessStopped as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if (args.cache_dir is None or args.cache_dir.resolve().is_relative_to(RAW_DIR.resolve())
            or args.cache_dir.resolve().is_relative_to(CRAWL_LOG.parent.resolve())):
        ap.error("--cache-dir must name a separate cache outside the historical dataset")
    cache = args.cache_dir
    rows = [json.loads(l) for l in open(MANIFEST, encoding="utf-8")]
    cache.mkdir(parents=True, exist_ok=True)

    if not args.ru:
        log = cache / CRAWL_LOG.name
        done = done_keys(log)
        todo = [(r["slp1"], "all", r["url"]) for r in rows if r["slp1"] not in done]
    else:
        log = cache / CRAWL_LOG_RU.name
        done = done_keys(log)
        todo = []
        for r in rows:
            for d in RU_DICTS:
                key = f"{r['slp1']}|{d}"
                if key in done:
                    continue
                url = f"https://akshara.ru/kosha?q={urllib.parse.quote(r['slp1'])}&dict={d}&script=slp1"
                todo.append((key, d, url))
    if args.limit:
        todo = todo[: args.limit]
    print(f"pass={'ru' if args.ru else 'all'} manifest {len(rows)}, already-done {len(done)}, to-crawl {len(todo)}")

    ok = fail = 0
    for i, (key, tag, url) in enumerate(todo, 1):
        slp1, _, dictpart = key.partition("|")
        safe = re.sub(r"[^A-Za-z0-9_.~-]", "_", slp1)[:80] or "_"
        fname = f"{safe}.html" if not dictpart else f"{safe}.{dictpart}.html"
        t0 = time.monotonic()
        halted = False
        try:
            status, body = guarded_fetch(url)
            raw = cache / fname
            if not raw.exists():
                tmp = raw.with_suffix(".part")
                tmp.write_bytes(body)
                raw.hardlink_to(tmp)
                tmp.unlink()
            elif raw.read_bytes() != body:
                raise OSError("Existing raw preserved; archive differs, use a new cache run")
            rec = {
                "slp1": key, "stratum": next(r["stratum"] for r in rows if r["slp1"] == slp1),
                "dict": dictpart or "all", "url": url,
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "http": status, "bytes": len(body), "ms": int((time.monotonic() - t0) * 1000),
                "sha256": hashlib.sha256(body).hexdigest(),
            }
            ok += 1
        except (AccessStopped, HTTPError, OSError) as e:
            halted = isinstance(e, AccessStopped)
            rec = {"slp1": key, "stratum": "", "dict": dictpart or "all", "url": url,
                   "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "http": getattr(e, "http", getattr(e, "code", 0)),
                   "bytes": 0, "error": str(e)[:200]}
            fail += 1
        with open(log, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        if halted:
            print(rec["error"], file=sys.stderr)
            return 2
        if i % 10 == 0 or i == len(todo):
            print(f"[{i}/{len(todo)}] ok={ok} fail={fail} last={rec['http']} {key}", flush=True)
        time.sleep(THROTTLE_S + random.uniform(0, JITTER_S))
    print(f"DONE ok={ok} fail={fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
