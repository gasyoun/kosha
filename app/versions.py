"""kosha — data-version archive + citation resolution (RISKS.md R1).

A2 mints citations `{dict}.{L}.{senseN}@{data_version}`. For the citation to
survive Cologne corrections (R1), an *old* `@version` must keep resolving to
the sense text as it was in that release, even after a rebuild renumbers or
rewrites senses. This module is the resolution mechanism.

**Per-version archive.** Each published rebuild dumps its senses into
`{releases_dir}/{version}/senses.sqlite` (a compact, indexed
`archive(sense_id PK, dict, L, sense_n, text_raw, headword)`). `releases_dir`
defaults to `data/releases/` and is overridable via `KOSHA_RELEASES_DIR` (tests
point it at a fixture dir; builds/CI can point it at mounted release assets).
The archive is the same artifact that ships as a GitHub release asset (R1c) —
one dump, two uses: browser resolution here, and the sense_crosswalk diff
(scripts/build_crosswalk.py, Commitment 2).

W2A (H2346): every freeze also writes `release.json` beside the dump with the
sha256 of the sqlite bytes, so a mount is an *identity* (version + digest),
not a mutable directory that happens to contain a file.

`data/releases/` is bulk + regenerable → gitignored (RISKS.md R11: data ships
as release assets, not in-repo). The mechanism and its tests live in git; the
dumps do not. A committed mini-archive under `tests/fixtures/archives/` is the
regression fixture for historical multi-version resolution.
"""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
from pathlib import Path

from kosha.api.archive import (
    DUMP_NAME,
    METADATA_NAME,
    SealedArchiveError,
)
from kosha.settings import get_settings

_APP = Path(__file__).resolve().parent
_ROOT = _APP.parent

# dict.L.n where L may itself contain dots (suffixed L-numbers, e.g. ap90 455.2)
# and n is the final dotted segment. The @version is split off FIRST so a
# dotted version (9.9.9) can't be mistaken for part of L/n.
_RE_SENSE_BASE = re.compile(r"^(?P<dict>[^.]+)\.(?P<L>.+)\.(?P<n>\d+)$")


def releases_dir() -> Path:
    """The citation-archive mount.

    W0C (H1945): read from typed settings rather than this module's own
    `os.getenv`, so `KOSHA_ARCHIVE_DIR` — the documented knob — actually moves
    where citations resolve from. `KOSHA_RELEASES_DIR` still works as a
    deprecated alias; `refresh=True` because tests set the variable after
    import and a cached value would ignore them.
    """
    return get_settings(refresh=True).archive_dir


def parse_sense_id(sense_id: str):
    """(dict, L, sense_n:int, version|None). None on malformed input."""
    base, _, version = sense_id.partition("@")
    m = _RE_SENSE_BASE.match(base)
    if not m:
        return None
    return m.group("dict"), m.group("L"), int(m.group("n")), (version or None)


def archive_dir_path(version: str) -> Path:
    """Return the directory for ``version`` inside the configured archive mount.

    Rejects path-traversal segments so a version string can never escape
    ``releases_dir()``.
    """
    if not version or "/" in version or "\\" in version or version in (".", ".."):
        raise ValueError(f"invalid archive version name: {version!r}")
    base = releases_dir().resolve()
    target = (base / version).resolve()
    if target.parent != base:
        raise ValueError(f"archive version escapes mount: {version!r}")
    return target


def archive_db_path(version: str) -> Path:
    return archive_dir_path(version) / DUMP_NAME


def is_archive_sealed(version: str) -> bool:
    """True when ``version`` already has a sealed dump or release identity."""
    vdir = archive_dir_path(version)
    return (vdir / DUMP_NAME).exists() or (vdir / METADATA_NAME).exists()


def has_archive(version: str) -> bool:
    return archive_db_path(version).exists()


ARCHIVE_SCHEMA = """
CREATE TABLE IF NOT EXISTS archive (
    sense_id TEXT PRIMARY KEY,
    dict TEXT NOT NULL, L TEXT NOT NULL, sense_n INTEGER NOT NULL,
    headword TEXT, text_raw TEXT NOT NULL
);
"""


