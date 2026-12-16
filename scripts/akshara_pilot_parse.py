#!/usr/bin/env python3
"""H3455 lane A step 3 - parse crawled akshara.ru card HTML into the restricted
benchmark corpus.

Input : data/raw_akshara_pilot/<safe>.html            (dict=all originals)
        data/raw_akshara_pilot/<safe>.<dict>_ru.html  (MT variants, pass 2)
Output: data/akshara_pilot/parsed_corpus.jsonl        (RESTRICTED tier)
        one row per headword:
          {slp1, stratum, originals:{mw,pwg,mac,likh,apte},
           mt:{mw_ru,apte_ru,pwg_ru}, provenance:{part:sha256}}

Markup contract (site v20260820-v3.7-rc3): each dictionary block is
  <article class="dict-entry" data-dict="<code>"> ... </article>
Panel attributes may appear in any order. Preserve duplicate panels in document
order; do not interpret unknown markup or empty input as proof of absence.

Usage:
  python scripts/akshara_pilot_parse.py [--selftest]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw_akshara_pilot"
OUT = ROOT / "data" / "akshara_pilot" / "parsed_corpus.jsonl"
MANIFEST = ROOT / "data" / "akshara_pilot" / "sample_manifest.jsonl"

ORIG_DICTS = ("likh", "mw", "apte", "mac", "pwg")
MT_DICTS = ("mw_ru", "apte_ru", "pwg_ru")


def safe_name(slp1: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.~-]", "_", slp1)[:80] or "_"


class _CardParser(HTMLParser):
    """Find panels by parsed HTML attributes, not raw attribute order."""
    _IGNORED = {"script", "style", "noscript", "template"}
    _CODE = re.compile(r"[a-z][a-z0-9_-]{0,47}")

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.articles: dict[str, list[str]] = {}
        self.heads: set[str] = set()
        self.depth = 0
        self.active: tuple[str, int] | None = None
        self.parts: list[str] = []
        self.ignored: list[str] = []

    def _append(self, value: str) -> None:
        if self.active and not self.ignored:
            self.parts.append(value)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self._IGNORED:
            self.ignored.append(tag)
        if self.ignored:
            return
        attributes = dict(attrs)
        head = attributes.get("data-q-slp1")
        if head:
            self.heads.add(head)
        if tag == "article":
            self.depth += 1
            code = attributes.get("data-dict") or ""
            if (self.active is None and "dict-entry" in (attributes.get("class") or "").split()
                    and self._CODE.fullmatch(code)):
                self.active = code, self.depth
                self.parts = []
                return
        self._append(self.get_starttag_text() or "")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in self._IGNORED:
            self._append(self.get_starttag_text() or "")

    def handle_endtag(self, tag: str) -> None:
        if self.ignored:
            if self.ignored[-1] == tag:
                self.ignored.pop()
            return
        if tag == "article":
            if self.active and self.depth == self.active[1]:
                frag = "".join(self.parts).strip()
                if frag:
                    self.articles.setdefault(self.active[0], []).append(frag)
                self.active = None
                self.parts = []
                self.depth = max(0, self.depth - 1)
                return
            self.depth = max(0, self.depth - 1)
        self._append(f"</{tag}>")

    def handle_data(self, value: str) -> None:
        self._append(value)

    def handle_entityref(self, name: str) -> None:
        self._append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        self._append(f"&#{name};")


def extract_card(html: str) -> tuple[dict[str, str], str]:
    """(Dictionary panel fragments, unambiguous served SLP1 head or empty).

    Fragments are archival input, not sanitized HTML for rendering. A missing,
    truncated, or unrecognized panel does not prove a dictionary head absent.
    """
    parser = _CardParser()
    parser.feed(html)
    parser.close()
    return ({code: "\n".join(blocks) for code, blocks in parser.articles.items()},
            next(iter(parser.heads)) if len(parser.heads) == 1 else "")


def extract_articles(html: str) -> dict[str, str]:
    """Compatibility for the pilot and downstream benchmark callers."""
    return extract_card(html)[0]


def sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def parse_one(slp1: str) -> dict:
    safe = safe_name(slp1)
    row: dict = {"slp1": slp1, "originals": {}, "mt": {}, "provenance": {}}

    p_all = RAW_DIR / f"{safe}.html"
    if p_all.exists():
        body = p_all.read_bytes()
        row["provenance"]["all"] = sha(body)
        arts, served = extract_card(body.decode("utf-8", "replace"))
        for code, frag in (arts if not served or served == slp1 else {}).items():
            if code in ORIG_DICTS:
                row["originals"][code] = frag

    for d in MT_DICTS:
        p = RAW_DIR / f"{safe}.{d}.html"
        if not p.exists():
            continue
        body = p.read_bytes()
        row["provenance"][d] = sha(body)
        arts, served = extract_card(body.decode("utf-8", "replace"))
        # MT page carries exactly its own dict block; keep it whole.
        if d in arts and (not served or served == slp1):
            row["mt"][d] = arts[d]
    return row


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(MANIFEST, encoding="utf-8")]

    if args.selftest:
        # AmarSa was smoke-fetched in pass 1; assert mw article extraction works.
        probe = parse_one("AmarSa")
        assert "mw" in probe["originals"], f"mw missing: {list(probe['originals'])}"
        assert "ग" in probe["originals"]["mw"] or "<" in probe["originals"]["mw"]
        print(f"selftest OK on AmarSa: originals={sorted(probe['originals'])}")
        return 0

    n = have_all = have_any_mt = 0
    fails: list[str] = []
    counts = {d: 0 for d in ORIG_DICTS}
    mt_counts = {d: 0 for d in MT_DICTS}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            slp1 = r["slp1"]
            parsed = parse_one(slp1)
            parsed["stratum"] = r["stratum"]
            if not parsed["originals"] and not parsed["mt"]:
                fails.append(slp1)
                parsed["parse_error"] = "no articles extracted"
            else:
                n += 1
                if all(d in parsed["originals"] for d in ("mw", "pwg")):
                    have_all += 1
                if parsed["mt"]:
                    have_any_mt += 1
                for d in parsed["originals"]:
                    counts[d] += 1
                for d in parsed["mt"]:
                    mt_counts[d] += 1
            f.write(json.dumps(parsed, ensure_ascii=False) + "\n")

    report = {
        "rows": len(rows), "parsed_ok": n, "parse_failures": len(fails),
        "orig_counts": counts, "mt_counts": mt_counts,
        "have_mw_and_pwg": have_all, "have_any_mt": have_any_mt,
        "fail_examples": fails[:10],
    }
    out_rep = OUT.parent / "parse_report.json"
    out_rep.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
