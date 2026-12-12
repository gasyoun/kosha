#!/usr/bin/env python3
"""Assemble and score the H6253 article-generation eval, with canary + negative control.

Reference solution = frozen Cologne MW gold; negative class = mutated wrong article
(H6714). The MG-labeled 5-article canary is a human act: without labels the script
reports INCONCLUSIVE and refuses any PASS.
Executed under H6253 by Hy4 flash Free (opencode-go/hy4-flash-free).
"""
import argparse
import ast
import csv
import difflib
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

from indic_transliteration import sanscript

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _eval_metrics import bootstrap_ci as _shared_bootstrap_ci  # noqa: E402
from _eval_metrics import cohen_kappa, fbeta  # noqa: E402
from _eval_metrics import paired_comparison as _shared_paired_comparison  # noqa: E402
from articlegen_report import canary_check, self_test, write_outputs  # noqa: E402

MODELS = ("glm", "deepseek")
SHORT = {"glm": "glm-5.3-flash (opencode-go)", "deepseek": "deepseek-v4.1-flash (opencode-go)"}
GLYPH = re.compile(r"[^\w\s]+", re.UNICODE)


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).lower()


def tokens(s):
    return re.findall(r"[a-z]+", plain(s))


def phrase(s):
    return re.sub(r"\s+", " ", GLYPH.sub(" ", plain(s))).strip()


def grams(s, n=3):
    t = re.sub(r"\s+", " ", plain(s)).replace(" ", "_")
    return {t[i : i + n] for i in range(max(0, len(t) - n + 1))}


def to_iast(s):
    """Cologne gold is SLP1; generated articles are IAST. Compare one script."""
    try:
        return sanscript.transliterate(str(s), sanscript.SLP1, sanscript.IAST)
    except Exception:
        return str(s)


def example_match(gen, gold):
    """Near-exact reproduction: char-3 overlap >= 0.5 after script normalisation."""
    a, b = phrase(gen), phrase(gold)
    return bool(a and b and set_f1(grams(a), grams(b)) >= 0.5)


def f1(a, b):
    if not a or not b:
        return 0.0
    hit = len(a & b)
    if not hit:
        return 0.0
    p, r = hit / len(a), hit / len(b)
    return fbeta(p, r, beta=1.0)


def set_f1(a, b):
    return f1(set(a), set(b))


def chrf(cand, gold, max_n=6, beta=2.0):
    """Pure-Python sentence chrF (Popovic 2015, whitespace-stripped, beta=2)."""
    c = re.sub(r"\s+", "", plain(cand))
    g = re.sub(r"\s+", "", plain(gold))
    if not c or not g:
        return 0.0
    precs, recs = [], []
    for n in range(1, max_n + 1):
        if len(c) < n and len(g) < n:
            continue
        cg = Counter(c[i : i + n] for i in range(max(0, len(c) - n + 1)))
        gg = Counter(g[i : i + n] for i in range(max(0, len(g) - n + 1)))
        total_c = sum(cg.values())
        total_g = sum(gg.values())
        overlap = sum(min(cg[k], gg[k]) for k in cg)
        precs.append(overlap / total_c if total_c else 0.0)
        recs.append(overlap / total_g if total_g else 0.0)
    if not precs:
        return 0.0
    avg_p = sum(precs) / len(precs)
    avg_r = sum(recs) / len(recs)
    return fbeta(avg_p, avg_r, beta=beta)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def verify_frozen_inputs(data, allow_drift=False):
    """Fail closed if frozen sample.tsv or citation_inventory.json drifted from committed SHA-256."""
    summary_path = data / "scores_summary.json"
    if allow_drift or not summary_path.exists():
        return
    committed = json.loads(summary_path.read_text(encoding="utf-8")).get("input_sha256") or {}
    checks = {
        "sample": data / "sample.tsv",
        "citation_inventory": data / "citation_inventory.json",
    }
    for key, path in checks.items():
        expected = committed.get(key)
        if expected and sha(path) != expected:
            raise SystemExit(f"FAIL: {path.name} SHA-256 mismatch vs {summary_path.name} (pass --allow-drift to override)")


