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

Exit 0 = no stale value found (or all fixed) · 1 = live stale value in --check · 2 = usage/IO error or unsafe automatic fix.
A structured key or ambiguous token is reported and never automatically changed;
if any such hit occurs, --fix leaves that entire file unchanged.
"""
from __future__ import annotations

import argparse
import ast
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


# Keep lexical tokens separate from delimiters. In particular, commas outside
# strings cannot join numeric elements into a grouped prose value.
JSON_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?')
YAML_QUOTED = r""""(?:[^"\\]|\\.)*"|'(?:[^']|'')*'"""
YAML_TOKEN = re.compile(YAML_QUOTED + r"|\#[^\n]*|[^\s\[\]{},:#]+")
YAML_SIMPLE_KEY = re.compile(
    r"^\s*(?:-\s+)?(?P<key>" + YAML_QUOTED + r"|[^:\s\[\]{},&*!?|>'\"]+):(?:\s+|$)"
)


def json_spans(line, following=""):
    """Return string/number spans; keys are never eligible for rewriting."""
    for token in JSON_TOKEN.finditer(line):
        value = token.group()
        quoted = value.startswith('"')
        key = quoted and (line[token.end():].lstrip() or following).startswith(":")
        # Escapes may belong to an identifier or encode part of a scalar.
        yield token.start(), token.end(), quoted, key or "\\" in value


def python_spans(text):
    """Return token spans, preserving negative literals and uncertain operations."""
    lines = text.split("\n")
    spans, arrows = {}, {}
    unsafe = []
    negative_literals = set()
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        tree = None

    # AST offsets count UTF-8 bytes; tokenize columns count characters.
    def pos(row, col):
        return row, len(lines[row - 1].encode("utf-8")[:col].decode("utf-8"))

    def bounds(item):
        return (pos(item.lineno, item.col_offset),
                pos(item.end_lineno, item.end_col_offset))

    if tree is not None:
        parents = {node.operand: node for node in ast.walk(tree)
                   if isinstance(node, ast.UnaryOp)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float, complex):
                # Fold only the signs directly attached to the leaf literal.
                # A negative value is never a positive counter. An even number
                # of minuses is a computation (protected by the outer unary).
                sign, parent = 1, parents.get(node)
                while isinstance(parent, ast.UnaryOp) and isinstance(parent.op, (ast.UAdd, ast.USub)):
                    if isinstance(parent.op, ast.USub):
                        sign *= -1
                    parent = parents.get(parent)
                if sign < 0:
                    negative_literals.add(bounds(node))
            if isinstance(node, (ast.Dict, ast.MatchMapping)):
                nodes = node.keys
            elif isinstance(node, ast.DictComp):
                nodes = [node.key]
            elif isinstance(node, ast.Set):
                nodes = node.elts
            elif isinstance(node, ast.SetComp):
                nodes = [node.elt]
            elif isinstance(node, ast.Subscript):
                nodes = [node.slice]
            elif isinstance(node, ast.UnaryOp):
                literal = (isinstance(node.operand, ast.Constant)
                           and type(node.operand.value) in (int, float, complex))
                if literal and isinstance(node.op, (ast.USub, ast.UAdd)):
                    continue
                nodes = [node]
            elif isinstance(node, (ast.Call, ast.BinOp, ast.BoolOp, ast.Compare,
                                   ast.IfExp, ast.AugAssign, ast.NamedExpr,
                                   ast.Assert, ast.MatchValue, ast.MatchClass)):
                # Method names, receiver types, call signatures, aliases and
                # arbitrary computation cannot be proved safe by a lexical gate.
                # Protect the entire expression, including nested calls,
                # receiver, positional, keyword, starred and ** arguments.
                nodes = [node]
            elif isinstance(node, ast.arguments):
                nodes = [*node.defaults, *node.kw_defaults]
            elif isinstance(node, ast.arg):
                nodes = [node.annotation]
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                nodes = [node.returns]
            else:
                continue
            for item in nodes:
                if item is not None:
                    unsafe.append(bounds(item))

    # Compress nested ranges, then advance alongside ordered tokens (linear).
    merged = []
    for start, end in sorted(unsafe):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    cursor = 0
    fdepth = 0
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            name = tokenize.tok_name[token.type]
            if name in ("FSTRING_START", "TSTRING_START"):
                fdepth += 1
            if token.type == tokenize.OP and token.string == "->":
                row, col = token.start
                arrows.setdefault(row, []).append(col)
            if token.type in (tokenize.NUMBER, tokenize.STRING, tokenize.COMMENT) or name in (
                    "FSTRING_MIDDLE", "TSTRING_MIDDLE"):
                if token.type == tokenize.NUMBER and (token.start, token.end) in negative_literals:
                    continue
                prose = token.type != tokenize.NUMBER
                while cursor < len(merged) and merged[cursor][1] <= token.start:
                    cursor += 1
                protected = (tree is None or fdepth > 0 or
                             cursor < len(merged) and token.end > merged[cursor][0])
                if token.type == tokenize.STRING:
                    prefix = re.match(r"[a-zA-Z]*", token.string).group().lower()
                    protected |= "f" in prefix or "t" in prefix or "b" in prefix or "\\" in token.string
                for row in range(token.start[0], token.end[0] + 1):
                    start = token.start[1] if row == token.start[0] else 0
                    end = token.end[1] if row == token.end[0] else len(lines[row - 1])
                    spans.setdefault(row, []).append((start, end, prose, protected))
            if name in ("FSTRING_END", "TSTRING_END"):
                fdepth -= 1
    except (tokenize.TokenError, SyntaxError):
        # A malformed tail cannot be safely interpreted. Use a conservative
        # lexical fallback with no writable spans for the entire file.
        return None, arrows
    return spans, arrows


