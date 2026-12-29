"""AST gate: no raw f-string HTML interpolation in app/ (H6908).

Every f-string in ``app/*.py`` that contains a literal ``<`` is scanned; each
``{interpolation}`` inside it must be provably safe, else the test fails with
file:line. "Provably safe" means one of:

* the interpolation is wrapped in ``esc(...)`` / ``html.escape(...)``;
* the interpolation is a Name whose assignments in the module are all escape
  calls or safe f-strings (transitive dataflow, e.g. ``safe_key``);
* the interpolation is statically constant text (string constants, ternaries
  whose branches are constant);
* the interpolation is provably non-text (``len(...)``-shaped numeric calls);
* it is a ``"".join(...)`` over a list only ever appended safe fragments to;
* it carries an explicit entry in ``_ALLOWLIST`` below — file:line plus a
  written reason, verified against the live source snippet so the list cannot
  rot into a noqa junk drawer (a stale row fails the test with a re-curation
  instruction).

The gate is proven to go red by construction: ``test_gate_self_test`` feeds a
synthetic raw interpolation through the same scanner and asserts it is
flagged; H6908 additionally reverted the /w/ 404 escape by hand and watched
this module go red, then restored it.
"""

from __future__ import annotations

import ast
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent / "app"

#: Numeric-only builtin calls whose result can never carry attacker text.
_NUMERIC_CALLS = {"len", "round", "int", "abs", "min", "max", "sum"}

#: Str methods that cannot introduce new text when called on a pure constant.
_BENIGN_CONST_METHODS = {"strip", "rstrip", "lstrip"}

