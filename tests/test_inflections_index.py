"""The `inflections` PK prefix serves form lookups; no standalone form index.

`inflections_form (form_slp1)` duplicated the primary key's leading column and
held 159 MB of the 1.6 GiB production DB (dbstat, 12-12-2026). The PK autoindex
`sqlite_autoindex_inflections_cells_1` is covering for the reverse-lookup
query, so the standalone index is dead weight and must not regrow.
"""


def test_no_standalone_form_index(fixture_con):
    names = {
        row[1]
        for row in fixture_con.execute("PRAGMA index_list('inflections_cells')")
    }
    assert "inflections_form" not in names
    assert "inflections_cells_lemma" in names


def test_form_lookup_plans_through_pk(fixture_con):
    plan = " ".join(
        row[3]
        for row in fixture_con.execute(
            "EXPLAIN QUERY PLAN "
            "SELECT lemma_slp1, model, gcase, number "
            "FROM inflections WHERE form_slp1=?",
            ("rAmaH",),
        )
    )
    assert "sqlite_autoindex_inflections_cells_1" in plan
    assert "inflections_form" not in plan


def test_view_decodes_the_dimensions(fixture_con):
    """`inflections` projects TEXT back, so readers never see integer ids."""
    row = fixture_con.execute(
        "SELECT model, source FROM inflections LIMIT 1"
    ).fetchone()
    assert row is not None
    assert row[0] and not str(row[0]).isdigit()
    assert row[1] and not str(row[1]).isdigit()