def read_sample(data):
    rows = []
    with open(data / "sample.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            r["gold_examples"] = json.loads(r["gold_examples"])
            r["gold_citations"] = json.loads(r["gold_citations"])
            rows.append(r)
    return rows


PIPE = re.compile(
    r"^([^|]+?)\s*\|\s*gloss=(.*?)\s*\|\s*examples=(\[.*?\])\s*\|\s*citations=(\[.*?\])\s*\|\s*root=(.*)$"
)


def parse_line(line):
    """Accept strict JSONL and the model's pipe-format drift, never silent drop."""
    line = line.strip()
    if not line:
        return None
    if line.startswith("{"):
        try:
            obj = json.loads(line)
            return obj if obj.get("slp1") else None
        except json.JSONDecodeError:
            # One observed drift: {"slp1":vEDAtaki",...} — unquoted key value.
            m = re.match(r'\{"slp1"\s*:\s*"([^",{}\s]+)"|\{"slp1"\s*:\s*([^",{}\s]+)', line)
            if m:
                try:
                    bad = m.group(1) or m.group(2)
                    fixed = re.sub(r'^\{"slp1"\s*:\s*"?[^",{}\s]+"?', f'{{"slp1":"{bad}"', line, count=1)
                    obj = json.loads(fixed)
                    return obj if obj.get("slp1") else None
                except json.JSONDecodeError:
                    return None
            return None
    m = PIPE.match(line)
    if not m:
        return None
    try:
        examples = ast.literal_eval(m.group(3))
        citations = ast.literal_eval(m.group(4))
    except (ValueError, SyntaxError):
        return None
    return {"slp1": m.group(1).strip(), "gloss": m.group(2).strip(),
            "examples": examples, "citations": citations, "root": m.group(5).strip()}


def canonical_key(candidate, expected, iast_map):
    """Map model-side SLP1/IAST/typo key drift back onto a frozen sample key."""
    candidate = str(candidate).strip()
    if candidate in expected:
        return candidate, False
    try:
        slp1 = sanscript.transliterate(candidate, sanscript.IAST, sanscript.SLP1)
    except Exception:
        slp1 = candidate
    if slp1 in expected:
        return slp1, True
    near = difflib.get_close_matches(plain(candidate), list(iast_map), n=1, cutoff=0.7)
    if near:
        return iast_map[near[0]], True
    return None, False


def assemble(data, rows):
    """Parse model transcripts (JSONL + pipe drift) into gen[model][slp1]."""
    expected = {r["slp1"] for r in rows}
    iast_map = {plain(r["iast"]): r["slp1"] for r in rows}
    gen = {m: {} for m in MODELS}
    parse_fail = {m: 0 for m in MODELS}
    recoveries = {m: [] for m in MODELS}
    for m in MODELS:
        for p in sorted((data / "raw").glob(f"{m}_batch_*.txt")):
            saw_payload = False
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                obj = parse_line(line)
                if obj is None:
                    if line.strip() and not line.strip().startswith(">"):
                        parse_fail[m] += 1
                    continue
                key, recovered = canonical_key(obj.get("slp1"), expected, iast_map)
                if key is None:
                    parse_fail[m] += 1
                    continue
                if recovered:
                    recoveries[m].append({"file": p.name, "from": obj.get("slp1"), "to": key})
                saw_payload = True
                obj["slp1"] = key
                obj["_source"] = p.name
                gen[m][key] = obj
            if not saw_payload and p.stat().st_size:
                parse_fail[m] += 1
    return gen, parse_fail, recoveries


@lru_cache(maxsize=1)
def _attested_dhatus():
    """Load normalized attested dhātu roots from data/roots/roots_frequency.tsv and data/e1/dhatu_crosswalk.json."""
    repo = Path(__file__).resolve().parent.parent
    roots = set()
    rf = repo / "data" / "roots" / "roots_frequency.tsv"
    if rf.exists():
        with open(rf, encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("dcs_lemma"):
                    roots.add(plain(r["dcs_lemma"]).strip())
                for part in (r.get("root_iast") or "").split("/"):
                    cleaned = re.sub(r"^\s*\d+\s*", "", part).strip()
                    if cleaned:
                        roots.add(plain(cleaned))
    dc = repo / "data" / "e1" / "dhatu_crosswalk.json"
    if dc.exists():
        cw = json.loads(dc.read_text(encoding="utf-8")).get("crosswalk", {})
        for k, v in cw.items():
            if "|" in k:
                roots.add(plain(to_iast(k.split("|", 1)[1])))
            if v.get("aupadeshika"):
                roots.add(plain(to_iast(v["aupadeshika"])))
    roots.discard("")
    return frozenset(roots)


def root_ok(root, iast):
    r = plain(root).replace("√", "").strip()
    r = re.sub(r"\b(upa|sam|pra|vi|su|ati|anu|ni|apa|abhi|ud)\b", "", r).strip()
    h = plain(iast)
    if len(r) < 2 or not h:
        return False
    if r in h or h in r or any(len(r) >= 3 and r[i : i + 3] in h for i in range(len(r) - 2)):
        return True
    # Attested dhātu fallback for guṇa/vṛddhi alternations (e.g. kṛ -> kāra)
    attested = _attested_dhatus()
    return r in attested and r[0] in h


def score_one(row, obj, inv_norm):
    ge_raw = [to_iast(x) for x in row["gold_examples"]]
    ge = {phrase(x) for x in ge_raw}
    gc = {phrase(x) for x in row["gold_citations"]}
    examples = [str(x) for x in (obj.get("examples") or []) if str(x).strip()]
    citations = [str(x) for x in (obj.get("citations") or []) if str(x).strip()]
    gloss = str(obj.get("gloss") or "")
    gold_gloss = to_iast(row["gold_gloss"])
    pe = {phrase(x) for x in examples}
    pc = {phrase(x) for x in citations}
    attested_hits = sum(1 for c in pc if c in inv_norm)
    gold_hits = sum(1 for c in pc if c in gc)
    not_in_entry_hits = sum(1 for c in pc if c in inv_norm and c not in gc)
    attested = attested_hits / len(pc) if pc else 0.0
    gold_match = gold_hits / len(pc) if pc else 0.0
    gold_recall = gold_hits / len(gc) if gc else 0.0
    gold_f1 = fbeta(gold_match, gold_recall, beta=1.0)
    gold_f05 = fbeta(gold_match, gold_recall, beta=0.5)
    covered = sum(any(example_match(g, e) for e in examples) for g in ge_raw)
    ex_recall = covered / len(ge_raw) if ge_raw else 0.0
    ex_prec = sum(any(example_match(e, g) for g in ge_raw) for e in examples) / len(examples) if examples else 0.0
    ex_f1 = fbeta(ex_prec, ex_recall, beta=1.0)
    r_ok = int(root_ok(str(obj.get("root") or ""), row["iast"]))
    has_g = int(bool(gloss.strip()))
    has_e = int(bool(pe))
    n_unattested_cit = sum(1 for c in citations if phrase(c) not in inv_norm)
    n_not_in_entry_cit = sum(1 for c in citations if phrase(c) in inv_norm and phrase(c) not in gc)
    n_unmatched_ex = sum(1 for e in examples if not any(example_match(e, g) for g in ge_raw))
    any_halluc = int(n_unattested_cit > 0 or n_not_in_entry_cit > 0 or n_unmatched_ex > 0 or not has_g or not has_e or not r_ok)
    return {
        "slp1": row["slp1"],
        "split": row["split"],
        "gloss_token_f1": set_f1(tokens(gloss), tokens(gold_gloss)),
        "gloss_chr3_f1": set_f1(grams(gloss), grams(gold_gloss)),
        "gloss_chrf2": chrf(gloss, gold_gloss, max_n=6, beta=2.0),
        "example_f1": ex_f1,
        "example_recall": ex_recall,
        "citation_attestation": attested,
        "citation_gold_match": gold_match,
        "citation_gold_recall": gold_recall,
        "citation_gold_f1": gold_f1,
        "citation_gold_f05": gold_f05,
        "root_ok": r_ok,
        "n_citations": len(pc),
        "n_raw_citations": len(citations),
        "n_gold_citations": len(gc),
        "n_examples": len(pe),
        "n_raw_examples": len(examples),
        "n_gold_examples": len(ge_raw),
        "n_unattested_cit": n_unattested_cit,
        "n_not_in_entry_cit": n_not_in_entry_cit,
        "n_unmatched_ex": n_unmatched_ex,
        "any_hallucination": any_halluc,
        "has_gloss": has_g,
        "has_examples": has_e,
        "_examples": examples,
        "_gold_examples": sorted(ge),
        "_citations": citations,
        "_gold_citations": sorted(gc),
        "_root": str(obj.get("root") or ""),
    }


def taxonomy(rows, scored, inv_norm):
    out = []
    bykey = {r["slp1"]: r for r in rows}
    for m in MODELS:
        for s in scored[m]:
            row = bykey[s["slp1"]]
            if not s["has_gloss"] or not s["has_examples"]:
                out.append((m, s["slp1"], "empty_field", f"gloss={s['has_gloss']} examples={s['has_examples']}"))
            for c in s["_citations"]:
                cn = phrase(c)
                if cn not in inv_norm:
                    out.append((m, s["slp1"], "unattested_citation", f"generated citation {c!r} not in Cologne MW inventory"))
                elif cn not in {phrase(x) for x in s["_gold_citations"]}:
                    out.append((m, s["slp1"], "citation_not_in_entry", f"{c!r} attested corpus-wide but absent from {s['slp1']} entry"))
            for e in s["_examples"]:
                if not any(example_match(e, g) for g in s["_gold_examples"]):
                    out.append((m, s["slp1"], "example_not_in_gold", f"example {e!r} not in frozen Cologne entry"))
            if not s["root_ok"]:
                out.append((m, s["slp1"], "root_headword_mismatch", f"root {s['_root']!r} vs headword {row['iast']!r}"))
    return out


BOOTSTRAP_METRICS = [
    "gloss_token_f1",
    "gloss_chr3_f1",
    "gloss_chrf2",
    "example_f1",
    "example_recall",
    "citation_attestation",
    "citation_gold_match",
    "citation_gold_recall",
    "citation_gold_f1",
    "citation_gold_f05",
    "root_ok",
]


def bootstrap_ci(vals, n_boot=2000, seed=6253):
    """Deterministic percentile 95% bootstrap CI."""
    return _shared_bootstrap_ci(vals, n_boot=n_boot, seed=seed, digits=4)


def paired_comparison(vals_a, vals_b, n_boot=2000, seed=6253):
    """Paired delta (A - B), 95% bootstrap CI, and two-sided sign-flip permutation p-value."""
    return _shared_paired_comparison(vals_a, vals_b, n_boot=n_boot, seed=seed, digits=4)


def aggregate(scored, parse_fail, rows):
    out = {}
    n_main = sum(1 for r in rows if r["split"] == "main")
    keys = [
        "gloss_token_f1", "gloss_chr3_f1", "gloss_chrf2",
        "example_f1", "example_recall",
        "citation_attestation", "citation_gold_match",
        "citation_gold_recall", "citation_gold_f1", "citation_gold_f05",
        "root_ok", "has_gloss", "has_examples", "any_hallucination",
    ]
    main_by_model = {}
    for m in MODELS:
        main = sorted([s for s in scored[m] if s["split"] == "main"], key=lambda s: s["slp1"])
        assert len(main) == n_main, f"{m}: {len(main)} main rows, expected {n_main}"
        main_by_model[m] = main
        total_raw_cit = sum(s["n_raw_citations"] for s in main)
        total_raw_ex = sum(s["n_raw_examples"] for s in main)
        n_unatt = sum(s["n_unattested_cit"] for s in main)
        n_not_entry = sum(s["n_not_in_entry_cit"] for s in main)
        n_unmatched_ex = sum(s["n_unmatched_ex"] for s in main)
        n_root_mis = sum(1 - s["root_ok"] for s in main)
        n_empty = sum(1 for s in main if not s["has_gloss"] or not s["has_examples"])
        out[m] = {
            "n_main": len(main),
            "parse_failures": parse_fail[m],
            **{k: round(sum(s[k] for s in main) / len(main), 4) for k in keys},
            "ci95": {k: bootstrap_ci([s[k] for s in main]) for k in BOOTSTRAP_METRICS},
            "denominators": {
                "n_main": len(main),
                "total_generated_citations": total_raw_cit,
                "total_generated_examples": total_raw_ex,
            },
            "taxonomy_counts": {
                "unattested_citation": n_unatt,
                "citation_not_in_entry": n_not_entry,
                "example_not_in_gold": n_unmatched_ex,
                "root_headword_mismatch": n_root_mis,
                "empty_field": n_empty,
            },
            "harm_rates": {
                "unattested_citation_rate": round(n_unatt / total_raw_cit, 4) if total_raw_cit else 0.0,
                "citation_not_in_entry_rate": round(n_not_entry / total_raw_cit, 4) if total_raw_cit else 0.0,
                "example_hallucination_rate": round(n_unmatched_ex / total_raw_ex, 4) if total_raw_ex else 0.0,
                "root_mismatch_rate": round(n_root_mis / len(main), 4),
                "any_hallucination_item_rate": round(sum(s["any_hallucination"] for s in main) / len(main), 4),
            },
        }
    paired = {
        k: paired_comparison([s[k] for s in main_by_model["glm"]], [s[k] for s in main_by_model["deepseek"]])
        for k in BOOTSTRAP_METRICS
    }
    return out, paired


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/eval/articlegen")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--canary", action="store_true")
    ap.add_argument("--allow-drift", action="store_true", help="skip fail-closed input SHA-256 check")
    args = ap.parse_args()
    data = Path(args.data)
    verify_frozen_inputs(data, allow_drift=args.allow_drift)
    rows = read_sample(data)
    inv_norm = {phrase(x) for x in json.loads((data / "citation_inventory.json").read_text(encoding="utf-8"))}
    gen, parse_fail, recoveries = assemble(data, rows)
    if args.self_test:
        raise SystemExit(self_test(data, rows, inv_norm, score_one=score_one, taxonomy=taxonomy, to_iast=to_iast))
    if args.canary:
        raise SystemExit(canary_check(data, rows, inv_norm, gen, models=MODELS, score_one=score_one, cohen_kappa=cohen_kappa))
    scored = {m: [score_one(r, gen[m][r["slp1"]], inv_norm) for r in rows if r["slp1"] in gen[m]] for m in MODELS}
    missing = {m: [r["slp1"] for r in rows if r["slp1"] not in gen[m]] for m in MODELS}
    for m in MODELS:
        for key in missing[m]:
            r = next(x for x in rows if x["slp1"] == key)
            dummy = {"slp1": key, "gloss": "", "examples": [], "citations": [], "root": ""}
            scored[m].append(score_one(r, dummy, inv_norm))
    tax = taxonomy(rows, scored, inv_norm)
    for m in MODELS:
        for key in missing[m]:
            tax.append((m, key, "response_parse_failure", "no JSON object for this headword"))
    agg, paired = aggregate(scored, parse_fail, rows)
    # Persist normalised, canonical-key generations for downstream consumers.
    for m in MODELS:
        with open(data / f"gen_{m}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                if r["slp1"] in gen[m]:
                    f.write(json.dumps(gen[m][r["slp1"]], ensure_ascii=False) + "\n")
    extra = {"input_sha256": {"sample": sha(data / "sample.tsv"),
                              "citation_inventory": sha(data / "citation_inventory.json")},
             "missing": missing, "key_recoveries": recoveries}
    summary = write_outputs(data, rows, scored, tax, agg, paired, extra, MODELS, SHORT)
    print(f"PASS: {agg['glm']['n_main']} items/model scored; taxonomy instances {summary['taxonomy_examples']}")
    print(f"canary: {summary['canary']}")


if __name__ == "__main__":
    main()
