"""kosha — frozen-manifest and sealed-archive integrity checks (W2A / H-8984).

Companion to ``kosha.api.archive``. Keeps frozen release manifest verification
and archive-pin checks fail-closed and never auto-reconciles disagreements
between a frozen manifest and files on disk.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Callable

from kosha.api.archive import (
    DUMP_NAME,
    METADATA_NAME,
    Check,
    SealedArchiveError,
    mounted_versions,
)

FROZEN_MANIFEST_NAME = "datasets.json"

_TEXT_FORMATS = frozenset({"tsv", "csv", "jsonl", "json", "txt", "md"})
_BINARY_FORMATS = frozenset({"gz", "tsv.gz", "sqlite", "db", "zip"})


def canonical_file_digest(path: Path, fmt: str | None = None) -> tuple[str, int]:
    """Return ``(sha256_hex, size_bytes)`` over LF-canonical text or raw bytes.

    Matches ``scripts/freeze_release_manifest.py::canonical_digest`` so every
    frozen manifest digest is reproducible across platforms.
    """
    raw = path.read_bytes()
    is_text = fmt in _TEXT_FORMATS or (
        fmt not in _BINARY_FORMATS and b"\x00" not in raw[:8192]
    )
    data = raw.replace(b"\r\n", b"\n") if is_text else raw
    return hashlib.sha256(data).hexdigest(), len(data)


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _load_frozen_doc(path: Path, prefix: str) -> tuple[dict | None, list[Check]]:
    if not path.is_file():
        return None, [Check(f"{prefix}/file", False, f"missing frozen manifest: {path}")]
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return None, [Check(f"{prefix}/json", False, f"unreadable frozen manifest: {exc}")]
    if not isinstance(doc, dict):
        return None, [Check(f"{prefix}/schema", False, "frozen manifest must be a JSON object")]
    return doc, []


def validate_manifest_archive_pin(
    archive_dir: Path,
    frozen_manifest_path: Path,
    *,
    versions: list[str] | None = None,
    expected_tag: str | None = None,
    expected_manifest_sha256: str | None = None,
) -> list[Check]:
    """Verify mounted archives match a frozen manifest's pinned digests and tag."""
    doc, load_errors = _load_frozen_doc(frozen_manifest_path, "manifest_pin")
    if doc is None:
        return load_errors

    checks: list[Check] = []
    tag = doc.get("release_tag")
    if expected_tag is not None and tag != expected_tag:
        checks.append(
            Check(
                "manifest_pin/release_tag",
                False,
                f"release_tag={tag!r} != expected {expected_tag!r}",
            )
        )

    declared: dict[str, str] = {}
    file_sha = _file_sha256(frozen_manifest_path)
    doc_msha = doc.get("manifest_sha256")
    src_msha = doc.get("source_manifest_sha256")
    pinned_manifest_sha = expected_manifest_sha256 or file_sha
    if doc_msha is not None:
        target_sha = expected_manifest_sha256 or file_sha
        ok_msha = (
            isinstance(doc_msha, str)
            and len(doc_msha) == 64
            and doc_msha == file_sha
            and (expected_manifest_sha256 is None or doc_msha == expected_manifest_sha256)
        )
        checks.append(
            Check(
                "manifest_pin/manifest_sha256",
                ok_msha,
                "matches"
                if ok_msha
                else f"declared {doc_msha}, expected {target_sha} (never auto-reconciled)",
            )
        )
    if src_msha is not None:
        target_src = expected_manifest_sha256 or src_msha
        ok_src = (
            isinstance(src_msha, str)
            and len(src_msha) == 64
            and (expected_manifest_sha256 is None or src_msha == expected_manifest_sha256)
        )
        checks.append(
            Check(
                "manifest_pin/source_manifest_sha256",
                ok_src,
                "matches"
                if ok_src
                else f"declared {src_msha}, expected {target_src} (never auto-reconciled)",
            )
        )
        pinned_manifest_sha = src_msha if isinstance(src_msha, str) else pinned_manifest_sha

    if isinstance(doc.get("archives"), dict):
        for ver, digest in doc["archives"].items():
            if isinstance(digest, str) and digest:
                declared[str(ver)] = digest

    if isinstance(doc.get("datasets"), list):
        for row in doc["datasets"]:
            if not isinstance(row, dict):
                continue
            ver = row.get("archive_version") or row.get("version")
            sha = row.get("archive_sha256") or (
                row.get("sha256") if row.get("release_asset") == DUMP_NAME else None
            )
            if ver and isinstance(sha, str) and sha:
                declared[str(ver)] = sha

    target_versions = list(versions) if versions is not None else mounted_versions(archive_dir)
    if not target_versions:
        return checks + [Check("manifest_pin/versions", False, "no mounted archive versions to pin")]

    for version in target_versions:
        dump = archive_dir / version / DUMP_NAME
        meta_path = archive_dir / version / METADATA_NAME
        if not dump.is_file():
            checks.append(Check(f"{version}/pin_dump", False, f"missing archive dump {dump}"))
            continue
        actual_sha = _file_sha256(dump)
        expected_sha = declared.get(version)
        if expected_sha is None:
            checks.append(
                Check(
                    f"{version}/manifest_digest",
                    False,
                    f"version {version!r} absent from frozen manifest",
                )
            )
        else:
            checks.append(
                Check(
                    f"{version}/manifest_digest",
                    actual_sha == expected_sha,
                    "matches frozen manifest"
                    if actual_sha == expected_sha
                    else f"manifest declares {expected_sha}, disk has {actual_sha} "
                    "(never auto-reconciled)",
                )
            )
        if meta_path.is_file():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                checks.append(Check(f"{version}/pin_metadata", False, f"unreadable metadata: {exc}"))
                continue
            if meta.get("frozen_manifest_tag") not in (None, tag):
                checks.append(
                    Check(
                        f"{version}/manifest_tag",
                        False,
                        f"{METADATA_NAME} pins {meta.get('frozen_manifest_tag')!r} != {tag!r}",
                    )
                )
            if meta.get("frozen_manifest_sha256") not in (None, pinned_manifest_sha):
                checks.append(
                    Check(
                        f"{version}/manifest_sha256",
                        False,
                        f"{METADATA_NAME} manifest sha256 disagrees with {frozen_manifest_path.name}",
                    )
                )
    return checks


