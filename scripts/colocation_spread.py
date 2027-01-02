"""Optional, local spread projection for the existing print co-location viewer.

Input is a derived, independently checked edition/physical-page manifest, NOT
a new authority. Never infer facing sides, fills, spans, or exact article URLs.
Only the existing generator calls this; no service, DB writes, or network.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from html.parser import HTMLParser
from urllib.parse import urlsplit


class SpreadHold(ValueError):
    """Evidence cannot support this spread projection."""


def page_key(vol, page):
    if type(page) is not int or page < 1 or (vol is not None and
            (type(vol) is not int or vol < 1)):
        raise SpreadHold("invalid physical page identity")
    return f"{vol}-p{page:04d}" if vol is not None else f"p{page:04d}"


def start_key(dict_code, row):
    page, vol = row["page"], row["vol"]
    if page is None:
        return None
    if dict_code == "pwg":
        if vol is None:
            return None
        page = (page + 1) // 2  # PWG Spalte only, NOT MW/AP90
    elif vol is not None:
        return None
    return page_key(vol, page)


def _record_bytes(record):
    """Exact raw record content/identity in the existing snapshot encoding."""
    return json.dumps(dict(record), sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def read_snapshot(con, dict_code):
    """Digest exact ordered DB rows and retain each row's content identity."""
    h = hashlib.sha256()
    rows = []
    for row in con.execute(
            "SELECT L,slp1_key,pc_raw,vol,page,col,body FROM entries "
            "WHERE dict=? ORDER BY COALESCE(vol,0),page,CAST(L AS REAL),L",
            (dict_code,)):
        record = dict(row)
        raw = _record_bytes(record)
        h.update(raw)
        h.update(b"\n")
        del record["body"]
        record["record_sha256"] = hashlib.sha256(raw).hexdigest()
        rows.append(record)
    return rows, h.hexdigest()