def yaml_fallback_spans(line, grouped=False):
    """Token-bound conservative reporting for unsupported YAML grammar."""
    if grouped:
        yield 0, len(line), True, True
        return
    for token in YAML_TOKEN.finditer(line):
        value = token.group()
        prose = value.startswith(('"', "'", "#"))
        yield token.start(), token.end(), prose, True


def yaml_scalar_parts(value):
    """Split a trailing comment at a YAML scalar boundary, outside quotes."""
    quotes = re.compile(YAML_QUOTED + r"|(?<!\S)#[^\n]*")
    comment = next((m for m in quotes.finditer(value) if m.group().startswith("#")), None)
    return (value[:comment.start()].rstrip(), comment.start()) if comment else (value.rstrip(), None)


def yaml_value_kind(value):
    if not value:
        return "empty"
    if value.startswith(("[", "{")):
        try:
            json.loads(value)
        except (ValueError, RecursionError):
            return None
        return "flow"
    if re.fullmatch(YAML_QUOTED, value):
        return "quoted"
    if re.search(r"[\[\]{}:&*!?|>'\"]", value) or value.startswith(("%", "@", "\x60")):
        return None
    if JSON_TOKEN.fullmatch(value):
        return "number"
    return "plain"


def yaml_line_prefix(line):
    match = YAML_SIMPLE_KEY.match(line)
    if match:
        return match.end()
    prefix = re.match(r"^\s*-\s+", line)
    return prefix.end() if prefix else None


def yaml_simple_line(line):
    if not line.strip() or line.lstrip().startswith("#"):
        return True
    start = yaml_line_prefix(line)
    return start is not None and yaml_value_kind(yaml_scalar_parts(line[start:])[0]) is not None


def yaml_spans(line, simple, grouped=False):
    """Support simple block scalars and JSON-shaped flow values without PyYAML.

    Other YAML constructs (tags, anchors, aliases, complex/multiline keys,
    block scalars and non-JSON flow grammar) are reported, never rewritten.
    The workflow is deliberately stdlib-only.
    """
    if not simple:
        yield from yaml_fallback_spans(line, grouped)
        return
    match = YAML_SIMPLE_KEY.match(line)
    if match:
        yield match.start("key"), match.end("key"), True, True
        start = match.end()
    else:
        start = yaml_line_prefix(line)
        if start is None:
            if line.lstrip().startswith("#"):
                yield len(line) - len(line.lstrip()), len(line), True, False
            return
    value, comment = yaml_scalar_parts(line[start:])
    if comment is not None:
        yield start + comment, len(line), True, False
    kind = yaml_value_kind(value)
    if kind == "flow":
        yield from ((start + a, start + b, p, g)
                    for a, b, p, g in json_spans(value))
    elif kind in ("quoted", "plain", "number"):
        yield start, start + len(value), kind != "number", "\\" in value
    elif kind is None:
        yield from ((start + a, start + b, p, g)
                    for a, b, p, g in yaml_fallback_spans(value))


def yaml_grouped_flags(lines):
    """Conservatively avoid joining numeric cells in multiline flow syntax."""
    depth = 0
    for line in lines:
        # Ignore quoted scalars and comments before counting flow delimiters.
        visible = re.sub(YAML_QUOTED + r"|(?<!\S)#[^\n]*", "", line)
        yield depth == 0 and not re.search(r"[\[\]{}]", visible)
        depth = max(0, depth + visible.count("[") + visible.count("{")
                    - visible.count("]") - visible.count("}"))