def resolve_sense(version: str, sense_id: str):
    """Look up an archived sense by its full id (with or without the @version
    suffix — the suffix, if present, must match `version`). Returns a dict or
    None if the version is not archived or the id is absent from it."""
    path = archive_db_path(version)
    if not path.exists():
        return None
    # Match on the id *without* the @version suffix (archive keys are stored
    # bare so a dump is version-agnostic in its own directory).
    bare = sense_id.split("@", 1)[0]
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        row = con.execute(
            "SELECT * FROM archive WHERE sense_id=?", (bare,)).fetchone()
    finally:
        con.close()
    return dict(row) if row else None


def write_archive(
    version: str,
    senses,
    *,
    frozen_manifest: dict | None = None,
) -> Path:
    """Freeze `senses` into a new, immutable version archive + `release.json`.

    W2A immutability contract:
      * A version can be frozen **once**. If `{releases_dir}/{version}` already
        holds `senses.sqlite` or `release.json`, raise `SealedArchiveError`
        **before** opening or modifying any file on disk, leaving existing
        bytes and sha256 bit-for-bit unchanged.
      * To publish updated senses, freeze under a new version identifier.
      * Both files are staged in temporary siblings and published without
        overwriting existing files (`O_EXCL`), eliminating in-place mutation
        and partial-write windows.
      * Always writes `release.json` carrying the sha256 of `senses.sqlite`.
    """
    vdir = archive_dir_path(version)
    path = vdir / DUMP_NAME
    meta_path = vdir / METADATA_NAME

    if path.exists() or meta_path.exists():
        raise SealedArchiveError(
            f"archive version {version!r} at {vdir} is already sealed and "
            f"immutable; cut a new version instead of overwriting in place"
        )

    rows = list(senses)
    vdir.mkdir(parents=True, exist_ok=True)

    tmp_db_fd, tmp_db_name = tempfile.mkstemp(
        prefix=".senses.", suffix=".sqlite.tmp", dir=str(vdir)
    )
    os.close(tmp_db_fd)
    tmp_db = Path(tmp_db_name)
    tmp_meta: Path | None = None
    try:
        con = sqlite3.connect(tmp_db)
        try:
            con.executescript(ARCHIVE_SCHEMA)
            con.executemany(
                "INSERT INTO archive "
                "(sense_id, dict, L, sense_n, headword, text_raw) VALUES "
                "(:sense_id, :dict, :L, :sense_n, :headword, :text_raw)",
                rows,
            )
            con.commit()
        finally:
            con.close()

        digest = hashlib.sha256(tmp_db.read_bytes()).hexdigest()
        metadata: dict[str, object] = {
            "version": version,
            "sha256": digest,
            "senses": len(rows),
        }
        if frozen_manifest is not None:
            if frozen_manifest.get("release_tag"):
                metadata["frozen_manifest_tag"] = frozen_manifest["release_tag"]
            if frozen_manifest.get("sha256"):
                metadata["frozen_manifest_sha256"] = frozen_manifest["sha256"]
            if frozen_manifest.get("frozen_from_commit"):
                metadata["frozen_from_commit"] = frozen_manifest["frozen_from_commit"]

        tmp_meta_fd, tmp_meta_name = tempfile.mkstemp(
            prefix=".release.", suffix=".json.tmp", dir=str(vdir)
        )
        os.close(tmp_meta_fd)
        tmp_meta = Path(tmp_meta_name)
        tmp_meta.write_text(
            json.dumps(metadata, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

        # Publish without overwriting an existing sealed archive (atomic on POSIX).
        try:
            os.link(tmp_db, path)
            os.link(tmp_meta, meta_path)
        except FileExistsError as exc:
            raise SealedArchiveError(
                f"archive version {version!r} at {vdir} was sealed concurrently; "
                f"refusing to overwrite"
            ) from exc
    finally:
        if tmp_db.exists():
            tmp_db.unlink()
        if tmp_meta is not None and tmp_meta.exists():
            tmp_meta.unlink()

    return path
