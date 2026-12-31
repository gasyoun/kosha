"""H6910 regression controls; no corpus or network needed."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_prose_number_drift as gate


class MemoryFile:
    def __init__(self, name, text):
        self.path = gate.ROOT / name
        self.text = text
        self.writes = 0

    def exists(self):
        return True

    def resolve(self):
        return self.path

    def read_text(self, **kwargs):
        return self.text

    def write_text(self, text, **kwargs):
        self.text = text
        self.writes += 1


class ProseNumberDriftTest(unittest.TestCase):
    def run_gate(self, name, content, mode="--check"):
        f = MemoryFile(name, content)
        out, err = io.StringIO(), io.StringIO()
        with patch.object(gate, "candidate_files", return_value=[f]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = gate.main([mode])
        return rc, out.getvalue(), err.getvalue(), f

    def test_code_and_json_red(self):
        old = str(323_425)
        for name, content in (
            ("fixture.py", f"# live count {old}"),
            ("fixture.json", f'[1,{old}]'),
            ("fixture.yml", f"count: {old}"),
            ("fixture.md", f"live count {int(old):,}"),
        ):
            with self.subTest(name=name):
                rc, out, _, f = self.run_gate(name, content)
                self.assertEqual(rc, 1)
                self.assertIn("STALE:", out)
                self.assertEqual(f.writes, 0)

    def test_current_and_larger_identifiers_green(self):
        current = str(323_422)
        old = str(323_425)
        for content in (f"count = {current}", f"count = {int(current):,}",
                        f"count = 9{old}0", f"item_{old}_suffix"):
            with self.subTest(content=content):
                self.assertEqual(self.run_gate("fixture.py", content)[0], 0)

    def test_historical_report_and_preserve_in_fix(self):
        old = str(323_425)
        for marker in ("then-", "pre-", "was ", "since ", "before ",
                       "vintage ", "frozen ", "v0.4.0 ", "H6910 ", "→ "):
            content = f"# {marker}{old}"
            for mode in ("--check", "--fix"):
                with self.subTest(marker=marker, mode=mode):
                    rc, out, _, f = self.run_gate("fixture.py", content, mode)
                    self.assertEqual(rc, 0)
                    self.assertIn("HISTORICAL:", out)
                    self.assertIn(marker.strip(), out)
                    self.assertEqual(f.text, content)
                    self.assertEqual(f.writes, 0)

    def test_frozen_allow_reason(self):
        content = json.dumps({"rows": 323_425})
        rc, out, _, f = self.run_gate(
            "data/manifest/frozen/data-v0.4.0.datasets.json", content, "--fix")
        self.assertEqual(rc, 0)
        self.assertIn("immutable versioned manifest", out)
        self.assertEqual(f.text, content)
        self.assertEqual(f.writes, 0)

    def test_fix_preserves_compact_syntax_and_historical_line(self):
        old = str(323_425)
        current = 323_422
        content = f'[1,{old}]'
        rc, out, _, f = self.run_gate("fixture.json", content, "--fix")
        self.assertEqual(rc, 0)
        self.assertIn("fixed:", out)
        self.assertEqual(json.loads(f.text), [1, current])
        code = f"# then-{old}\ncount = {old}\n"
        rc, out, _, f = self.run_gate("fixture.py", code, "--fix")
        self.assertEqual(rc, 0)
        self.assertEqual(f.text, f"# then-{old}\ncount = {current}\n")
        compile(f.text, "fixture.py", "exec")

    def test_real_cli_json_tokens_and_annotation_arrow(self):
        old = 323_425
        current = 323_422
        fixtures = (
            ("pair.json", f"[{old // 1000},{old % 1000}]", f"[{old // 1000},{old % 1000}]", 0),
            ("pair.json", "[323, 425]", "[323, 425]", 0),
            ("pair.json", f"[{old},{old}]", f"[{current},{current}]", 1),
            ("number.json", f'{{"count":{old}}}', f'{{"count":{current}}}', 1),
            ("display.json", f'{{"display":"{old:,}"}}',
             f'{{"display":"{current:,}"}}', 1),
            ("code.py", f"def count() -> int: return {old}",
             f"def count() -> int: return {current}", 1),
            ("code.py", f"# then-{old}", f"# then-{old}", 0),
            ("code.py", f"# before -> {old}", f"# before -> {old}", 0),
            ("code.py", f"# live lemma count {old}",
             f"# live lemma count {current}", 1),
            ("code.py", f'example = "old -> {old}"', f'example = "old -> {old}"', 0),
            ("prose.md", f"old -> {old:,}", f"old -> {old:,}", 0),
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root / "scripts"
            scripts.mkdir()
            script = scripts / Path(gate.__file__).name
            shutil.copyfile(gate.__file__, script)
            shutil.copyfile(gate.CLAIMS_PATH, scripts / gate.CLAIMS_PATH.name)
            cmd = [sys.executable, "-I", "-B"]
            if sys.flags.optimize:
                cmd.append("-O")
            cmd.append(str(script))
            for name, content, expected, check_rc in fixtures:
                with self.subTest(name=name, content=content):
                    path = root / name
                    path.write_text(content, encoding="utf-8")
                    result = subprocess.run(
                        [*cmd, "--check", str(path)], capture_output=True,
                        text=True, check=False)
                    self.assertEqual(result.returncode, check_rc, result.stderr)
                    self.assertEqual(path.read_text(encoding="utf-8"), content)
                    result = subprocess.run(
                        [*cmd, "--fix", str(path)], capture_output=True,
                        text=True, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    fixed = path.read_text(encoding="utf-8")
                    self.assertEqual(fixed, expected)
                    if name.endswith(".json"):
                        json.loads(fixed)
                    elif name.endswith(".py"):
                        compile(fixed, name, "exec")

    def test_explicit_extensions_and_claim_definitions(self):
        names = ["a.py", "b.json", "c.yml", "d.md", "e.png"]
        self.assertEqual([p.name for p in gate.candidate_files(names)], names[:-1])
        rc, _, _, f = self.run_gate(
            "scripts/prose_number_drift_claims.json", str(323_425), "--fix")
        self.assertEqual(rc, 0)
        self.assertEqual(f.writes, 0)


if __name__ == "__main__":
    unittest.main()
