"""Codec for the normalized `inflections` store (12-12-2026).

`inflections` is the 6.9M-row paradigm inventory and used to carry its
case/tense labels as repeated TEXT on every row (`source` alone was 112 MB of
identical 'cologne_mwinflect'). The physical store is now:

  * `inflections_cells` -- one row per analysis, metadata as INTEGER ids;
  * nine `inflection_dim_*` tables -- the id <-> TEXT dictionaries;
  * `inflections` -- a VIEW projecting the original TEXT columns back, so
    every reader (`app/paradigm.py`, `app/reverse_lookup.py`, audit scripts)
    keeps its old SQL unchanged.

Writers (build_inflections, build_hybrid_forms, build_pronoun_corrections)
encode through :class:`InflectionCodec` instead of inserting TEXT directly.
Measured on the production DB: 1,685.6 MB -> 1,232.2 MB of btree pages
(dbstat), same 6,930,902 rows, same query plans for the served lookups.
"""

from __future__ import annotations

CELLS_TABLE = "inflections_cells"

#: column -> (dimension table, nullable). Order is the view's column order.
DIMS: dict[str, tuple[str, bool]] = {
    "model": ("inflection_dim_model", False),
    "gender": ("inflection_dim_gender", True),
    "gcase": ("inflection_dim_gcase", True),
    "number": ("inflection_dim_number", True),
    "person": ("inflection_dim_person", True),
    "tense": ("inflection_dim_tense", True),
    "voice": ("inflection_dim_voice", True),
    "refs": ("inflection_dim_refs", True),
    "source": ("inflection_dim_source", False),
}

#: Every column of `inflections_cells` / the `inflections` view, in order.
ALL_COLUMNS: tuple[str, ...] = (
    "form_slp1",
    "lemma_slp1",
    "model",
    "gender",
    "gcase",
    "number",
    "person",
    "tense",
    "voice",
    "refs",
    "source",
    "disputed",
)

#: The read-side projection. Keep column names and order identical to the old
#: table so `SELECT *` and named-column SQL behave the same.
VIEW_SQL = """
CREATE VIEW IF NOT EXISTS inflections AS
SELECT c.form_slp1,
       c.lemma_slp1,
       dm.v AS model,
       dg.v AS gender,
       dca.v AS gcase,
       dn.v AS number,
       dp.v AS person,
       dt.v AS tense,
       dv.v AS voice,
       dr.v AS refs,
       ds.v AS source,
       c.disputed
FROM inflections_cells c
JOIN inflection_dim_model dm ON dm.id = c.model
LEFT JOIN inflection_dim_gender dg ON dg.id = c.gender
LEFT JOIN inflection_dim_gcase dca ON dca.id = c.gcase
LEFT JOIN inflection_dim_number dn ON dn.id = c.number
LEFT JOIN inflection_dim_person dp ON dp.id = c.person
LEFT JOIN inflection_dim_tense dt ON dt.id = c.tense
LEFT JOIN inflection_dim_voice dv ON dv.id = c.voice
LEFT JOIN inflection_dim_refs dr ON dr.id = c.refs
JOIN inflection_dim_source ds ON ds.id = c.source
"""

#: DDL for the dimension tables (the cells table and view live in build_db's
#: SCHEMA because they reference the historical comment block).
DIM_SQL = "\n".join(
    f"""CREATE TABLE IF NOT EXISTS {table} (
    id INTEGER PRIMARY KEY,
    v TEXT UNIQUE
);"""
    for table, _nullable in DIMS.values()
)


class InflectionCodec:
    """Resolve TEXT metadata to dimension ids for one connection.

    The id maps are cached in memory: a bulk load of 6.9M rows resolves each
    value once. Single-writer build stages, so no cross-connection races.
    """

    def __init__(self, con):
        self.con = con
        self._maps: dict[str, dict[str, int]] = {}
        for column, (table, _nullable) in DIMS.items():
            self._maps[column] = {
                v: i for i, v in con.execute(f"SELECT id, v FROM {table}")
            }

    def lookup(self, column: str, value):
        """Existing id for `value`, or None (never creates a dimension row)."""
        if value is None:
            return None
        return self._maps[column].get(value)

    def id(self, column: str, value):
        """Id for `value`, inserting the dimension row on first sight."""
        if value is None:
            return None
        table = DIMS[column][0]
        cached = self._maps[column].get(value)
        if cached is not None:
            return cached
        cur = self.con.execute(f"INSERT INTO {table} (v) VALUES (?)", (value,))
        self._maps[column][value] = cur.lastrowid
        return cur.lastrowid

    def encode(self, columns, row) -> tuple:
        """Encode one row given its source column names."""
        out = []
        for column, value in zip(columns, row):
            out.append(self.id(column, value) if column in DIMS else value)
        return tuple(out)

    def insert(self, columns, rows, *, or_ignore: bool = True,
               batch: int = 50_000) -> int:
        """Encode and bulk-insert source rows into `inflections_cells`."""
        columns = list(columns)
        unknown = set(columns) - set(ALL_COLUMNS)
        if unknown:
            raise ValueError(f"unknown inflections columns: {sorted(unknown)}")
        verb = "INSERT OR IGNORE" if or_ignore else "INSERT"
        sql = (
            f"{verb} INTO {CELLS_TABLE} ({', '.join(columns)}) "
            f"VALUES ({', '.join('?' for _ in columns)})"
        )
        total = 0
        buf = []
        for row in rows:
            buf.append(self.encode(columns, row))
            if len(buf) >= batch:
                total += self._flush(sql, buf)
                buf = []
        if buf:
            total += self._flush(sql, buf)
        return total

    def _flush(self, sql, buf) -> int:
        cur = self.con.executemany(sql, buf)
        return cur.rowcount if cur.rowcount is not None and cur.rowcount >= 0 else len(buf)
