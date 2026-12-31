#!/usr/bin/env python3
"""check_prose_number_drift.py — refuse a stale hand-copied number in prose (H5421).

_Created: 24-09-2026 · Last updated: 24-09-2026_

Self-contained per-repo twin of Uprava's central checker
(https://github.com/gasyoun/Uprava/blob/main/tools/prose_number_drift.py, which
is the actual fix/log engine and the one that reads/writes
data/prose_drift_log.tsv). This script exists only so pre-commit and this
repo's own CI can catch a *new* stale copy of a pinned number landing in a
living doc, without needing network access to Uprava (a private repo) at
hook/CI time. Claims: scripts/prose_number_drift_claims.json (id, current
display value, retired stale forms, paths this repo never auto-corrects —
CHANGELOG.md and any file under changelog_queue/, matching Uprava's MG Q2
ruling that changelogs are frozen narrative, drift only logged centrally).

Usage:
    python scripts/check_prose_number_drift.py --check [PATH ...]
    python scripts/check_prose_number_drift.py --fix   [PATH ...]

No PATH given -> scans the whole repo (CI use). PATHs given (pre-commit passes
staged files) -> scans only those. Historical and explicitly frozen hits are
reported as skipped; only live hits can be fixed.

Exit 0 = no stale value found (or all fixed) · 1 = stale value(s) found in --check · 2 = usage/IO error.
"""
from __future__ import annotations

import argparse
import fnmatch
import io
import json
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAIMS_PATH = ROOT / "scripts" / "prose_number_drift_claims.json"
SCAN_EXTS = {".md", ".txt", ".tex", ".py", ".json", ".yml"}
# Historical evidence must remain visible without becoming a live assertion.
HISTORICAL_MARKER = re.compile(
    r"→|->|\b(?:then-|pre-|since\b|before\b|was\b|vintage\b|frozen\b|v0\.4\.0\b|H\d{3,5}\b)",
    re.IGNORECASE,
)
SKIP_DIR_NAMES = {".git", "node_modules", "dist", "build", "__pycache__", ".venv", "vendor", ".claude"}
# .claude/ -- a repo directory may hold gitignored embedded worktree checkouts
# (.claude/worktrees/<name>/) from other Claude sessions; those are full stale
# filesystem copies of the repo's own tracked files and would otherwise surface
# as phantom "would-fix"/"logged-only" hits that no commit can ever clear.


def load_claims() -> list[dict]:
    return json.loads(CLAIMS_PATH.read_text(encoding="utf-8"))["claims"]


def number_forms(value: str) -> set[str]:
    """Recognize both prose display and its compact code/JSON spelling."""
    forms = {value}
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", value):
        forms.add(value.replace(",", ""))
    return forms


def build_regex(claim: dict) -> re.Pattern:
    values = {form for value in [*claim["stale_values"], claim["display"]]
              for form in number_forms(value)}
    grouped = sorted((v for v in values if "," in v), key=lambda v: (-len(v), v))
    compact = sorted(values - set(grouped), key=lambda v: (-len(v), v))
    patterns = []
    if grouped:
        # Preserve the original grouped-number boundary against substrings.
        patterns.append(r"(?<![\d,])(?:" + "|".join(map(re.escape, grouped)) + r")(?![\d,])")
    if compact:
        # JSON commas are separators, not part of a compact decimal.
        patterns.append(r"(?<!\w)(?:" + "|".join(map(re.escape, compact)) + r")(?!\w)")
    return re.compile("|".join(patterns))


# Match individual JSON lexical tokens rather than a run across a comma.
# Grouped prose values are eligible only inside a JSON string.
JSON_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?')


def substitute_json_line(line, regex, handle):
    def token_sub(token):
        value = token.group(0)
        if value.startswith('"'):
            return regex.sub(handle, value)
        match = regex.fullmatch(value)
        return handle(match) if match else value

    return JSON_TOKEN.sub(token_sub, line)