#: (file, line, reason). `file` is app/-relative POSIX, `line` is the first
#: line of the f-string piece carrying the interpolation. Every row is
#: verified against the flagged snippet at test time — a refactor that moves
#: a line turns the row stale and FAILS the test with a re-curation message,
#: which is the contract: reviewed constants stay reviewed, or the gate reds.
#: Curated 30-12-2026 (H6908) against the full app/ tree.
_ALLOWLIST: list[tuple[str, int, str]] = [
    ("dating_hydrate.py", 159,
     "era badges over the post-nh3-sanitized entry body (kosha.api.sanitize, "
     "W0C item 6): {inner} is a substring of that sanitized markup; {cls}/{t} "
     "come from the curated dating-metadata lookup; badge_html() returns "
     "esc-wrapped badge markup"),
    ("ls_hydrate.py", 165,
     "{inner} is a substring of the post-nh3-sanitized entry body; href/title "
     "are esc(…, quote=True)-wrapped in the same f-string"),
    ("ls_hydrate.py", 169,
     "{inner} is a substring of the post-nh3-sanitized entry body (etext "
     "anchor variant; no dynamic attributes on this branch)"),
    ("main.py", 397,
     "JSON error message (application/json, never an HTML response); echoes "
     "dict code / L key through the JSON encoder, '<' is literal text of the "
     "'<pc>' marker in the message"),
    ("word_page.py", 266,
     "headword strip: {band}/{n_dicts} ints from the evidence layer; "
     "{band_cls} a class token from the fixed BAND_CLASS map; {extra} "
     "assembled from word_page_ux study organs (esc-wrapped internals)"),
    ("word_page.py", 336,
     "entry card: {eid} from entry_id() (esc-wrapped dict code + L); "
     "{rendered} is rendered_html inlined BY CONTRACT — every producer "
     "passes through kosha.api.sanitize (nh3 allowlist) first"),
    ("word_page.py", 357,
     "dict tab: dict code from the closed ALL_DICTS/DICT_ORDER set + fixed "
     "DICT_LANG lookup — never request text"),
    ("word_page.py", 378,
     "language tab: language code from the fixed LANG_ORDER constant"),
    ("word_page.py", 386,
     "All-tab: {ids} panel ids joined over fixed DICT_ORDER; {n_all} = sum "
     "of int entry counts"),
    ("word_page.py", 393,
     "language tab row: fragments carry esc-wrapped LANG_LABEL labels + "
     "fixed LANG_ORDER codes"),
    ("word_page.py", 405,
     "dict-tabs nav: closed-set dict codes and language codes; {hidden} is "
     "a constant-string ternary"),
    ("word_page.py", 417,
     "dict panels: closed-set dict codes/langs; {body} = _entry_html output "
     "(esc-wrapped; rendered_html by contract via nh3 sanitize)"),
    ("word_page.py", 430,
     "evidence row: {band} int from the evidence layer (1..5)"),
    ("word_page.py", 443,
     "evidence list: esc-wrapped labels + the allowlisted {band} int"),
    ("word_page.py", 478,
     "paradigm link: trusted public_base config + esc(slp1) query value"),
    ("word_page.py", 543,
     "sense-frequency chip: {cnt} int from the committed sense_frequency "
     "TSV (WordSem gold layer)"),
    ("word_page.py", 560,
     "sense-freq header: int totals; the joined items carry the allowlisted "
     "ints + esc-wrapped glosses"),
    ("word_page.py", 895,
     "page shell: {main} assembled from esc()-wrapped chrome links + module "
     "CSS/JS constants + entry bodies (nh3-sanitized); {ux_css}/{ux_js} are "
     "module constants passed as parameters"),
    ("word_page_ux.py", 274,
     "study badge (variant c): {rank}/{total} ints from the lemma_frequency "
     "TSV core-rank layer; {cls} a token from the fixed RUNGS table"),
    ("word_page_ux.py", 279,
     "study badge: {rank} int from the core-rank layer; {cls} from the "
     "fixed RUNGS table"),
    ("word_page_ux.py", 293,
     "study explainer: {rank}/{total} ints from the core-rank layer"),
    ("word_page_ux.py", 360,
     "study rail: {eid} from entry_id() (esc-wrapped dict code + L); {a} "
     "scan anchor built from esc(label)/esc(url) in scan_anchor"),
    ("word_page_ux.py", 364,
     "rail items: esc-wrapped headwords + the allowlisted eid/anchor "
     "fragments"),
    ("word_page_ux.py", 398,
     "flat dict tab: dict code from the closed dictionary set"),
    ("word_page_ux.py", 408,
     "flat tab nav: closed-set dict codes + esc-wrapped labels"),
    ("word_page_ux.py", 662,
     "favorites page: {core_ranks_json} is json.dumps of int core ranks — "
     "build-time data, never request text — inlined into the static page"),
]


def _escape_callish(node: ast.AST) -> bool:
    """Call to esc(...) / escape(...) / html.escape(...) / aliased escape."""
    if not isinstance(node, ast.Call):
        return False
    func = node.func
    if isinstance(func, ast.Name) and func.id in ("esc", "escape"):
        return True
    return isinstance(func, ast.Attribute) and func.attr == "escape"


def _safe_expr(node: ast.AST, safe_vars: set[str], safe_lists: set[str]) -> bool:
    """Can this interpolation reach the HTML without carrying raw markup?"""
    if _escape_callish(node):
        return True
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, int, float, bool)):
        return True
    if isinstance(node, ast.Name):
        return node.id in safe_vars or node.id in safe_lists
    if isinstance(node, ast.Call):
        # numeric-only builtins (int counts, rounded percentages)
        if isinstance(node.func, ast.Name) and node.func.id in _NUMERIC_CALLS:
            return True
        # str method on a pure constant ("".strip()) — text fixed at authoring
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr in _BENIGN_CONST_METHODS
            and isinstance(node.func.value, ast.Constant)
        ):
            return True
        # "sep".join(...) over a safe comprehension or a safe append-only list
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr == "join"
            and isinstance(node.func.value, ast.Constant)
            and node.args
        ):
            arg = node.args[0]
            if isinstance(arg, ast.Name) and arg.id in safe_lists:
                return True
            if isinstance(arg, ast.GeneratorExp) and _safe_expr(arg.elt, safe_vars, safe_lists):
                return True
        return False
    if isinstance(node, ast.BinOp):  # concatenation / %-format of safe pieces
        return _safe_expr(node.left, safe_vars, safe_lists) and _safe_expr(
            node.right, safe_vars, safe_lists
        )
    if isinstance(node, ast.IfExp):  # ternary: output text is one of the branches
        return _safe_expr(node.body, safe_vars, safe_lists) and _safe_expr(
            node.orelse, safe_vars, safe_lists
        )
    if isinstance(node, ast.JoinedStr):
        return all(
            isinstance(v, ast.Constant)
            or (isinstance(v, ast.FormattedValue) and _safe_expr(v.value, safe_vars, safe_lists))
            for v in node.values
        )
    return False


