#!/usr/bin/env python3
"""Build gold-free RAG-grounded prompts for the H6253 ArticleGen eval (ADR 0001).

Retrieves local, non-gold linguistic grounding for each frozen headword:
  1. DCS corpus attestation profile from data/frequency/lemma_frequency.tsv
  2. Attested DhatuRoot candidates from data/roots/roots_frequency.tsv and
     data/e1/dhatu_crosswalk.json
  3. Attested Cologne <ls> abbreviation guardrails from citation_inventory.json

Never reads gold_gloss, gold_examples, or gold_citations into prompt context.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

from indic_transliteration import sanscript

UPASARGA_PREFIXES = (
    "abhi", "adhi", "anu", "apa", "api", "ava", "ati",
    "dur", "dus", "nir", "nis", "parA", "pari", "pra",
    "prati", "sam", "su", "ud", "upa", "vi", "A", "ni",
)

STANDARD_CITES = (
    "RV.", "AV.", "TS.", "VS.", "ŚBr.", "ChUp.", "BṛĀrUp.",
    "MBh.", "R.", "Hariv.", "Pur.", "BhP.", "VP.",
    "Mn.", "Yājñ.", "Pāṇ.", "Śāk.", "Megh.", "Ragh.", "Kum.",
    "Kāv.", "Pañcat.", "Hit.", "Suśr.", "Car.", "L.", "W.",
)


def to_iast(slp1: str) -> str:
    try:
        return sanscript.transliterate(slp1, sanscript.SLP1, sanscript.IAST)
    except Exception:
        return slp1


def load_lemma_freq(path: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            slp1 = (r.get("lemma_slp1") or "").strip()
            if not slp1:
                continue
            periods = []
            for p in (r.get("periods") or "").split("|"):
                if "=" in p:
                    k, v = p.split("=", 1)
                    try:
                        periods.append((k.split()[-1], int(v)))
                    except ValueError:
                        pass
            periods.sort(key=lambda x: -x[1])
            out[slp1] = {
                "count_all": int(r.get("count_all") or 0),
                "rank_all": int(r.get("rank_all") or 0),
                "grammar_all": (r.get("grammar_all") or "").strip(),
                "top_periods": [f"{k}:{v}" for k, v in periods[:3]],
            }
    return out


def load_dhatu_index(repo: Path) -> dict[str, list[str]]:
    """Map SLP1 root key -> list of attested root/form hints."""
    idx: dict[str, list[str]] = {}
    rf = repo / "data" / "roots" / "roots_frequency.tsv"
    if rf.exists():
        with open(rf, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                lemma_iast = (r.get("dcs_lemma") or "").strip()
                if not lemma_iast:
                    continue
                try:
                    slp1 = sanscript.transliterate(lemma_iast, sanscript.IAST, sanscript.SLP1)
                except Exception:
                    continue
                forms = "; ".join((r.get("top_attested_forms") or "").split("; ")[:3])
                hint = f"√{lemma_iast} (class {r.get('grammar_class') or '?'}; forms: {forms})"
                idx.setdefault(slp1, []).append(hint)
    dc = repo / "data" / "e1" / "dhatu_crosswalk.json"
    if dc.exists():
        cw = json.loads(dc.read_text(encoding="utf-8")).get("crosswalk", {})
        for k, v in cw.items():
            if "|" not in k:
                continue
            root_slp1 = k.split("|", 1)[1]
            aup = v.get("aupadeshika")
            if aup and root_slp1 not in idx:
                idx[root_slp1] = [f"√{to_iast(aup)} (Cologne crosswalk)"]
    return idx


def retrieve_dhatu_hints(slp1: str, dhatu_idx: dict[str, list[str]]) -> list[str]:
    candidates = [slp1]
    for pref in UPASARGA_PREFIXES:
        if slp1.startswith(pref) and len(slp1) - len(pref) >= 2:
            candidates.append(slp1[len(pref):])
    hits: list[str] = []
    seen = set()
    for cand in candidates:
        for root_slp1, hints in dhatu_idx.items():
            if len(root_slp1) >= 2 and (cand == root_slp1 or cand.startswith(root_slp1) or cand.endswith(root_slp1)):
                for h in hints:
                    if h not in seen:
                        seen.add(h)
                        hits.append(h)
                        if len(hits) >= 3:
                            return hits
    return hits


def build_rag_prompts(data_dir: Path, repo_root: Path, batch_size: int = 10) -> dict:
    sample_path = data_dir / "sample.tsv"
    inv_path = data_dir / "citation_inventory.json"
    rows = []
    with open(sample_path, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rows.append({
                "split": r["split"],
                "slp1": r["slp1"],
                "iast": r["iast"],
                "gender": r["gender"],
            })
    inv = set(json.loads(inv_path.read_text(encoding="utf-8"))) if inv_path.exists() else set()
    allowed_examples = [c for c in STANDARD_CITES if not inv or c in inv]

    lemma_freq = load_lemma_freq(repo_root / "data" / "frequency" / "lemma_frequency.tsv")
    dhatu_idx = load_dhatu_index(repo_root)

    out_dir = data_dir / "prompts_rag"
    out_dir.mkdir(parents=True, exist_ok=True)

    header = (
        "You are a Sanskrit lexicographer. For EVERY headword listed below, write one grounded "
        "dictionary article using ONLY your knowledge and the retrieved DCS/dhātu context below.\n"
        "Grounding rules:\n"
        "- Only include citations you are certain are attested for this headword; prefer [] over guessing.\n"
        f"- Any citation must be a valid Cologne abbreviation (e.g. {', '.join(allowed_examples[:12])}).\n"
        "- Prefer an attested DhatuRoot candidate from the context when applicable.\n"
        "Output STRICT JSONL: exactly one JSON object per headword, in the given order, with no markdown fences.\n"
        'Keys: "slp1", "gloss" (semicolon-separated English glosses), "examples" (0-3 IAST phrases), '
        '"citations" (0-3 abbreviations), "root" (IAST root prefixed with √).\n'
    )

    contexts = []
    n_with_dcs = 0
    n_with_dhatu = 0
    for r in rows:
        dcs = lemma_freq.get(r["slp1"])
        dhatus = retrieve_dhatu_hints(r["slp1"], dhatu_idx)
        if dcs:
            n_with_dcs += 1
        if dhatus:
            n_with_dhatu += 1
        contexts.append({
            "slp1": r["slp1"],
            "iast": r["iast"],
            "gender": r["gender"] or "unknown",
            "dcs": dcs,
            "dhatu_candidates": dhatus,
        })

    (out_dir / "rag_context.jsonl").write_text(
        "\n".join(json.dumps(c, ensure_ascii=False) for c in contexts) + "\n",
        encoding="utf-8",
    )

    n_batches = 0
    for i in range(0, len(contexts), batch_size):
        batch = contexts[i : i + batch_size]
        lines = [header, "HEADWORDS WITH RETRIEVED CONTEXT:"]
        for c in batch:
            dcs_str = (
                f"count={c['dcs']['count_all']}, rank={c['dcs']['rank_all']}, "
                f"pos={c['dcs']['grammar_all'] or '?'}, eras={','.join(c['dcs']['top_periods']) or '?'}"
                if c["dcs"]
                else "unattested in DCS lemma_frequency"
            )
            dh_str = "; ".join(c["dhatu_candidates"]) if c["dhatu_candidates"] else "none matched"
            lines.append(
                f"- slp1={c['slp1']} | iast={c['iast']} | gender={c['gender']} | "
                f"dcs=({dcs_str}) | dhatu=[{dh_str}]"
            )
        n_batches += 1
        (out_dir / f"batch_{n_batches:02d}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "n_rows": len(rows),
        "n_batches": n_batches,
        "n_with_dcs": n_with_dcs,
        "n_with_dhatu": n_with_dhatu,
        "out_dir": str(out_dir),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="data/eval/articlegen")
    ap.add_argument("--batch-size", type=int, default=10)
    args = ap.parse_args()
    repo_root = Path(__file__).resolve().parent.parent
    res = build_rag_prompts(Path(args.data), repo_root, batch_size=args.batch_size)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