def pwg_reverse_spans(text):
    """Consume pwg_page_index.write_reverse_view's existing TSV contract.

    All occupied columns and all_pages must agree. No interpolation between
    column marks. L is a record ID, not a homograph/headword.
    """
    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    if reader.fieldnames != ["L_id", "headword", "homonym", "volume",
                             "start_column", "page", "all_columns", "all_pages"]:
        raise SpreadHold("wrong PWG reverse index schema")
    result = {}
    for row in reader:
        rid = row["L_id"]
        if not isinstance(rid, str) or not re.fullmatch(r"L\d+(?:\.\d+)?", rid):
            raise SpreadHold("invalid PWG reverse L")
        rid = rid[1:]
        if rid in result:
            raise SpreadHold("duplicate PWG reverse L")
        columns = row["all_columns"].split(",")
        if not columns or any(not re.fullmatch(r"[1-9]\d*-\d+", c) for c in columns):
            raise SpreadHold("invalid PWG occupied column")
        pages = set()
        for label in columns:
            v, c = map(int, label.split("-"))
            if c < 1:
                raise SpreadHold("invalid PWG occupied column")
            pages.add(page_key(v, (c + 1) // 2))
        start = row["start_column"]
        if start not in columns or set(row["all_pages"].split(",")) != pages:
            raise SpreadHold("PWG reverse start/occupied page mismatch")
        v, c = map(int, start.split("-"))
        if row["page"] != page_key(v, (c + 1) // 2) or row["volume"] != str(v):
            raise SpreadHold("PWG reverse start identity mismatch")
        result[rid] = {"start": start, "pages": sorted(pages)}
    return result


def _known_url(value):
    """Allow only known Cologne scan/exact-entry authority or Kosha Pages.

    A syntactically valid URL is not evidence: caller requires a separate
    exact URL receipt, and never manufactures one from L or headword.
    """
    if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 for c in value):
        return None
    try:
        u = urlsplit(value)
    except ValueError:
        return None
    return value if (u.scheme == "https" and u.netloc in {
        "sanskrit-lexicon.uni-koeln.de", "www.sanskrit-lexicon.uni-koeln.de",
        "gasyoun.github.io"} and u.path and
        (u.netloc != "gasyoun.github.io" or u.path.startswith("/kosha/"))) else None


def _evidence(value):
    return isinstance(value, str) and bool(value.strip())


def plan_spreads(dict_code, records, source, digest, spec, *, reverse_bytes=None):
    """Create deterministic verified pairs + record membership, no bodies.

    The externally supplied page map explicitly identifies confirmed left and
    right facing pages. An unknown/missing side gives no pair, even if numbers
    look plausible. Unknown record extents make the whole dictionary's
    completeness uncertain, while known starts remain visible.
    """
    if dict_code not in {"pwg", "mw", "ap90"} or not isinstance(spec, dict):
        raise SpreadHold("unsupported spread dictionary")
    edition = spec.get("edition")
    if (not _evidence(edition) or spec.get("source") != source["csl_orig_commit"]
            or spec.get("record_sha256") != digest
            or (source["edition"] is not None and edition != source["edition"])
            or not _evidence(spec.get("page_evidence"))
            or not _evidence(spec.get("span_evidence"))):
        raise SpreadHold("edition/source/record fingerprint or evidence mismatch")
    if not isinstance(spec.get("pages"), list):
        raise SpreadHold("missing explicit facing-page map")
    pages = {}
    coords = {}
    for pg in spec["pages"]:
        if not isinstance(pg, dict):
            raise SpreadHold("malformed physical page")
        vol, num, side = pg.get("vol"), pg.get("page"), pg.get("side")
        key = page_key(vol, num)
        if (("pwg" == dict_code) != (vol is not None)
                or side not in {"left", "right", "unknown", "single"}
                or key in pages):
            raise SpreadHold("duplicate/invalid physical page or facing side")
        scan = (_known_url(pg.get("scan_url")) if pg.get("scan_for") == key and
                _evidence(pg.get("scan_evidence")) else None)
        pages[key] = {"key": key, "vol": vol, "page": num, "side": side,
                      "scan": scan}
        coords[(vol, num)] = key

    # Within this checked dictionary/edition map a scan URL is a single-page
    # claim. There is no independently verified canvas/region identity here
    # that could safely disambiguate the same URL for different physical keys.
    # Include unpaired pages and all volumes: no first-wins scan borrowing.
    scan_claims = {}
    for pg in pages.values():
        if pg["scan"] is not None:
            scan_claims.setdefault(pg["scan"], []).append(pg)
    for claims in scan_claims.values():
        if len(claims) > 1:
            for pg in claims:
                pg["scan"] = None

    if dict_code == "pwg":
        if (not isinstance(reverse_bytes, bytes) or
                hashlib.sha256(reverse_bytes).hexdigest() != spec.get("reverse_sha256")):
            raise SpreadHold("missing exact PWG reverse index")
        try:
            spans = pwg_reverse_spans(reverse_bytes.decode("utf-8"))
        except (UnicodeError, TypeError, KeyError, ValueError, AttributeError, csv.Error) as exc:
            raise SpreadHold("invalid PWG reverse index") from exc
    else:
        spans = spec.get("occupied")
        if not isinstance(spans, dict):
            raise SpreadHold("missing explicit occupied-page index")

    ids = {r["L"] for r in records}
    if len(ids) != len(records) or (set(spans) - ids):
        raise SpreadHold("record identity mismatch / extra span records")
    links = spec.get("article_links", {})
    if not isinstance(links, dict) or set(links) - ids:
        raise SpreadHold("article link identity mismatch")
    by_page = {}
    unknown = 0
    by_l = {}
    for record in records:
        rid = record["L"]
        start = start_key(dict_code, record)
        span = spans.get(rid)
        if dict_code == "pwg":
            if span is not None and span["start"] != record["pc_raw"]:
                raise SpreadHold("PWG record start differs from reverse index")
            span = span["pages"] if span is not None else None
        valid = (isinstance(span, list) and bool(span) and start in span
                 and all(isinstance(p, str) and p in pages for p in span)
                 and len(set(span)) == len(span))
        if valid:
            locs = [pages[p] for p in span]
            # Explicit, complete occupancy, not an inferred gap or another volume.
            seq = sorted(p["page"] for p in locs)
            valid = (len({p["vol"] for p in locs}) == 1 and
                     seq == list(range(seq[0], seq[-1] + 1)) and
                     seq[0] == pages[start]["page"])
        if not valid:
            unknown += 1
            span = [start] if start in pages else []
        url = links.get(rid)
        exact = (_known_url(url.get("url")) if isinstance(url, dict)
                 and url.get("dict") == dict_code and url.get("edition") == edition
                 and url.get("L") == rid and url.get("source") == spec["source"]
                 and _evidence(url.get("evidence")) else None)
        row_digest = record.get("record_sha256")
        if not isinstance(row_digest, str) or not re.fullmatch(r"[0-9a-f]{64}", row_digest):
            raise SpreadHold("missing exact record generation identity")
        by_l[rid] = {"L": rid, "slp1": record["slp1_key"],
                     "start": start, "occupied": list(span), "exact_link": exact,
                     "record_sha256": row_digest}
        for p in span:
            by_page.setdefault(p, []).append(rid)

    rank = {record["L"]: i for i, record in enumerate(records)}
    index_complete = spec.get("span_coverage") == "verified_complete"
    pairs = []
    index = {}
    for left in sorted(pages.values(), key=lambda p: (p["vol"] or 0, p["page"])):
        if left["side"] != "left":
            continue
        right_key = coords.get((left["vol"], left["page"] + 1))
        right = pages.get(right_key)
        if right is None or right["side"] != "right":
            continue
        # Both pages explicitly paired, never across a volume or unknown gap.
        sid = len(pairs)
        members = set(by_page.get(left["key"], [])) | set(by_page.get(right["key"], []))
        ordered = [by_l[rid] for rid in sorted(members, key=rank.__getitem__)]
        pairs.append({"id": sid, "pages": [left, right], "records": ordered,
                      "coverage": "complete" if unknown == 0 and index_complete else "known-only",
                      "index_complete": index_complete,
                      "unknown_records": unknown, "prev": None, "next": None})
        index[left["key"]] = index[right["key"]] = sid
    for a, b in zip(pairs, pairs[1:]):
        tail, lead = a["pages"][1], b["pages"][0]
        if tail["vol"] == lead["vol"] and tail["page"] + 1 == lead["page"]:
            a["next"], b["prev"] = b["id"], a["id"]
    return {"edition": edition, "source": spec["source"], "pairs": pairs,
            "index": index, "unknown_records": unknown, "record_sha256": digest,
            "source_identity": {"edition": source["edition"],
                                "csl_orig_commit": source["csl_orig_commit"]}}


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.chunks = []

    def handle_data(self, data):
        self.chunks.append(data)

    def handle_starttag(self, tag, attrs):
        if tag in {"br", "p", "div", "li", "tr", "h1", "h2", "h3"}:
            self.chunks.append("\n")

    def handle_endtag(self, tag):
        if tag in {"p", "div", "li", "tr", "h1", "h2", "h3"}:
            self.chunks.append("\n")


def plain_rendered_text(rendered_html):
    """Safe text of the existing sanitized article render; no raw HTML sink."""
    p = _Text()
    p.feed(rendered_html)
    p.close()
    return "".join(p.chunks).strip()


def _verify_source_identity(con, dict_code, plan):
    source = con.execute("SELECT edition,csl_orig_commit FROM sources WHERE dict=?",
                         (dict_code,)).fetchone()
    if source is None or dict(source) != plan.get("source_identity"):
        raise SpreadHold("source generation changed after spread planning")


def verify_snapshot(con, dict_code, plan):
    """Refuse rather than re-pin changed source rows, including outside a pair."""
    _verify_source_identity(con, dict_code, plan)
    _rows, digest = read_snapshot(con, dict_code)
    if digest != plan.get("record_sha256"):
        raise SpreadHold("dictionary record generation changed after spread planning")
    _verify_source_identity(con, dict_code, plan)


def spread_payload(con, dict_code, plan, pair, render):
    """Standalone projection cannot assume the caller retained its snapshot."""
    verify_snapshot(con, dict_code, plan)
    payload = _spread_payload(con, dict_code, plan, pair, render)
    verify_snapshot(con, dict_code, plan)
    return payload


def _spread_payload(con, dict_code, plan, pair, render):
    """Internal bounded per-record checks inside the generator's read snapshot.

    The adapter verifies the complete frame once after all pairs; the public
    standalone entrypoint verifies it before and after its one pair.
    """
    _verify_source_identity(con, dict_code, plan)
    items = []
    missing = 0
    keys = {p["key"] for p in pair["pages"]}
    for record in pair["records"]:
        row = con.execute("SELECT L,slp1_key,pc_raw,vol,page,col,body FROM entries WHERE dict=? AND L=?",
                          (dict_code, record["L"])).fetchone()
        if (row is None or row["L"] != record["L"] or row["slp1_key"] != record["slp1"]
                or hashlib.sha256(_record_bytes(row)).hexdigest() != record.get("record_sha256")):
            raise SpreadHold("record identity/content changed after spread planning")
        text = None
        try:
            text = plain_rendered_text(render(dict_code, row["body"]))
        except (ValueError, TypeError, RuntimeError):
            pass
        if not text:
            missing += 1
        items.append({"L": record["L"], "slp1": record["slp1"], "text": text,
                      "start": record["start"],
                      "occupied": [p for p in record["occupied"] if p in keys],
                      "exact_link": record["exact_link"]})
    _verify_source_identity(con, dict_code, plan)
    return {"dict": dict_code, "edition": plan["edition"], "source": plan["source"], "id": pair["id"],
            "record_sha256": plan["record_sha256"], "pages": pair["pages"], "records": items,
            "coverage": "complete" if pair["coverage"] == "complete" and not missing else "known-only",
            "unknown_records": pair["unknown_records"], "index_complete": pair["index_complete"],
            "unrendered": missing,
            "prev": pair["prev"], "next": pair["next"]}
