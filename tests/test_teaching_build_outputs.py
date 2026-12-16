"""Exercise the real CLIs only in a throwaway repo: old versions overwrite output."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SANDHI = "build_sandhi_curriculum.py"
SCORES = "build_difficulty_scorer.py"


@pytest.fixture
def run(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in (SANDHI, SCORES):
        shutil.copyfile(Path(__file__).resolve().parents[1] / "scripts" / name, scripts / name)
    # The pack already carries SLP1. No sibling checkout or transcoder is needed.
    (scripts / "concordance_core.py").write_text(
        "def to_slp1(x): raise AssertionError('unexpected transliteration')\n"
    )

    def put(name, text):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    corpus = "rule\tcategory\tglobal_count\noriginal\tvowel\t5\nother\tvowel\t2\n"
    put("data/sandhi/corpus_sandhi.tsv", corpus)
    put("data/sandhi/difficulty_weights.json", "{}")
    put("sample.tsv", corpus.replace("original", "alternate"))
    put("weights.json", '{"min_count":4}')
    put("data/frequency/lemma_frequency.tsv", "lemma_slp1\trank_all\na\t2\n")
    put("data/difficulty/morph_signature_freq.tsv", "signature\tshare_pct\nNOUN|Nom\t50\n")
    pack = '{"sentences":[{"tokens":[{"lemma":"a","slp1":"a","sandhi":""}]}]}'
    put("reading/data/original.json", pack)
    put("sample/alternate.json", pack)

    def cli(script, *args):
        return subprocess.run(
            [sys.executable, str(scripts / script), *args], cwd=tmp_path, timeout=20,
            encoding="utf-8", capture_output=True,
        )

    return cli


def outputs(root, script):
    if script == SANDHI:
        paths = ["data/sandhi/sandhi_curriculum.tsv", "reading/sandhi/curriculum/index.html"]
    else:
        paths = ["reading/difficulty/index.html", "data/difficulty/METHODS.md"]
        for stem in ("reading_pack_difficulty", "gita_reading_pack_difficulty"):
            paths += [f"data/difficulty/{stem}.{ext}" for ext in ("tsv", "json")]
    return {p: (root / p).read_bytes() for p in paths}


@pytest.mark.parametrize("script,flag,sample", [
    (SANDHI, "--weights", "weights.json"),
    (SANDHI, "--corpus", "sample.tsv"),
    (SCORES, "--packs", "sample"),
])
def test_custom_inputs_require_separate_output(tmp_path, run, script, flag, sample):
    assert run(script).returncode == 0
    published = outputs(tmp_path, script)
    for extra in ([], ["--out-root", "."]):
        result = run(script, flag, sample, *extra)
        assert outputs(tmp_path, script) == published
        assert result.returncode == 2 and "--out-root" in result.stderr
    result = run(script, flag, sample, "--out-root", "preview")
    assert result.returncode == 0, result.stderr
    assert outputs(tmp_path / "preview", script) != published
    assert outputs(tmp_path, script) == published


@pytest.mark.parametrize("script,path,empty", [
    (SANDHI, "data/sandhi/difficulty_weights.json", '{"min_count":99}'),
    (SCORES, "reading/data/original.json", '{"sentences":[]}'),
])
def test_no_usable_input_keeps_previous_build(tmp_path, run, script, path, empty):
    assert run(script).returncode == 0
    published = outputs(tmp_path, script)
    (tmp_path / path).write_text(empty, encoding="utf-8")
    result = run(script)
    assert outputs(tmp_path, script) == published
    assert result.returncode == 2


def test_preview_from_clean_checkout_creates_no_canonical_assets(tmp_path, run):
    result = run(SCORES, "--out-root", "scratch")
    assert result.returncode == 0, result.stderr
    assert b"original" in outputs(tmp_path / "scratch", SCORES)["reading/difficulty/index.html"]
    assert not (tmp_path / "reading/difficulty").exists()
    assert {p.name for p in (tmp_path / "data/difficulty").iterdir()} == {"morph_signature_freq.tsv"}