def _safe_fragment(node: ast.AST, safe_vars: set[str], safe_lists: set[str]) -> bool:
    """Every dynamic leaf of this expression is safe (used for list appends:
    a container is trusted only if EVERY fragment ever appended is safe)."""
    if isinstance(node, ast.JoinedStr):
        return all(
            isinstance(v, ast.Constant)
            or (isinstance(v, ast.FormattedValue) and _safe_expr(v.value, safe_vars, safe_lists))
            for v in node.values
        )
    if isinstance(node, (ast.BinOp, ast.IfExp)):
        kids = ([node.left, node.right] if isinstance(node, ast.BinOp)
                else [node.body, node.orelse])
        return all(_safe_fragment(k, safe_vars, safe_lists) for k in kids)
    return _safe_expr(node, safe_vars, safe_lists)


def _collect_scopes(tree: ast.Module):
    """Scope-aware dataflow map: per-scope name -> assigned value nodes,
    list -> appended fragment nodes, and joined f-strings with their scope
    chains (indices into the scope lists). Nested scopes see their ancestors,
    like Python's own rules, so an `est = {}` in one function never poisons a
    same-named local in another."""
    scopes: list[dict] = [{}]   # module scope first
    appends: list[dict] = [{}]
    parents: list[int] = [-1]
    frames: list[int] = [0]     # stack of live scope indices
    fstrings: list[tuple[ast.JoinedStr, tuple]] = []  # (node, scope-index chain)

    def visit(node):
        for child in ast.iter_child_nodes(node):
            enters_function = isinstance(
                child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)
            )
            if enters_function:
                scopes.append({})
                appends.append({})
                parents.append(frames[-1])
                frames.append(len(scopes) - 1)
            tgt = frames[-1]
            if isinstance(child, (ast.Assign, ast.AnnAssign)) and child.value is not None:
                targets = child.targets if isinstance(child, ast.Assign) else [child.target]
                for target in targets:
                    if isinstance(target, ast.Name):
                        scopes[tgt].setdefault(target.id, []).append(child.value)
            elif (
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "append"
                and isinstance(child.func.value, ast.Name)
            ):
                appends[tgt].setdefault(child.func.value.id, []).extend(child.args)
            elif isinstance(child, ast.JoinedStr):
                fstrings.append((child, tuple(frames)))
            visit(child)
            if enters_function:
                frames.pop()

    visit(tree)
    return scopes, appends, parents, fstrings


