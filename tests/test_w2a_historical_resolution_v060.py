"""W2A hardening — sealed-archive immutability + data-v0.6.0 manifest pin (H-8984).

Wave 1a of docs/PLAN_KOSHA_W2_HARDENING_2026-12.md:
1. Sealed sense archives cannot be overwritten or mutated in place: a second
   ``write_archive`` call fails loudly with ``SealedArchiveError`` and leaves
   both ``senses.sqlite`` and ``release.json`` bit-for-bit unchanged on disk.
2. Real committed frozen manifest ``data/manifest/frozen/data-v0.6.0.datasets.json``
   (15 rows, PR #780) passes full tree verification for all in-repo datasets
   without editing the manifest.
3. Historical resolution pinned alongside ``data-v0.6.0`` returns the older
   sense at an older pinned version and the newer sense at a newer version
   (both offline and through ``/api/v1/sense/{id}@{version}``).
4. Any manifest/tree or manifest/archive disagreement fails loudly and never
   auto-reconciles or mutates the frozen manifest.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for extra in (ROOT, ROOT / "src", ROOT / "app"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import versions
from kosha.api.archive import (
    DUMP_NAME,
    METADATA_NAME,
    SealedArchiveError,
    is_archive_sealed,
    resolve_archived_sense,
    validate_archive,
    validate_frozen_manifest,
    validate_historical_resolution,
    validate_manifest_archive_pin,
    validate_release_archives,
    validate_version,
)
from kosha.api.archive_manifest import canonical_file_digest
from kosha.settings import Settings

FROZEN_MANIFEST_V060 = ROOT / "data" / "manifest" / "frozen" / "data-v0.6.0.datasets.json"
EXPECTED_V060_SHA256 = (
    "c4518a3ca839875ae532193ba119549a17c2e07a7ad36c56accef7dce34342f6"
)
V060_TAG = "data-v0.6.0"
V060_ROWS = 15

SENSE_MW = "mw.101.1"
PRIOR_SENSE_TEXT = "<H1>PRIOR fire sense pinned before data-v0.6.0 cut</H1>"
CURRENT_SENSE_TEXT = "<H1>CURRENT fire sense pinned at data-v0.6.0 cut</H1>"


def _settings(
    archive_dir: Path,
    public_base: str = "https://gasyoun.github.io/kosha",
) -> Settings:
    return Settings(
        core_db=archive_dir.parent / "core.db",
        inflections_db=archive_dir.parent / "infl.db",
        layers_db=archive_dir.parent / "layers.db",
        history_db=archive_dir.parent / "history.db",
        archive_dir=archive_dir,
        public_base=public_base,
    )


def _sense_row(sense_id: str, text_raw: str, headword: str = "agni") -> dict:
    dict_code, l_num, sense_n = sense_id.split(".")
    return {
        "sense_id": sense_id,
        "dict": dict_code,
        "L": l_num,
        "sense_n": int(sense_n),
        "headword": headword,
        "text_raw": text_raw,
    }


def _sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_synthetic_manifest(
    tmp_path: Path,
    *,
    filename: str | None = None,
    release_tag: str = V060_TAG,
    rows: list[dict] | None = None,
    archives: dict[str, str] | None = None,
    manifest_sha256: str | None = None,
    source_manifest_sha256: str | None = None,
) -> Path:
    tmp_path.mkdir(parents=True, exist_ok=True)
    doc: dict[str, object] = {
        "schema": "kosha-frozen-release-manifest-v1",
        "release_tag": release_tag,
        "frozen_from_commit": "c9683523b42e6aa604488fd86d50b5953a807b84",
        "datasets": rows if rows is not None else [],
    }
    if archives is not None:
        doc["archives"] = archives
    if manifest_sha256 is not None:
        doc["manifest_sha256"] = manifest_sha256
    if source_manifest_sha256 is not None:
        doc["source_manifest_sha256"] = source_manifest_sha256
    path = tmp_path / (filename or f"{release_tag}.datasets.json")
    path.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


# --------------------------------------------------------------------------- #
# 1. Sealed-archive immutability (explicit negative tests)
# --------------------------------------------------------------------------- #


def test_write_archive_refuses_overwrite_of_sealed_archive(tmp_path, monkeypatch):
    """A sealed sense archive cannot be mutated or overwritten in place."""
    monkeypatch.setenv("KOSHA_ARCHIVE_DIR", str(tmp_path))
    version = "0.5.0-pre-v060"
    dump = versions.write_archive(version, [_sense_row(SENSE_MW, PRIOR_SENSE_TEXT)])
    meta_path = dump.parent / METADATA_NAME

    assert versions.is_archive_sealed(version) and is_archive_sealed(tmp_path, version)
    before_db, before_db_sha = dump.read_bytes(), _sha256_bytes(dump)
    before_meta, before_meta_sha = meta_path.read_bytes(), _sha256_bytes(meta_path)

    with pytest.raises(SealedArchiveError, match="sealed and immutable"):
        versions.write_archive(
            version,
            [_sense_row(SENSE_MW, CURRENT_SENSE_TEXT), _sense_row("mw.102.1", "extra")],
        )

    assert dump.read_bytes() == before_db and _sha256_bytes(dump) == before_db_sha
    assert meta_path.read_bytes() == before_meta and _sha256_bytes(meta_path) == before_meta_sha
    assert not list(dump.parent.glob("*.tmp"))

    con = sqlite3.connect(f"file:{dump}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT sense_id, text_raw FROM archive ORDER BY sense_id").fetchall()
    finally:
        con.close()
    assert rows == [(SENSE_MW, PRIOR_SENSE_TEXT)]
    assert all(c.ok for c in validate_version(tmp_path, version, require_metadata=True))


def test_write_archive_refuses_partial_unsealed_archive_dir(tmp_path, monkeypatch):
    """Refuses even a partially present dump without release.json (no silent clobber)."""
    monkeypatch.setenv("KOSHA_ARCHIVE_DIR", str(tmp_path))
    vdir = tmp_path / "0.5.1-partial"
    vdir.mkdir(parents=True)
    orphan = vdir / DUMP_NAME
    orphan.write_bytes(b"partial-sentinel")

    with pytest.raises(SealedArchiveError, match="sealed and immutable"):
        versions.write_archive("0.5.1-partial", [_sense_row(SENSE_MW, CURRENT_SENSE_TEXT)])

    assert orphan.read_bytes() == b"partial-sentinel"
    assert not (vdir / METADATA_NAME).exists()


def test_write_archive_atomic_link_race_refuses_concurrent_seal(tmp_path, monkeypatch):
    """Even if the pre-check races, O_EXCL link refuses overwriting the winner."""
    monkeypatch.setenv("KOSHA_ARCHIVE_DIR", str(tmp_path))
    version = "0.5.2-race"
    winner = versions.write_archive(version, [_sense_row(SENSE_MW, PRIOR_SENSE_TEXT)])
    winner_bytes = winner.read_bytes()

    monkeypatch.setattr(versions, "is_archive_sealed", lambda _v: False)
    real_exists = Path.exists
    monkeypatch.setattr(
        Path,
        "exists",
        lambda self: False
        if self in (winner, winner.parent / METADATA_NAME)
        else real_exists(self),
    )
    with pytest.raises(SealedArchiveError, match="concurrently"):
        versions.write_archive(version, [_sense_row(SENSE_MW, CURRENT_SENSE_TEXT)])

    monkeypatch.undo()
    assert winner.read_bytes() == winner_bytes
    assert not list(winner.parent.glob("*.tmp"))


@pytest.mark.parametrize("bad_version", ["", ".", "..", "../escape", "../releases-evil", "/abs", "a/b", "a\\b"])
def test_write_archive_rejects_path_traversal_versions(tmp_path, monkeypatch, bad_version):
    monkeypatch.setenv("KOSHA_ARCHIVE_DIR", str(tmp_path))
    with pytest.raises(ValueError, match="invalid archive version|escapes mount"):
        versions.write_archive(bad_version, [_sense_row(SENSE_MW, PRIOR_SENSE_TEXT)])


# --------------------------------------------------------------------------- #
# 2. Real committed data-v0.6.0 frozen manifest pin (PR #780, 15 rows)
# --------------------------------------------------------------------------- #


def test_real_data_v060_frozen_manifest_digest_and_structure():
    """Pin the real committed data-v0.6.0 frozen manifest (15 rows, unchanged)."""
    assert FROZEN_MANIFEST_V060.is_file()
    assert _sha256_bytes(FROZEN_MANIFEST_V060) == EXPECTED_V060_SHA256

    doc = json.loads(FROZEN_MANIFEST_V060.read_text(encoding="utf-8"))
    assert doc["schema"] == "kosha-frozen-release-manifest-v1"
    assert doc["release_tag"] == V060_TAG
    assert doc["frozen_from_commit"] == "c9683523b42e6aa604488fd86d50b5953a807b84"
    assert len(doc["datasets"]) == V060_ROWS
    assert all(row["tier"] == "public" and row["in_release"] == V060_TAG for row in doc["datasets"])
    assert all(isinstance(r.get("sha256"), str) and len(r["sha256"]) == 64 for r in doc["datasets"])


def test_real_data_v060_frozen_manifest_matches_repo_tree():
    """Every in-repo dataset pinned by data-v0.6.0 matches disk bytes exactly."""
    checks = validate_frozen_manifest(
        FROZEN_MANIFEST_V060,
        repo_root=ROOT,
        expected_tag=V060_TAG,
        expected_rows=V060_ROWS,
    )
    assert not [c for c in checks if not c.ok]
    tree_checked = [c for c in checks if c.name.endswith("/tree_sha256")]
    external_checked = [c for c in checks if c.name.endswith("/digest_declared")]
    assert len(tree_checked) == 12 and len(external_checked) == 3
    assert _sha256_bytes(FROZEN_MANIFEST_V060) == EXPECTED_V060_SHA256


def test_canonical_file_digest_handles_binary_gzip_without_corrupting_bytes():
    """Binary .tsv.gz digests match raw bytes (consistent with freeze_release_manifest)."""
    doc = json.loads(FROZEN_MANIFEST_V060.read_text(encoding="utf-8"))
    gz_row = next(r for r in doc["datasets"] if r["id"] == "mw-sense-dcs-join")
    digest, size = canonical_file_digest(ROOT / gz_row["source_path"], gz_row["format"])
    assert digest == gz_row["sha256"] and size == gz_row["size_bytes"]


# --------------------------------------------------------------------------- #
# 3. Historical resolution pinned alongside real data-v0.6.0 frozen manifest
# --------------------------------------------------------------------------- #


def _build_v060_pinned_mount(tmp_path: Path):
    """Create two sealed sense archives pinned to the real data-v0.6.0 manifest."""
    archive_dir = tmp_path / "releases"
    manifest_copy = tmp_path / "data-v0.6.0.datasets.json"
    manifest_copy.write_bytes(FROZEN_MANIFEST_V060.read_bytes())
    manifest_sha = _sha256_bytes(manifest_copy)
    real_doc = json.loads(manifest_copy.read_text(encoding="utf-8"))
    manifest_pin = {
        "release_tag": real_doc["release_tag"],
        "sha256": manifest_sha,
        "frozen_from_commit": real_doc["frozen_from_commit"],
    }

    older_ver, newer_ver = "0.5.0-pre-v060", V060_TAG
    prev = os.environ.get("KOSHA_ARCHIVE_DIR")
    os.environ["KOSHA_ARCHIVE_DIR"] = str(archive_dir)
    try:
        older_dump = versions.write_archive(
            older_ver, [_sense_row(SENSE_MW, PRIOR_SENSE_TEXT)], frozen_manifest=manifest_pin
        )
        newer_dump = versions.write_archive(
            newer_ver, [_sense_row(SENSE_MW, CURRENT_SENSE_TEXT)], frozen_manifest=manifest_pin
        )
    finally:
        if prev is None:
            os.environ.pop("KOSHA_ARCHIVE_DIR", None)
        else:
            os.environ["KOSHA_ARCHIVE_DIR"] = prev

    pinned_manifest = _write_synthetic_manifest(
        tmp_path / "pin",
        filename="data-v0.6.0.archive-pin.json",
        release_tag=V060_TAG,
        rows=real_doc["datasets"],
        archives={older_ver: _sha256_bytes(older_dump), newer_ver: _sha256_bytes(newer_dump)},
        source_manifest_sha256=manifest_sha,
    )
    return archive_dir, older_ver, newer_ver, older_dump, newer_dump, manifest_copy, pinned_manifest


def test_historical_resolution_pinned_to_data_v060_returns_older_sense_and_refuses_rewrite(tmp_path):
    """Older pinned version resolves to older sense; newer to newer; rewrite fails loudly."""
    archive_dir, older_ver, newer_ver, older_dump, _newer_dump, manifest_copy, pinned_manifest = (
        _build_v060_pinned_mount(tmp_path)
    )
    manifest_bytes_before = manifest_copy.read_bytes()
    checks = validate_historical_resolution(
        archive_dir,
        sense_id=SENSE_MW,
        versions=[older_ver, newer_ver],
        require_sealed=True,
        frozen_manifest_path=pinned_manifest,
    )
    assert all(c.ok for c in checks), [c for c in checks if not c.ok]
    assert validate_release_archives(_settings(archive_dir), sense_id=SENSE_MW, min_versions=2).ok

    older_row = resolve_archived_sense(archive_dir, older_ver, SENSE_MW)
    newer_row = resolve_archived_sense(archive_dir, newer_ver, SENSE_MW)
    assert older_row and newer_row
    assert older_row["text_raw"] == PRIOR_SENSE_TEXT
    assert newer_row["text_raw"] == CURRENT_SENSE_TEXT

    older_meta = older_dump.parent / METADATA_NAME
    older_db_before, older_meta_before = older_dump.read_bytes(), older_meta.read_bytes()
    prev = os.environ.get("KOSHA_ARCHIVE_DIR")
    os.environ["KOSHA_ARCHIVE_DIR"] = str(archive_dir)
    try:
        with pytest.raises(SealedArchiveError, match="sealed and immutable"):
            versions.write_archive(
                older_ver, [_sense_row(SENSE_MW, "<H1>REWRITTEN sense that must be refused</H1>")]
            )
    finally:
        if prev is None:
            os.environ.pop("KOSHA_ARCHIVE_DIR", None)
        else:
            os.environ["KOSHA_ARCHIVE_DIR"] = prev

    assert older_dump.read_bytes() == older_db_before
    assert older_meta.read_bytes() == older_meta_before
    assert resolve_archived_sense(archive_dir, older_ver, SENSE_MW)["text_raw"] == PRIOR_SENSE_TEXT
    assert manifest_copy.read_bytes() == manifest_bytes_before
    assert _sha256_bytes(FROZEN_MANIFEST_V060) == EXPECTED_V060_SHA256


def test_api_historical_resolution_pinned_to_data_v060(fixture_client, tmp_path, monkeypatch):
    """End-to-end HTTP API serves older sense for older version pinned with data-v0.6.0."""
    archive_dir, older_ver, newer_ver, *_rest = _build_v060_pinned_mount(tmp_path)
    monkeypatch.setenv("KOSHA_ARCHIVE_DIR", str(archive_dir))

    r_old = fixture_client.get(f"/api/v1/sense/{SENSE_MW}@{older_ver}")
    assert r_old.status_code == 200, r_old.text
    body_old = r_old.json()["results"][0]
    assert body_old["resolved_from"] == "archive" and body_old["text_raw"] == PRIOR_SENSE_TEXT

    r_new = fixture_client.get(f"/api/v1/sense/{SENSE_MW}@{newer_ver}")
    assert r_new.status_code == 200, r_new.text
    body_new = r_new.json()["results"][0]
    assert body_new["resolved_from"] == "archive" and body_new["text_raw"] == CURRENT_SENSE_TEXT


# --------------------------------------------------------------------------- #
# 4. Negative controls: manifest/tree and manifest/archive disagreement fail loudly
# --------------------------------------------------------------------------- #


def test_frozen_manifest_tree_disagreement_fails_loudly_without_reconciling(tmp_path):
    """Mutating a dataset file on disk fails the pin and leaves manifest untouched."""
    data_file = tmp_path / "data" / "sample.tsv"
    data_file.parent.mkdir(parents=True)
    data_file.write_bytes(b"k1\tv1\n")
    sha, size = canonical_file_digest(data_file, "tsv")
    manifest_path = _write_synthetic_manifest(
        tmp_path,
        rows=[{
            "id": "sample-dataset", "tier": "public", "in_release": V060_TAG,
            "release_asset": "sample.tsv", "format": "tsv", "rows": 1,
            "size_bytes": size, "source_repo": "https://github.com/gasyoun/kosha",
            "source_path": "data/sample.tsv", "sha256": sha, "sha256_source": "computed",
        }],
    )
    manifest_bytes_before = manifest_path.read_bytes()
    assert all(
        c.ok for c in validate_frozen_manifest(
            manifest_path, repo_root=tmp_path, expected_tag=V060_TAG, expected_rows=1
        )
    )

    data_file.write_bytes(b"k1\tv1\nk2\tv2\n")
    failures = [
        c for c in validate_frozen_manifest(
            manifest_path, repo_root=tmp_path, expected_tag=V060_TAG, expected_rows=1
        ) if not c.ok
    ]
    assert any(c.name == "sample-dataset/tree_sha256" for c in failures)
    assert any(c.name == "sample-dataset/tree_size" for c in failures)

    data_file.unlink()
    missing = validate_frozen_manifest(
        manifest_path, repo_root=tmp_path, expected_tag=V060_TAG, expected_rows=1
    )
    assert any(not c.ok and c.name == "sample-dataset/tree_file" for c in missing)
    assert manifest_path.read_bytes() == manifest_bytes_before


def test_frozen_manifest_rejects_restricted_row_and_row_count_mismatch(tmp_path):
    restricted = _write_synthetic_manifest(
        tmp_path,
        rows=[{"id": "restricted-row", "tier": "restricted", "in_release": V060_TAG, "sha256": "0" * 64}],
    )
    failed_names = {c.name for c in validate_frozen_manifest(restricted, expected_rows=2) if not c.ok}
    assert {"frozen_manifest/row_count", "restricted-row/tier"} <= failed_names


def test_manifest_archive_pin_disagreement_fails_loudly(tmp_path):
    """Disagreement between frozen manifest pin and archive bytes/metadata fails closed."""
    archive_dir, older_ver, newer_ver, older_dump, _newer, _mcopy, pinned_manifest = (
        _build_v060_pinned_mount(tmp_path)
    )
    assert all(
        c.ok for c in validate_manifest_archive_pin(
            archive_dir, pinned_manifest, versions=[older_ver, newer_ver]
        )
    )

    older_dump.write_bytes(older_dump.read_bytes() + b"\x00")
    failed_names = {
        c.name for c in validate_historical_resolution(
            archive_dir, sense_id=SENSE_MW, versions=[older_ver, newer_ver],
            require_sealed=True, frozen_manifest_path=pinned_manifest,
        ) if not c.ok
    }
    assert {f"{older_ver}/manifest_digest", f"{older_ver}/checksum"} <= failed_names

    bad_pin = _write_synthetic_manifest(
        tmp_path / "bad_pin_dir", release_tag=V060_TAG,
        archives={older_ver: "f" * 64, newer_ver: "f" * 64}, manifest_sha256="0" * 64,
    )
    pin_failed = {
        c.name for c in validate_manifest_archive_pin(
            archive_dir, bad_pin, versions=[older_ver, newer_ver],
            expected_tag=V060_TAG, expected_manifest_sha256=EXPECTED_V060_SHA256,
        ) if not c.ok
    }
    assert {
        "manifest_pin/manifest_sha256",
        f"{older_ver}/manifest_digest",
        f"{newer_ver}/manifest_digest",
    } <= pin_failed


def test_release_json_senses_count_and_manifest_tag_mismatch_fail_closed(tmp_path):
    """Metadata count mismatch or wrong frozen_manifest_tag fails closed."""
    archive_dir, older_ver, newer_ver, older_dump, _newer, _mcopy, pinned_manifest = (
        _build_v060_pinned_mount(tmp_path)
    )
    meta_path = older_dump.parent / METADATA_NAME
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    meta_path.write_text(json.dumps(dict(meta, frozen_manifest_tag="data-v9.9.9")), encoding="utf-8")
    tag_checks = validate_manifest_archive_pin(archive_dir, pinned_manifest, versions=[older_ver, newer_ver])
    assert any(not c.ok and c.name == f"{older_ver}/manifest_tag" for c in tag_checks)

    meta_path.write_text(json.dumps(dict(meta, senses=999)), encoding="utf-8")
    ver_checks = validate_version(archive_dir, older_ver, require_metadata=True)
    assert any(not c.ok and c.name == f"{older_ver}/senses_count" for c in ver_checks)
    assert not validate_archive(_settings(archive_dir), require_metadata=True, require_versions=True).ok
