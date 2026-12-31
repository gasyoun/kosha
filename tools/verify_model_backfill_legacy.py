#!/usr/bin/env python3
"""H7799 — verifier for the evidence-only model/handoff backfill on datasets.json.

Every non-null `model` must carry a citable `provenance_source` whose source
resolves: either an existing Uprava handoff card naming that model, or a
builder/notes/provenance_verified string naming it. Also checks that no row was
dropped and that only `model`, `handoff`, `provenance_*` fields changed against
an optional base manifest. Stdlib only; exit 0 on PASS, 1 on FAIL.

_Created: 31-12-2026 · Last updated: 31-12-2026_

_Dr. Mārcis Gasūns_
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_DIFF_FIELDS = ("model", "handoff", "provenance_")
CITATION = re.compile(r"^(handoff|builder|notes)-(H\d{2,6})$")
H_REF = re.compile(r"\bH\d{2,6}\b")

# Human tier+version spellings used in handoff cards vs exact model IDs in manifest.
ALIASES = {
    "claude-opus-4-8": ("opus 4.8", "claude-opus-4-8"),
    "claude-opus-5": ("opus 5", "claude-opus-5"),
    "claude-sonnet-4-6": ("sonnet 4.6", "claude-sonnet-4-6"),
    "claude-sonnet-5": ("sonnet 5", "claude-sonnet-5"),
    "claude-fable-5": ("fable 5", "claude-fable-5"),
    "claude-haiku-4-5": ("haiku 4.5", "claude-haiku-4-5"),
    "grok-4.5": ("grok 4.5", "grok-4.5"),
    "grok-4.6": ("grok 4.6", "grok-4.6"),
    "glm-5.3": ("glm 5.3", "glm-5.3"),
    "glm-5.3-flash": ("glm 5.3 flash", "glm-5.3-flash"),
    "glm-5.4": ("glm 5.4", "glm-5.4"),
    "x-preview-f-free": ("x-preview-f-free",),
    "hy4-flash-free": ("hy4 flash free", "hy4-flash-free"),
    "deepseek-v4.1-flash": ("deepseek v4.1 flash", "deepseek-v4.1-flash"),
    "kimi-code-plan-global/k3.1-pro": ("kimi-code-plan-global/k3.1-pro",),
}


def normalize(text: str) -> str:
    return text.replace("\\`", "`").lower()


def model_in_text(model: str, text: str) -> bool:
    hay = normalize(text)
    key = model.lower()
    candidates = [key] + list(ALIASES.get(key, ())) + list(ALIASES.get(key.replace(".", "-"), ()))
    if "/" in model:
        candidates.append(model.rsplit("/", 1)[-1].lower())
    if model.startswith("opencode-go/"):
        candidates.append(model[len("opencode-go/"):].lower())
    if model.endswith(" (OxAlpha)"):
        candidates.append(model[:-len(" (OxAlpha)")].lower())
    return any(token in hay for token in candidates)


def find_handoffs(explicit: str | None) -> Path | None:
    candidates = [Path(explicit)] if explicit else []
    env = os.environ.get("UPRAVA_HANDOFFS")
    if env:
        candidates.append(Path(env))
    candidates += [
        Path.home() / "Documents" / "GitHub" / "Uprava" / "handoffs",
        ROOT.parent / "Uprava" / "handoffs",
    ]
    for c in candidates:
        if c and c.is_dir():
            return c
    return None


def card_for(handoffs: Path | None, hid: str) -> Path | None:
    if handoffs is None:
        return None
    direct = sorted(handoffs.glob(f"**/{hid}-*.md"))
    if direct:
        return direct[0]
    for p in handoffs.glob("**/*.md"):
        if re.search(rf"\b{hid}\b", p.name):
            return p
    return None


def row_text(row: dict) -> str:
    return " ".join(str(row.get(k) or "") for k in
                    ("builder", "notes", "regen_checked", "title", "source_repo"))


def check_model(row: dict, handoffs: Path | None) -> list[str]:
    rid = row.get("id", "<no-id>")
    model = row.get("model")
    src = row.get("provenance_source")
    errs: list[str] = []
    if not model or not isinstance(model, str):
        return errs
    if not src or not isinstance(src, str) or not src.strip():
        return [f"{rid}: non-null model {model!r} has no provenance_source"]
    m = CITATION.match(src.strip())
    if m:
        kind, hid = m.group(1), m.group(2)
        if kind == "handoff":
            if row.get("handoff") != hid:
                errs.append(f"{rid}: {src} disagrees with row handoff {row.get('handoff')!r}")
        elif hid not in H_REF.findall(row_text(row)):
            errs.append(f"{rid}: {src} H-id not cited in builder/notes")
        card = card_for(handoffs, hid)
        if card is None:
            errs.append(f"{rid}: {src} card not found under {handoffs}")
        elif not model_in_text(model, card.read_text(encoding="utf-8", errors="ignore")):
            errs.append(f"{rid}: {src} card {card.name} does not name model {model!r}")
        return errs
    if src in ("builder", "builder-parse"):
        if model_in_text(model, row_text(row)):
            return errs
        card = card_for(handoffs, row.get("handoff") or "")
        if card is not None and model_in_text(model, card.read_text(encoding="utf-8", errors="ignore")):
            return errs
        errs.append(f"{rid}: {src} source does not name model {model!r}")
        return errs
    if src == "provenance_verified":
        pv = str(row.get("provenance_verified") or "")
        if model_in_text(model, pv):
            return errs
        card = card_for(handoffs, row.get("handoff") or "")
        if card is not None and model_in_text(model, card.read_text(encoding="utf-8", errors="ignore")):
            return errs
        errs.append(f"{rid}: provenance_verified does not cite model {model!r}")
        return errs
    errs.append(f"{rid}: unrecognized provenance_source {src!r}")
    return errs


def check_scope(old: dict, new: dict) -> list[str]:
    a, b = old.get("datasets", []), new.get("datasets", [])
    errs: list[str] = []
    if [r.get("id") for r in a] != [r.get("id") for r in b]:
        return ["row IDs or order changed (a row was dropped/added/reordered)"]
    if set(old) != set(new):
        errs.append("top-level keys changed")
    for x, y in zip(a, b):
        for k in set(x) | set(y):
            if x.get(k) == y.get(k):
                continue
            if k.startswith(ALLOWED_DIFF_FIELDS):
                continue
            errs.append(f"{x.get('id')}: forbidden change in field {k!r}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, default=ROOT / "data" / "manifest" / "datasets.json")
    ap.add_argument("--uprava-handoffs", default=None)
    ap.add_argument("--base", type=Path, default=None, help="origin/main manifest for scope check")
    ap.add_argument("--self-test", action="store_true", help="negative controls for the gate")
    args = ap.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    rows = data["datasets"]
    handoffs = find_handoffs(args.uprava_handoffs)

    failures: list[str] = []
    if handoffs is None and any(
        r.get("model") and str(r.get("provenance_source", "")).startswith(("handoff-", "builder-", "notes-"))
        for r in rows
    ):
        failures.append("Uprava handoffs directory not found (set --uprava-handoffs or UPRAVA_HANDOFFS)")

    for row in rows:
        failures.extend(check_model(row, handoffs))

    if args.base:
        failures.extend(check_scope(json.loads(args.base.read_text(encoding="utf-8")), data))

    if args.self_test:
        probe = dict(rows[0])
        probe["id"] = "<self-test>"
        probe["provenance_source"] = "handoff-H999999"
        probe["handoff"] = "H999999"
        probe["model"] = "claude-fable-5"
        assert check_model(probe, handoffs), "negative control (missing card) did not fail"
        probe2 = dict(probe)
        probe2["provenance_source"] = None
        assert check_model(probe2, handoffs), "negative control (null source) did not fail"
        probe3 = dict(rows[0])
        probe3["id"] = "<self-test-3>"
        probe3["provenance_source"] = "builder"
        probe3["builder"] = "no model named here"
        probe3["model"] = "claude-opus-4-8"
        assert check_model(probe3, handoffs), "negative control (unresolving builder) did not fail"

    filled = sum(1 for r in rows if r.get("model"))
    handoff_filled = sum(1 for r in rows if r.get("handoff"))
    cited = sum(1 for r in rows if r.get("model") and r.get("provenance_source"))
    print(f"rows={len(rows)} model_filled={filled} handoff_filled={handoff_filled} "
          f"model_with_provenance={cited}/{filled} handoffs_dir={handoffs} "
          f"self_test={'PASS' if args.self_test else 'off'}")
    if failures:
        print(f"FAIL ({len(failures)} findings):")
        for f in failures[:40]:
            print("  -", f)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