def python_annotation_arrows(text):
    """Locate real Python return annotation arrows, not prose in strings/comments."""
    arrows = {}
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.OP and token.string == "->":
                row, column = token.start
                arrows.setdefault(row, []).append(column)
    except (tokenize.TokenError, SyntaxError):
        # Preserve markers elsewhere, even in an incomplete Python file.
        pass
    return arrows


def replacement(old: str, display: str) -> str:
    # Never introduce a thousands separator into a numeric code/JSON token.
    if old.isdecimal() and display.replace(",", "").isdecimal():
        return display.replace(",", "")
    return display


def is_allowed(rel_posix: str, allow_globs: list[str]) -> bool:
    # a slash-free pattern (e.g. "CHANGELOG.md") matches by BASENAME at any
    # depth -- H5421 bug: a plain fnmatch(rel_posix, "CHANGELOG.md") only
    # matched a root-level file, silently missing every nested CHANGELOG.md
    # (SanskritLexicography alone has 3, SanskritGrammar 11, github-spine 5).
    # A pattern containing "/" still matches the full relative path as before.
    name = rel_posix.rsplit("/", 1)[-1]
    for pat in allow_globs:
        target = rel_posix if "/" in pat else name
        if fnmatch.fnmatch(target, pat):
            return True
    return False


def candidate_files(explicit: list[str]) -> list[Path]:
    if explicit:
        return [Path(p) for p in explicit if Path(p).suffix.lower() in SCAN_EXTS]
    out = []
    for p in ROOT.rglob("*"):
        if p.is_dir() or p.suffix.lower() not in SCAN_EXTS:
            continue
        if any(part in SKIP_DIR_NAMES for part in p.relative_to(ROOT).parts[:-1]):
            continue
        out.append(p)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("paths", nargs="*")
    args = ap.parse_args(argv)
    if not args.check and not args.fix:
        args.check = True

    try:
        claims = load_claims()
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read {CLAIMS_PATH}: {exc}", file=sys.stderr)
        return 2

    hits = []
    skipped = []
    for path in candidate_files(args.paths):
        if not path.exists():
            continue
        try:
            rel_posix = path.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            continue
        if path.resolve() == CLAIMS_PATH.resolve():
            # The stale-value vocabulary itself is configuration, not prose.
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        changed = False
        for claim in claims:
            allowed = is_allowed(rel_posix, claim.get("allow_paths", []))
            reasons = claim.get("allow_reasons", {})
            allow_reason = next(
                (reason for pat, reason in reasons.items()
                 if is_allowed(rel_posix, [pat])),
                "existing frozen changelog allowlist",
            )
            regex = build_regex(claim)
            current = number_forms(claim["display"])
            lines = []
            suffix = Path(rel_posix).suffix.lower()
            arrows = python_annotation_arrows(text) if suffix == ".py" else {}
            for i, line in enumerate(text.split("\n"), start=1):
                marker_line = line
                for column in arrows.get(i, ()):
                    marker_line = marker_line[:column] + "  " + marker_line[column + 2:]
                marker = HISTORICAL_MARKER.search(marker_line)

                def handle(m: re.Match) -> str:
                    old = m.group(0)
                    if old in current:
                        return old
                    if allowed or marker:
                        reason = allow_reason if allowed else marker.group(0)
                        skipped.append((rel_posix, i, old, reason))
                        return old
                    new = replacement(old, claim["display"])
                    hits.append((rel_posix, i, old, new))
                    return new if args.fix else old

                lines.append(substitute_json_line(line, regex, handle)
                             if suffix == ".json" else regex.sub(handle, line))
            new_text = "\n".join(lines)
            if new_text != text:
                text = new_text
                changed = True
        if changed:
            path.write_text(text, encoding="utf-8")

    for rel_posix, i, old, reason in skipped:
        print(f"HISTORICAL: {rel_posix}:{i}  {old!r} skipped ({reason})")

    if hits:
        for rel_posix, i, old, display in hits:
            verb = "fixed" if args.fix else "STALE"
            print(f"{verb}: {rel_posix}:{i}  {old!r} -> {display!r}")
    if args.check and hits:
        print(f"\n{len(hits)} stale prose-number hit(s). Fix with --fix, or see H5421.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
