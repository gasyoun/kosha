#!/usr/bin/env python3
"""Incrementally validate and parse existing Akshara card archives locally.

With --out a repaired run can append to a separate file without touching old
parsed data. Each accepted row records the raw SHA-256 and acquisition metadata.
Nonmatching, empty or unrecognized cards are left pending; no raw is deleted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from akshara_pilot_parse import MT_DICTS, extract_card, safe_name
from akshara_full_crawl import raw_filename

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw_akshara_full"
CRAWL_LOG = ROOT / "data" / "akshara_full" / "crawl_manifest.jsonl"
CRAWL_LOG_RU = ROOT / "data" / "akshara_full" / "crawl_manifest_ru.jsonl"
CORPUS = ROOT / "data" / "akshara_full" / "parsed_corpus.jsonl"
CORPUS_RU = ROOT / "data" / "akshara_full" / "parsed_corpus_ru.jsonl"

MANIFEST_KEY = re.compile(r"[A-Za-z0-9_.~+-]+(?:\|(mw_ru|apte_ru|pwg_ru))?")


def raw_path_for(key: str, which: str, raw_dir: Path = RAW_DIR) -> Path:
    """Prefer the case-safe filename; ensure legacy files bind to their head."""
    if not MANIFEST_KEY.fullmatch(key):
        raise ValueError("invalid key in stored manifest")
    hashed = raw_dir / raw_filename(key)
    if hashed.exists():
        return hashed
    head, _, dictpart = key.partition("|")
    safe = safe_name(head)
    return (raw_dir / f"{safe}.html" if which == "all"
            else raw_dir / f"{safe}.{dictpart}.html")


def read_successes(log: Path) -> dict[str, dict]:
    # Latest saved 200 wins, matching the crawler's single path per exact key.
    successes: dict[str, dict] = {}
    with log.open(encoding="utf-8") as entries:
        for line in entries:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("http") == 200:
                successes[rec["slp1"]] = rec
    return successes


def parsed_keys(path: Path) -> set[str]:
    with path.open(encoding="utf-8") as entries:
        return {r["slp1"] for l in entries if l.strip()
                if (r := json.loads(l)).get("q_slp1") == r["slp1"].partition("|")[0]
                and (r.get("originals") or r.get("mt"))}


def parse_file(path: Path) -> tuple[dict[str, str], str]:
    """Compatibility for scripts that inspect an archived card."""
    return extract_card(path.read_text(encoding="utf-8", errors="replace"))


def parse_record(body: bytes, provenance: dict, which: str) -> tuple[dict | None, str]:
    key = provenance["slp1"]
    head, _, code = key.partition("|")
    if not MANIFEST_KEY.fullmatch(key) or (which == "all" and code) \
            or (which == "ru" and code not in MT_DICTS):
        return None, "unexpected_key"
    digest = hashlib.sha256(body).hexdigest()
    if provenance.get("sha256") and provenance["sha256"] != digest:
        return None, "sha256_mismatch"
    articles, served = extract_card(body.decode("utf-8", "replace"))
    if not articles:
        return None, "no_recognized_panels"
    if not served:
        return None, "no_unambiguous_served_head"
    if served != head:
        return None, "wrong_served_head"
    row = {"slp1": key, "q_slp1": served,
           "provenance": {"raw_sha256": digest, "manifest_match": bool(provenance.get("sha256")),
                          "url": provenance.get("url"), "fetched_at": provenance.get("ts")}}
    if which == "all":
        row["originals"] = articles
    elif code not in articles:
        return None, "missing_requested_dictionary"
    else:
        row["dict"] = code
        row["mt"] = {code: articles[code]}
    return row, "ok"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pass", dest="which", choices=["all", "ru"], default="all")
    ap.add_argument("--log", type=Path, help="alternate acquisition manifest")
    ap.add_argument("--raw-dir", type=Path, default=RAW_DIR, help="existing HTML archive")
    ap.add_argument("--out", type=Path, help="separate append-only output for reprocessing")
    ap.add_argument("--delete-raw", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.delete_raw:
        ap.error("Raw archives are retained; --delete-raw is disabled.")
    if args.selftest:
        body = b"<body data-q-slp1='a'><article data-dict='mw' class='wide dict-entry'>x</article>"
        prov = {"slp1": "a", "sha256": hashlib.sha256(body).hexdigest()}
        row, status = parse_record(body, prov, "all")
        assert status == "ok" and row["originals"] == {"mw": "x"}
        assert parse_record(body, {**prov, "slp1": "A"}, "all")[1] == "wrong_served_head"
        assert parse_record(b"<p>broken</p>", {"slp1": "a"}, "all")[1] == "no_recognized_panels"
        print("selftest OK (synthetic; no network)")
        return 0

    log = args.log or (CRAWL_LOG if args.which == "all" else CRAWL_LOG_RU)
    if args.out is None:
        ap.error("Pass --out to a separate output file; the existing corpora are preserved.")
    out = args.out
    if (out.resolve() in {log.resolve(), CORPUS.resolve(), CORPUS_RU.resolve()}
            or out.resolve().is_relative_to(args.raw_dir.resolve())):
        ap.error("--out must not be inside your raw archive, a historical corpus or an acquisition manifest")
    recs = read_successes(log)
    done = parsed_keys(out) if out.exists() else set()
    pending: dict[str, int] = {}
    updated = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a", encoding="utf-8", newline="\n") as corpus:
        for key, provenance in recs.items():
            if key in done:
                continue
            try:
                path = raw_path_for(key, args.which, args.raw_dir)
                if path.resolve() == out.resolve():
                    raise ValueError("output is an archived input file")
                body = path.read_bytes()
                row, status = parse_record(body, provenance, args.which)
            except FileNotFoundError:
                row, status = None, "raw_not_available"
            except ValueError:
                row, status = None, "invalid_manifest_or_input"
            if row is None:
                pending[status] = pending.get(status, 0) + 1
                continue
            corpus.write(json.dumps(row, ensure_ascii=False) + "\n")
            corpus.flush()
            updated += 1
    print(json.dumps({"pass": args.which, "manifest_keys": len(recs),
                      "already_parsed": len(done), "newly_parsed": updated,
                      "pending": pending}, sort_keys=True))
    return 1 if pending else 0


if __name__ == "__main__":
    sys.exit(main())
