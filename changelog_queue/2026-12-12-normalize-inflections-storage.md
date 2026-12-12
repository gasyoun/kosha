# 2026-12-12 — normalize `inflections`: −453 MB of btree pages (27%)

The 6.9M-row paradigm inventory repeated its labels as TEXT on every row
(`source` alone was 112 MB of identical `cologne_mwinflect`, `refs` 115 MB over
191,277 distinct values). It now lives in `inflections_cells` (metadata as
INTEGER ids) plus nine `inflection_dim_*` dictionaries, and `inflections` is a
VIEW projecting the original TEXT columns back — every reader
(`app/paradigm.py`, `app/reverse_lookup.py`, audit scripts) keeps its SQL
unchanged.

Measured on the production DB (dbstat, 12-12-2026): **1,685.6 MB → 1,232.2 MB**
of btree pages; the file goes **1.6 GiB → 1.1 GiB** after `VACUUM`
(integrity_check ok). All **6,930,902 rows** are preserved, with per-column
count / distinct / total-length parity on all 12 columns against the legacy
table. The served lookups keep their plans: form → PK autoindex
`sqlite_autoindex_inflections_cells_1`, lemma → `inflections_cells_lemma`.

`build_db.connect()` migrates a legacy DB in place once (idempotent; `inflections`
is a view afterwards) and vacuums it, so a stale local checkout keeps working
instead of a stage writing to `inflections_cells` while reads hit the old table.
Writers encode through [scripts/inflection_codec.py](https://github.com/gasyoun/kosha/blob/main/scripts/inflection_codec.py)
(`build_inflections`, `build_hybrid_forms`, `build_pronoun_corrections`); the
storage split copies the dimensions and the view with the inflections file
(`src/kosha/query/split.py`).

Acceptance: fixture build + `tests/test_inflections_index.py`,
`test_db_layers.py`, `test_storage_facade.py`, `test_build_dag.py` 42 passed /
1 skipped; full suite 692 passed with only the pre-existing `httpx2`-missing
environment errors. No data values changed.
