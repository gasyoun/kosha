"""H6910 regression controls; no corpus or network needed."""
from __future__ import annotations

import ast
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

    def read_bytes(self):
        return self.text.encode("utf-8")

    def write_bytes(self, content):
        self.text = content.decode("utf-8")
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
        self.assert_cli_cases([(*case, 0) for case in fixtures])

    def test_structured_token_boundaries_and_atomic_unsafe_fix(self):
        old = 323_425
        current = 323_422
        a, b = divmod(old, 1000)
        pair = f"[{a},{b}]"
        mixed = f"[{a},{b},{old}]"
        corrected = f"[{a},{b},{current}]"
        fixtures = (
            ("fixture.json", f'{{"{old}":"first","{current}":"second","count":{old}}}', None, 1, 2),
            ("fixture.json", f'{{"{old}"\n : "first","count":{old}}}', None, 1, 2),
            ("fixture.json", f'{{"nested":{{"{old:,}":"item"}},"count":{old}}}', None, 1, 2),
            ("fixture.json", mixed, corrected, 1, 0),
            ("fixture.json", f"[0.{old},{old}e1,{old}]", f"[0.{old},{old}e1,{current}]", 1, 0),
            ("fixture.py", f"ids = {pair}", None, 0, 0),
            ("fixture.py", f"ids = ({a},{b})", None, 0, 0),
            ("fixture.py", f"ids = {mixed}", f"ids = {corrected}", 1, 0),
            ("fixture.py", f"ids = {{{a},{b}}}", None, 0, 0),
            ("fixture.py", f"ids = {{{old},{current}}}\ncount = {old}", None, 1, 2),
            ("fixture.py", f'mapping = {{"{old}":1,"{current}":2}}\ncount = {old}', None, 1, 2),
            ("fixture.py", f"mapping = {{{old}:1,{current}:2}}", None, 1, 2),
            ("fixture.py", f"mapping = {{'a':{old}}}", f"mapping = {{'a':{current}}}", 1, 0),
            ("fixture.py", f"é = {{{old}:1,{current}:2}}", None, 1, 2),
            ("fixture.py", f"ids[{old}] = 1\ncount = {old}", None, 1, 2),
            ("fixture.py", f"mapping = dict([({old}, 1), ({current}, 2)])", None, 1, 2),
            ("fixture.py", f"ids = frozenset([{old},{current}])", None, 1, 2),
            ("fixture.py", f"mapping = dict.fromkeys([{old},{current}])", None, 1, 2),
            ("fixture.py", f'display = "{old:,}"', f'display = "{current:,}"', 1, 0),
            ("fixture.py", f"count = 0.{old}", None, 0, 0),
            ("fixture.yml", f"ids: {pair}", None, 0, 0),
            ("fixture.yml", f"ids: {mixed}", f"ids: {corrected}", 1, 0),
            ("fixture.yml", f"count: {old}", f"count: {current}", 1, 0),
            ("fixture.yml", f"display: '{old:,}'", f"display: '{current:,}'", 1, 0),
            ("fixture.yml", f"count: 0.{old}", None, 0, 0),
            ("fixture.yml", f'"{old}": first\n"{current}": second\ncount: {old}', None, 1, 2),
            ("fixture.yml", f"ids: [hello,{old}]\ncount: {old}", None, 1, 2),
            ("fixture.yml", f"ids: [\n{a},{b}\n]", None, 0, 0),
            ("fixture.yml", f"description: |\n  stale {old:,}\ncount: {old}", None, 1, 2),
            ("fixture.py", f"# then-{old}\r\ncount = {old}\r\n",
             f"# then-{old}\r\ncount = {current}\r\n", 1, 0),
            ("fixture.json", f'{{"count":{old}}}\r\n', f'{{"count":{current}}}\r\n', 1, 0),
            ("fixture.yml", f"count: {old}\r\n", f"count: {current}\r\n", 1, 0),
        )
        self.assert_cli_cases(fixtures)

    def test_calls_signed_literals_and_uncertain_operations(self):
        old = 323_425
        current = 323_422
        fixtures = (
            ("fixture.py", f"m = {{}}\nm.setdefault({old}, 7)\nm.setdefault({current}, 8)\ncount = {old}", None, 1, 2),
            ("fixture.py", f"def take(m: dict): return m.pop({old})", None, 1, 2),
            ("fixture.py", f"def read(m: dict): return m.get({old})", None, 1, 2),
            ("fixture.py", f"lookup({old})\ncount = {old}", None, 1, 2),
            ("fixture.py", f"lookup(key={old})", None, 1, 2),
            ("fixture.py", f"lookup(*[{old}])", None, 1, 2),
            ("fixture.py", f"lookup(**{{'key':{old}}})", None, 1, 2),
            ("fixture.py", f"lookup(inner({old}))", None, 1, 2),
            ("fixture.py", f"items.remove({old})", None, 1, 2),
            ("fixture.py", f"items.add({old})", None, 1, 2),
            ("fixture.py", f"(lambda n: n)({old})", None, 1, 2),
            ("fixture.py", f"getattr(receiver, '{old}')()", None, 1, 2),
            ("fixture.py", f"counts[{old}].clear()", None, 1, 2),
            ("fixture.py", f"count = {old}", f"count = {current}", 1, 0),
            ("fixture.py", f"def count(): return +{old}", f"def count(): return +{current}", 1, 0),
            ("fixture.py", f"delta = -{old}", None, 0, 0),
            ("fixture.py", f"delta = - ({old})\ncount = {old}", f"delta = - ({old})\ncount = {current}", 1, 0),
            ("fixture.py", f"delta = -+{old}", None, 0, 0),
            ("fixture.py", f"delta = +(-{old})", None, 0, 0),
            ("fixture.py", f"delta = --{old}", None, 1, 2),
            ("fixture.py", f"delta = -({old} + 1)", None, 1, 2),
            ("fixture.py", f"answer = {old} + 1", None, 1, 2),
            ("fixture.py", f"answer = count == {old}", None, 1, 2),
            ("fixture.py", f"def f(count={old}): return count", None, 1, 2),
            ("fixture.py", f"lookup({old})  # then-{old}", None, 0, 0),
            ("fixture.json", f"[-{old},{old}]", f"[-{old},{current}]", 1, 0),
            ("fixture.yml", f"delta: -{old}\ncount: {old}", f"delta: -{old}\ncount: {current}", 1, 0),
        )
        self.assert_cli_cases(fixtures)

    def assert_cli_cases(self, fixtures):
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
            for name, content, expected, check_rc, fix_rc in fixtures:
                expected = content if expected is None else expected
                with self.subTest(name=name, content=content):
                    path = root / name
                    path.write_bytes(content.encode("utf-8"))
                    result = subprocess.run(
                        [*cmd, "--check", str(path)], capture_output=True,
                        text=True, check=False)
                    self.assertEqual(result.returncode, check_rc, result.stderr)
                    self.assertEqual(path.read_bytes(), content.encode("utf-8"))
                    result = subprocess.run(
                        [*cmd, "--fix", str(path)], capture_output=True,
                        text=True, check=False)
                    self.assertEqual(result.returncode, fix_rc, result.stderr)
                    if fix_rc == 2:
                        self.assertIn("UNSAFE:", result.stderr)
                        self.assertNotIn("fixed:", result.stdout)
                    fixed = path.read_bytes().decode("utf-8")
                    self.assertEqual(fixed, expected)
                    if name.endswith(".json"):
                        self.assertEqual(json.loads(fixed), json.loads(expected))
                    elif name.endswith(".py"):
                        self.assertEqual(ast.dump(ast.parse(fixed)), ast.dump(ast.parse(expected)))
                    elif name.endswith(".yml") and fixed.startswith("ids: ["):
                        try:
                            self.assertEqual(json.loads(fixed.partition(":")[2]),
                                             json.loads(expected.partition(":")[2]))
                        except json.JSONDecodeError:
                            self.assertEqual(fixed, expected)

    def test_explicit_extensions_and_claim_definitions(self):
        names = ["a.py", "b.json", "c.yml", "d.md", "e.png"]
        self.assertEqual([p.name for p in gate.candidate_files(names)], names[:-1])
        rc, _, _, f = self.run_gate(
            "scripts/prose_number_drift_claims.json", str(323_425), "--fix")
        self.assertEqual(rc, 0)
        self.assertEqual(f.writes, 0)


if __name__ == "__main__":
    unittest.main()
