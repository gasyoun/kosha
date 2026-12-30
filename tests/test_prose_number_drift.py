"""H6910 regression controls; no corpus or network needed."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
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

    def test_explicit_extensions_and_claim_definitions(self):
        names = ["a.py", "b.json", "c.yml", "d.md", "e.png"]
        self.assertEqual([p.name for p in gate.candidate_files(names)], names[:-1])
        rc, _, _, f = self.run_gate(
            "scripts/prose_number_drift_claims.json", str(323_425), "--fix")
        self.assertEqual(rc, 0)
        self.assertEqual(f.writes, 0)


if __name__ == "__main__":
    unittest.main()
