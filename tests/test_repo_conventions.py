"""Mechanical checks for repo conventions previously documented in CLAUDE.md."""

from __future__ import annotations

import ast
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_no_hardcoded_samskrtam_ru_in_cite() -> None:
    """Citation URLs must not hardcode the samskrtam.ru deployment host (RISKS.md R1/R5)."""
    cite_file = REPO_ROOT / "app" / "cite.py"
    text = cite_file.read_text(encoding="utf-8")
    assert "samskrtam.ru" not in text, "Hardcoded samskrtam.ru found in app/cite.py"


def test_sacrebleu_not_imported_unguarded_at_module_top_level() -> None:
    """sacrebleu is eval-only and absent in CI; tests must not import it unguarded at top level."""
    tests_dir = REPO_ROOT / "tests"
    offenders: list[str] = []
    for py_file in sorted(tests_dir.glob("test_*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in tree.body:
            if isinstance(node, ast.Import):
                if any(alias.name == "sacrebleu" or alias.name.startswith("sacrebleu.") for alias in node.names):
                    offenders.append(f"{py_file.name}:{node.lineno}")
            elif isinstance(node, ast.ImportFrom):
                if node.module and (node.module == "sacrebleu" or node.module.startswith("sacrebleu.")):
                    offenders.append(f"{py_file.name}:{node.lineno}")
    assert not offenders, f"Unguarded top-level sacrebleu import in: {offenders}"