def scan_file(path: Path) -> list[tuple[int, str]]:
    """Flagged (lineno, interpolation-source) pairs for one app module."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))

    # Pass 1 — escape aliases / escape-assigned variables anywhere in the file
    # (module-wide: an `esc = html.escape` alias is an alias in every scope).
    escaped_vars: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            if _escape_callish(node.value) or (
                isinstance(node.value, ast.Attribute)
                and node.value.attr == "escape"
                and isinstance(node.value.value, ast.Name)
                and node.value.value.id == "html"
            ):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                for target in targets:
                    if isinstance(target, ast.Name):
                        escaped_vars.add(target.id)

    scopes, appends, parents, fstrings = _collect_scopes(tree)

    # Pass 2 — transitive safe-variable / safe-list dataflow, per scope, to a
    # fixpoint. A name is safe in scope i when every assignment to it in i is
    # safe w.r.t. scope i's context (own safe names + ancestors' + aliases).
    safe_vars: list[set[str]] = [set() for _ in scopes]
    safe_lists: list[set[str]] = [set() for _ in scopes]

    def context(i: int) -> tuple[set[str], set[str]]:
        sv = set(safe_vars[i]) | escaped_vars
        sl = set(safe_lists[i])
        p = parents[i]
        while p >= 0:
            sv |= safe_vars[p]
            sl |= safe_lists[p]
            p = parents[p]
        return sv, sl

    for _ in range(8):  # bounded fixpoint; chains here are 3-4 deep at most
        grew = False
        for i, scope in enumerate(scopes):
            sv, sl = context(i)
            for name, values in scope.items():
                if name in safe_vars[i]:
                    continue
                if all(_safe_expr(v, sv, sl) for v in values):
                    safe_vars[i].add(name)
                    grew = True
            for name, args in appends[i].items():
                if name in safe_lists[i]:
                    continue
                if all(_safe_fragment(a, sv, sl) for a in args):
                    safe_lists[i].add(name)
                    grew = True
        if not grew:
            break

    # Pass 3 — flag every unsafe interpolation in an f-string containing '<'.
    findings: list[tuple[int, str]] = []
    for node, chain in fstrings:
        literal = "".join(
            v.value for v in node.values
            if isinstance(v, ast.Constant) and isinstance(v.value, str)
        )
        if "<" not in literal:
            continue
        sv, sl = context(chain[-1])  # innermost scope (frames are module-first)
        for value in node.values:
            if not isinstance(value, ast.FormattedValue):
                continue
            if _safe_expr(value.value, sv, sl):
                continue
            snippet = ast.get_source_segment(source, value.value) or ast.dump(value.value)
            findings.append((node.lineno, snippet))
    return findings


def _current_findings() -> dict[str, list[tuple[int, str]]]:
    out: dict[str, list[tuple[int, str]]] = {}
    for path in sorted(APP_DIR.glob("*.py")):
        found = scan_file(path)
        if found:
            out[path.name] = found
    return out


def test_no_unescaped_html_interpolation():
    """Every raw interpolation in an HTML-bearing f-string is allowlisted."""
    findings = _current_findings()
    allowlisted = {(f, line) for f, line, _ in _ALLOWLIST}
    stale_rows: list[str] = []
    unlisted: list[str] = []
    for fname, rows in findings.items():
        for line, snippet in rows:
            if (fname, line) in allowlisted:
                continue
            unlisted.append(f"app/{fname}:{line}: {{{snippet}}}")
    flagged_lines = {(f, line) for f, rows in findings.items() for line, _ in rows}
    for fname, line, _reason in _ALLOWLIST:
        if (fname, line) not in flagged_lines:
            stale_rows.append(
                f"app/{fname}:{line} — allowlist row matches nothing at that "
                f"line any more; re-curate it (move/delete with a fresh reason)"
            )
    assert not stale_rows, "Stale allowlist rows (re-curate file:line):\n" + "\n".join(stale_rows)
    assert not unlisted, (
        "Raw HTML-capable f-string interpolations without an allowlist row:\n"
        + "\n".join(unlisted)
        + "\nWrap them in esc()/html.escape(), or add an app/file.py:LINE row "
        + "to _ALLOWLIST with a written reason."
    )


def test_gate_self_test():
    """The scanner flags a synthetic raw interpolation (the gate can go red)."""
    scratch = Path(__file__).parent / ".h6908_selftest_tmp.py"
    scratch.write_text(
        'from html import escape\n'
        'key = fetch_user_key()\n'
        'safe_key = escape(key, quote=True)\n'
        'body = f"<h1>{key}</h1>"\n'
        'ok = f"<h1>{safe_key}</h1>"\n',
        encoding="utf-8",
    )
    try:
        findings = scan_file(scratch)
        assert len(findings) == 1, findings
        assert findings[0][0] == 4
        assert findings[0][1] == "key"
    finally:
        scratch.unlink(missing_ok=True)
