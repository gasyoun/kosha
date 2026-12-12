# 2026-12-12 — drop the redundant `inflections_form` index (159 MB)

`inflections_form (form_slp1)` duplicated the leading column of the `inflections`
primary key, so `sqlite_autoindex_inflections_1` already serves every equality /
range / order query on `form_slp1` — EXPLAIN QUERY PLAN on the reverse-lookup
query picks the PK covering index, never the standalone one. dbstat on the
production DB (12-12-2026): the index held 159.1 MB of 1,685.6 MB; after
`DROP INDEX` the btree total was 1,526.4 MB with the same query plan. Removed
from [scripts/build_db.py](https://github.com/gasyoun/kosha/blob/main/scripts/build_db.py)
so the next rebuild ships without it; the lookup-path table in
[docs/KOSHA_DB_COMPLETENESS_AUDIT.md](https://github.com/gasyoun/kosha/blob/main/docs/KOSHA_DB_COMPLETENESS_AUDIT.md)
now points at the PK prefix. Regression:
[tests/test_inflections_index.py](https://github.com/gasyoun/kosha/blob/main/tests/test_inflections_index.py)
asserts the standalone index is absent and the form lookup plans through the PK.
No data bytes changed; every read path keeps its covering index.