def substitute_spans(line, spans, regex, handle):
    """Replace only validated spans, preserving every intervening byte."""
    out, cursor = [], 0
    for start, end, prose, protected in sorted(spans):
        value = line[start:end]
        out.append(line[cursor:start])
        if prose:
            out.append(regex.sub(lambda m: handle(m, protected), value))
        else:
            match = regex.fullmatch(value)
            out.append(handle(match, protected) if match else value)
        cursor = end
    out.append(line[cursor:])
    return "".join(out)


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
    blocked = []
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
        try:
            # Strict decode and byte-oriented write preserve CRLF and refuse
            # accidental loss of invalid UTF-8 outside the intended span.
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeError) as exc:
            print(f"UNSAFE: {rel_posix}: cannot read UTF-8 source ({exc})", file=sys.stderr)
            blocked.append((rel_posix, 0, "", "source unreadable"))
            continue
        original = text
        file_hits = []
        file_blocked = []
        suffix = Path(rel_posix).suffix.lower()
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
            source_lines = text.split("\n")
            py_spans, arrows = python_spans(text) if suffix == ".py" else ({}, {})
            next_nonblank = [""] * len(source_lines)
            following = ""
            for index in range(len(source_lines) - 1, -1, -1):
                next_nonblank[index] = following
                if source_lines[index].strip():
                    following = source_lines[index].lstrip()
            # YAML's unsafe grammar can extend beyond a line. Only authorize
            # fixes for files made up of simple single-line keys/scalars or
            # list items, with no block scalar, tags, aliases or complex key.
            simple_yaml = suffix == ".yml" and all(yaml_simple_line(line) for line in source_lines)
            grouped_flags = list(yaml_grouped_flags(source_lines)) if suffix == ".yml" else []
            for i, line in enumerate(source_lines, start=1):
                marker_line = line
                for column in arrows.get(i, ()):
                    marker_line = marker_line[:column] + "  " + marker_line[column + 2:]
                marker = HISTORICAL_MARKER.search(marker_line)

                def handle(m: re.Match, protected=False) -> str:
                    old = m.group(0)
                    if old in current:
                        return old
                    if allowed or marker:
                        reason = allow_reason if allowed else marker.group(0)
                        skipped.append((rel_posix, i, old, reason))
                        return old
                    new = replacement(old, claim["display"])
                    file_hits.append((rel_posix, i, old, new))
                    if protected:
                        file_blocked.append((rel_posix, i, old, "structured key or ambiguous token"))
                        return old
                    return new if args.fix else old

                if suffix == ".json":
                    spans = json_spans(line, next_nonblank[i - 1])
                elif suffix == ".py":
                    spans = (py_spans.get(i, ()) if py_spans is not None else
                             [(0, len(line), True, True)])
                elif suffix == ".yml":
                    spans = yaml_spans(line, simple_yaml, grouped_flags[i - 1])
                else:
                    spans = [(0, len(line), True, False)]
                lines.append(substitute_spans(line, spans, regex, handle))
            text = "\n".join(lines)

        if file_hits and args.fix and not file_blocked:
            try:
                if suffix == ".json":
                    json.loads(original)
                    json.loads(text)
                elif suffix == ".py":
                    ast.parse(original)
                    ast.parse(text)
            except (ValueError, SyntaxError, RecursionError):
                file_blocked.append((rel_posix, 0, "", "invalid structured source or result"))
        blocked.extend(file_blocked)
        # A protected hit prevents *all* edits to its file, including valid
        # scalar replacements elsewhere. Never print a misleading fixed record.
        committed = args.fix and not file_blocked and text != original
        if committed:
            path.write_bytes(text.encode("utf-8"))
        hits.extend((*hit, committed) for hit in file_hits)

    for rel_posix, i, old, reason in skipped:
        print(f"HISTORICAL: {rel_posix}:{i}  {old!r} skipped ({reason})")

    for rel_posix, i, old, reason in blocked:
        print(f"UNSAFE: {rel_posix}:{i} {old!r} ({reason}); manual review required", file=sys.stderr)
    if hits:
        for rel_posix, i, old, display, committed in hits:
            verb = "fixed" if committed else "STALE"
            print(f"{verb}: {rel_posix}:{i}  {old!r} -> {display!r}")
    if blocked and (args.fix or not hits):
        return 2
    if args.check and hits:
        print(f"\n{len(hits)} stale prose-number hit(s). Fix with --fix, or see H5421.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