def validate_frozen_manifest(
    frozen_manifest_path: Path,
    *,
    repo_root: Path | None = None,
    archive_dir: Path | None = None,
    versions: list[str] | None = None,
    expected_tag: str | None = None,
    expected_rows: int | None = None,
    archive_pin_validator: Callable[..., list[Check]] | None = None,
) -> list[Check]:
    """Verify a frozen release manifest against its pinned tree and/or archives."""
    doc, load_errors = _load_frozen_doc(frozen_manifest_path, "frozen_manifest")
    if doc is None:
        return load_errors

    checks: list[Check] = []
    tag = doc.get("release_tag")
    if doc.get("schema") != "kosha-frozen-release-manifest-v1":
        checks.append(Check("frozen_manifest/schema", False, f"unexpected schema {doc.get('schema')!r}"))
    if not tag or (expected_tag is not None and tag != expected_tag):
        checks.append(
            Check(
                "frozen_manifest/release_tag",
                False,
                f"release_tag={tag!r}, expected {expected_tag!r}",
            )
        )
    if not doc.get("frozen_from_commit"):
        checks.append(Check("frozen_manifest/commit", False, "missing frozen_from_commit provenance"))

    rows = doc.get("datasets")
    if not isinstance(rows, list) or not rows:
        return checks + [Check("frozen_manifest/datasets", False, "datasets list is empty")]
    if expected_rows is not None and len(rows) != expected_rows:
        checks.append(Check("frozen_manifest/row_count", False, f"expected {expected_rows} rows, found {len(rows)}"))
    else:
        checks.append(Check("frozen_manifest/row_count", True, f"{len(rows)} frozen rows for {tag}"))

    seen_ids: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or not row.get("id"):
            checks.append(Check("frozen_manifest/row", False, "malformed dataset row"))
            continue
        rid = str(row["id"])
        if rid in seen_ids:
            checks.append(Check(f"{rid}/duplicate", False, "duplicate dataset id"))
            continue
        seen_ids.add(rid)

        if row.get("tier") != "public":
            checks.append(Check(f"{rid}/tier", False, f"non-public tier {row.get('tier')!r}"))
        if row.get("in_release") != tag:
            checks.append(Check(f"{rid}/in_release", False, f"in_release={row.get('in_release')!r} != {tag!r}"))
        declared_sha = row.get("sha256")
        if not declared_sha:
            checks.append(Check(f"{rid}/sha256", False, "missing sha256 digest"))
            continue

        src_repo = str(row.get("source_repo") or "").strip()
        src_repo_l = src_repo.rstrip("/").lower()
        is_external_repo = src_repo_l.startswith("http") and not src_repo_l.endswith("/gasyoun/kosha")
        if repo_root is not None and not is_external_repo:
            rel = row.get("archive_path") or row.get("source_path")
            target = (Path(repo_root) / rel) if rel else None
            if target is None or not target.is_file():
                checks.append(Check(f"{rid}/tree_file", False, f"missing file on disk: {rel}"))
            else:
                actual_sha, actual_size = canonical_file_digest(target, row.get("format"))
                checks.append(
                    Check(
                        f"{rid}/tree_sha256",
                        actual_sha == declared_sha,
                        f"matches ({actual_sha[:12]})"
                        if actual_sha == declared_sha
                        else f"manifest/tree disagreement for {rel}: "
                        f"manifest {declared_sha}, disk {actual_sha} (never auto-reconciled)",
                    )
                )
                if row.get("size_bytes") is not None and actual_size != row["size_bytes"]:
                    checks.append(
                        Check(
                            f"{rid}/tree_size",
                            False,
                            f"manifest {row['size_bytes']} B != disk {actual_size} B",
                        )
                    )
        else:
            checks.append(
                Check(
                    f"{rid}/digest_declared",
                    True,
                    f"pinned ({row.get('sha256_source', 'declared')}: {declared_sha[:12]})",
                )
            )

    if archive_dir is not None:
        pin_fn = archive_pin_validator or validate_manifest_archive_pin
        checks.extend(
            pin_fn(
                archive_dir,
                frozen_manifest_path,
                versions=versions,
                expected_tag=expected_tag or tag,
            )
        )
    return checks
