- **W2A sealed sense archives are now enforced immutable at write time (`SealedArchiveError`), and
  historical-resolution tests are pinned to the committed `data-v0.6.0` frozen manifest (H-8984).**
  `app/versions.py::write_archive` refuses any write attempt against an already-sealed version
  directory (`senses.sqlite` or `release.json` present) before opening SQLite, stages new archives
  into temporary files and publishes them atomically with `os.link` (no silent overwrite on POSIX),
  and rejects path-traversal version names. `src/kosha/api/archive.py` and its companion
  `src/kosha/api/archive_manifest.py` add `SealedArchiveError`, `is_archive_sealed`,
  `validate_frozen_manifest`, and `validate_manifest_archive_pin`, plus a `senses` count check in
  `validate_version` and optional manifest/seal checks in `validate_historical_resolution`. New test
  module `tests/test_w2a_historical_resolution_v060.py` pins the real 15-row
  `data/manifest/frozen/data-v0.6.0.datasets.json` (#780, sha256 unchanged), proves older-version
  sense resolution, proves sealed-archive rewrite refusal leaves bytes and digests untouched, and
  proves manifest/tree and manifest/archive disagreements fail closed without auto-reconciliation.
