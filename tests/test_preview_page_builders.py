"""Non-canonical inputs must not replace published reading pages (#216)."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "script,flag,source,page,fixture",
    [
        (
            "build_sandhi_reference.py",
            "--corpus",
            "data/sandhi/corpus_sandhi.tsv",
            "reading/sandhi/reference/index.html",
            "category\tglobal_count\trule\tn_texts\texamples\nvisarga\t2\toriginal\t1\tfoo\n",
        ),
        (
            "build_vocab_drills_page.py",
            "--source",
            "data/frequency/vocab_drills.json",
            "reading/vocabulary/drills/index.html",
            '{"items":[{"id":"A","type":"mcq","rank":1,"prompt":"original","answer":"x"}]}',
        ),
    ],
)
def test_preview_keeps_canonical_page(tmp_path, script, flag, source, page, fixture):
    # Copy the actual CLI: even the old buggy version can only write in tmp_path.
    local = tmp_path / "scripts" / script
    local.parent.mkdir()
    shutil.copyfile(Path(__file__).resolve().parents[1] / "scripts" / script, local)
    canonical = tmp_path / source
    canonical.parent.mkdir(parents=True)
    canonical.write_text(fixture, encoding="utf-8")
    alternate = tmp_path / ("sample" + canonical.suffix)
    alternate.write_text(fixture.replace("original", "preview"), encoding="utf-8")

    def run(*args):
        return subprocess.run(
            [sys.executable, str(local), *args], cwd=tmp_path, timeout=20,
            capture_output=True, encoding="utf-8",
        )

    assert run().returncode == 0
    published = (tmp_path / page).read_bytes()
    assert b"original" in published
    for output in ([], ["--out", page]):
        result = run(flag, str(alternate), *output)
        assert (tmp_path / page).read_bytes() == published
        assert result.returncode == 2 and "--out" in result.stderr

    sample = alternate.read_bytes()
    assert run(flag, str(alternate), "--out", str(alternate)).returncode == 2
    assert alternate.read_bytes() == sample

    result = run(flag, str(alternate), "--out", "scratch/index.html")
    assert result.returncode == 0, result.stderr
    assert b"preview" in (tmp_path / "scratch/index.html").read_bytes()
    assert (tmp_path / page).read_bytes() == published
