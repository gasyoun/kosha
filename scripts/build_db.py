"""kosha — build kosha.db from source feeds.

Phase 1 (PHASE1_PLAN.md D1-D3): vendor the lemma spine, load per-dict
entries, import the forms layer. Stage order and prerequisites are declared in
[`kosha.build.stages`](https://github.com/gasyoun/kosha/blob/main/src/kosha/build/stages.py);
this file keeps the stage *bodies* for lemmas/heritage and the schema, and
delegates orchestration to
[`kosha.build.dag`](https://github.com/gasyoun/kosha/blob/main/src/kosha/build/dag.py).

    python scripts/build_db.py                       # full declared DAG
    python scripts/build_db.py --stage lemmas        # one stage + its prerequisites
    python scripts/build_db.py --plan                # print the order, build nothing
    python scripts/build_db.py --profile fixture     # compact public fixture build

No-flag means *every declared stage*, not the four that used to have an
`if args.stage in (None, ...)` test — see
[integrity issue #210](https://github.com/gasyoun/kosha/issues/210).
Idempotent: each stage drops and rebuilds its own tables, and the DAG builds
into a temporary target that is promoted only after its postconditions pass.
"""
import csv
import json
import sqlite3
import sys
from pathlib import Path

from inflection_codec import (
    ALL_COLUMNS,
    CELLS_TABLE,
    DIM_SQL,
    VIEW_SQL,
    InflectionCodec,
)

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "db" / "kosha.db"


def _find_github_root(start: Path) -> Path:
    """Walk up from ROOT to the GitHub/ dir that holds sibling repos.

    ROOT.parent is correct for a normal checkout, but a git worktree
    (kosha/.claude/worktrees/<name>/) nests ROOT two levels deeper, which
    would silently point SIBLING at .claude/worktrees/ instead of GitHub/.
    """
    for candidate in (start, *start.parents):
        if (candidate / "SanskritLexicography").is_dir():
            return candidate
    return start.parent


# SanskritLexicography is a sibling repo (org convention: all repos under
# the same GitHub/ root). Consume, don't rebuild (SHARED_CODE.md).
SIBLING = _find_github_root(ROOT)
UNION_HEADWORDS = SIBLING / "SanskritLexicography" / "HeadwordLists" / "union" / "union_headwords.tsv"
FREQ_TSV = ROOT / "data" / "frequency" / "lemma_frequency.tsv"
HERITAGE_CROSSWALK = SIBLING / "SanskritLexicography" / "HeadwordLists" / "mw_heritage_crosswalk.tsv"

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE IF NOT EXISTS sources (
    dict TEXT PRIMARY KEY,
    title TEXT, edition TEXT,
    csl_orig_commit TEXT NOT NULL,
    source_path TEXT,
    pc_format TEXT NOT NULL,
    pc_coverage REAL,
    entry_count INTEGER
);

-- P3 evidence-layer columns (band, first_era, example_*) are added by an
-- ALTER TABLE migration in scripts/build_evidence.py ensure_columns(), not
-- listed here, so a fresh CREATE and a migrated pre-P3 DB converge on the
-- same shape without a second code path.
CREATE TABLE IF NOT EXISTS lemmas (
    slp1 TEXT PRIMARY KEY,
    iast TEXT NOT NULL,
    n_dicts INTEGER, dicts TEXT, gender TEXT,
    count_all INTEGER, grammar_all TEXT, rank_all INTEGER,
    periods TEXT, periods_sum INTEGER, coverage_pct REAL, core_rank INTEGER
);

CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY,
    dict TEXT NOT NULL REFERENCES sources(dict),
    L TEXT NOT NULL,
    slp1_key TEXT NOT NULL,
    k2 TEXT,
    pc_raw TEXT,
    vol INTEGER, page INTEGER, col TEXT,
    body TEXT NOT NULL,
    UNIQUE(dict, L)
);
-- Lemma lookups filter (dict, slp1_key) and ORDER BY L. A covering
-- (dict, slp1_key, L) index serves BOTH the equality seek and the ordering, so
-- the planner never falls back to scanning the whole dict via the UNIQUE(dict,L)
-- autoindex (measured D5: that scan cost ~240 ms/lookup; this index: ~0.3 ms —
-- a plain slp1_key-only index was NOT chosen because ORDER BY L made the planner
-- prefer the ordered autoindex-scan). See D5_MEASUREMENTS.md §3.
CREATE INDEX IF NOT EXISTS entries_dict_key ON entries(dict, slp1_key, L);
-- Print co-location (app/neighbors.py): "which entries shared a printed column".
-- The /api/v1/page + /api/v1/neighbors endpoints seek (dict, vol, page) and
-- order by L, so a (dict, vol, page, L) index serves both the group filter and
-- the printed-order sort without a table scan.
CREATE INDEX IF NOT EXISTS entries_dict_loc ON entries(dict, vol, page, L);

CREATE TABLE IF NOT EXISTS senses (
    entry_id INTEGER NOT NULL REFERENCES entries(id),
    sense_n INTEGER NOT NULL,
    span_start INTEGER NOT NULL, span_end INTEGER NOT NULL,
    PRIMARY KEY (entry_id, sense_n)
);

-- H111: `source` carries a trust ordering, highest first --
--   dcs      corpus-attested (DCS) -- highest trust
--   vidyut   rule-generated, DCS-miss fallback
--   heritage rule-generated full paradigm (Heritage/INRIA SL_morph.xml) --
--            lowest trust: the declension engine over-generates
--            grammatically-possible but unattested forms (hypergeneration),
--            and H105's hand-adjudication found occasional stem mis-assignment.
--            A heritage-only form/lemma must never be surfaced as authoritative
--            by kosha lookup or a downstream oracle without dcs/vidyut
--            corroboration (join on form_slp1 and check `source`).
-- `category` is NULL for dcs/vidyut; heritage rows carry the coarse Heritage
-- grammatical category (nominal/finite-verb/participle/...) so consumers can
-- filter out the over-generation-prone categories (iic/iiv/iip compounds are
-- the largest hypergeneration source) without re-deriving it from the XML.
CREATE TABLE IF NOT EXISTS forms (
    form_slp1 TEXT NOT NULL,
    lemma_slp1 TEXT NOT NULL,
    source TEXT NOT NULL,
    category TEXT,
    PRIMARY KEY (form_slp1, lemma_slp1, source)
);
CREATE INDEX IF NOT EXISTS forms_lemma ON forms(lemma_slp1);

-- P4 Wave K1 (ROADMAP_INFLECT_2026_2027.md D3: Cologne tables verbatim, not
-- vidyut -- that substitution is Wave E1's job later). Sourced from
-- MWinflect's nominals/pysanskritv2/tables/calc_tables.txt (the same
-- calc_tables.txt csl-inflect's own sqlite/lgtab1+lgtab2 builders consume --
-- see scripts/build_inflections.py for the exact ingest + case/number decode
-- derived from nominals/pydecl/decline.py's fixed 24-slot `sup` order).
-- Only nominal declensions are populated in K1; verb conjugations
-- (vlgtab1/vlgtab2) are blocked upstream in MWinflect's own verbs pipeline
-- `gcase`/`number` are NULL for indeclinables (model='ind').
--
-- P4 Wave K2a (H181): verb conjugations ARE now ingested. The upstream
-- MWinflect Python-2 syntax bug (verbs/pysanskritv2/inputs/clean.py's
-- parenthesized-tuple lambda parameter) was fixed and prepared as an
-- upstream PR, unblocking verbs/redo.sh -> verbs/pysanskritv2/tables/
-- calc_tables.txt (present-system conjugations: pre/ipf/ipv/opt x
-- active/middle/passive). Verb rows carry `person`/`tense`/`voice` (NULL for
-- nominals) and NULL gender/gcase; nominal rows carry gender/gcase/number and
-- NULL person/tense/voice. `model` is the declension paradigm for nominals
-- (m_a, n_a, m_vat, ind) or a "v_<gana>"/"v_p" conjugation-class tag for verbs.
--
-- P4 Wave E1 hybridize (H185, MG ruling 05/10-07-2026 -- HYBRIDIZE): Cologne
-- stays the attested base (D3), and scripts/build_hybrid_forms.py layers
-- vidyut-prakriya over it (a local library, R12-clean). `source` gains two
-- non-Cologne values: 'hybrid-natva-fix' (a vidyut-corrected form substituting
-- a ṇatva-bug cell, MWinflect#6) and 'vidyut-gap-fill' (a vidyut form for a
-- cell Cologne left empty, e.g. cardinal numerals). No Cologne row is deleted:
-- the buggy form stays for the reverse-lookup audit trail, and the display
-- layer (app/paradigm.py) prefers the fix. `disputed` (0/1) flags the
-- pronominal mis-models and feminine-stem forks for editorial review WITHOUT
-- overwriting them -- Cologne stays the default display, the flag is a signal.
-- 12-12-2026: normalized storage. The paradigm inventory is 6.9M rows and
-- used to repeat its labels as TEXT on every one (`source` alone was 112 MB
-- of identical 'cologne_mwinflect'). It now lives in `inflections_cells`
-- (metadata as INTEGER ids) + nine `inflection_dim_*` dictionaries, and
-- `inflections` is a VIEW projecting the original TEXT columns back so every
-- reader's SQL stays unchanged. DDL and codec: scripts/inflection_codec.py.
-- Measured on the production DB: 1,685.6 MB -> 1,232.2 MB of btree pages
-- (dbstat), same 6,930,902 rows, same plans for the served lookups.
CREATE TABLE IF NOT EXISTS inflections_cells (
    form_slp1 TEXT NOT NULL,
    lemma_slp1 TEXT NOT NULL,
    model INTEGER NOT NULL,
    gender INTEGER,
    gcase INTEGER,
    number INTEGER,
    person INTEGER,
    tense INTEGER,
    voice INTEGER,
    refs INTEGER,
    source INTEGER NOT NULL,
    disputed INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (form_slp1, lemma_slp1, model, gcase, number, person, tense, voice)
);
-- No standalone index on form_slp1: it is the PK's leading column, so the
-- autoindex already serves equality/range/order on it (EXPLAIN QUERY PLAN on
-- the reverse-lookup query picks sqlite_autoindex_inflections_cells_1, never a
-- separate index). The old duplicate cost 159 MB on the 1.6 GiB production DB.
CREATE INDEX IF NOT EXISTS inflections_cells_lemma ON inflections_cells(lemma_slp1);

-- P4 Wave K2a (H181): stem-normalization bridge. `inflections` (Cologne,
-- case/number-labeled) and `forms` (DCS/vidyut/heritage, lemma-only) cite the
-- same lexeme under different stem spellings -- classically the strong/weak
-- nasal stem (Bagavant in `forms` vs Bagavat in `inflections`), or -an/-a
-- (rAjan/rAja). This crosswalk maps each variant stem spelling to ONE
-- canonical lemma key so the reverse-lookup pipeline surfaces a single
-- unified answer. Built by scripts/build_stem_bridge.py: data-gated (a pair is
-- bridged only when the two spellings SHARE a surface form AND are equal under
-- a whitelisted morphophonemic collapse), so unrelated homographs are never
-- merged. See data/SOURCES.md for the rule and coverage.
CREATE TABLE IF NOT EXISTS stem_bridge (
    variant_slp1 TEXT NOT NULL PRIMARY KEY,
    canonical_slp1 TEXT NOT NULL,
    rule TEXT
);
CREATE INDEX IF NOT EXISTS stem_bridge_canonical ON stem_bridge(canonical_slp1);

-- H345: MW <-> Heritage (INRIA) entry-level crosswalk, consumed verbatim from
-- SanskritLexicography/HeadwordLists/mw_heritage_crosswalk.tsv (never
-- re-derived here -- the anchors come from the Heritage mirror's own MW<->DICO
-- alignment, see that repo's mw_heritage_crosswalk.md). One row per unique MW
-- key1 (SLP1, = entries.slp1_key for dict='mw'), full crosswalk fidelity
-- including uncovered rows so "known uncovered" and "not an MW key" stay
-- distinguishable. Match tiers, from `covered` x `anchor`:
--   covered=1, anchor set   -- resolved to a DICO page anchor (link-out works)
--   covered=1, anchor NULL  -- covered but anchor unresolved (homonym-suffix
--                              mismatch, ~2.3% of covered; documented upstream)
--   covered=0               -- MW entry not in Heritage's lexicon
-- This is a coverage WITNESS only (is the headword in Heritage's hand-built
-- lexicon?), independent of forms.source='heritage' (H111's rule-generated
-- paradigm forms, lowest-trust). Do not conflate the two layers.
CREATE TABLE IF NOT EXISTS heritage_anchor (
    mw_key1 TEXT NOT NULL PRIMARY KEY,
    covered INTEGER NOT NULL,
    anchor TEXT
);
"""

# Normalized inflections store (12-12-2026): the dimension tables and the
# read-side view are defined once in scripts/inflection_codec.py so the
# fresh-build schema and the legacy-DB migration cannot drift apart.
SCHEMA += DIM_SQL + VIEW_SQL


def _normalize_inflections(con):
    """One-time in-place migration: legacy TEXT `inflections` table ->
    `inflections_cells` + dimension rows + the `inflections` view.

    Idempotent: after the first run `inflections` is a view and this returns
    immediately. The DB is a rebuildable artifact (D5-2), but a stale local DB
    must keep working -- otherwise a stage would populate `inflections_cells`
    while reads still hit the old table.
    """
    row = con.execute(
        "SELECT type FROM sqlite_master WHERE name='inflections'").fetchone()
    if row is None or row["type"] != "table":
        return
    cols = [r[1] for r in con.execute("PRAGMA table_info(inflections)")]
    wanted = [c for c in ALL_COLUMNS if c in cols]
    codec = InflectionCodec(con)
    cur = con.execute(f"SELECT {', '.join(wanted)} FROM inflections")
    try:
        n = codec.insert(wanted, cur, or_ignore=False)
    finally:
        cur.close()
    con.execute("DROP TABLE inflections")
    con.execute(VIEW_SQL)
    con.commit()
    # Only a legacy DB has a freelist to reclaim; a fresh build never runs this.
    con.execute("VACUUM")
    print(f"[inflections] migrated legacy TEXT table -> {CELLS_TABLE} "
          f"({n} rows; `inflections` is now a view)")


def connect(db_path=None):
    """Open (and migrate) a build target.

    W0B (H1944): the target is a parameter so the DAG can build into a
    temporary file and promote it atomically. Called with no argument it still
    opens the canonical `data/db/kosha.db`, which is what the standalone
    `--stage` entry point and every existing caller expect.
    """
    db_path = Path(db_path) if db_path is not None else DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    # H111 migration: CREATE TABLE IF NOT EXISTS above is a no-op against a
    # pre-existing kosha.db from before the `category` column was added.
    cols = {row[1] for row in con.execute("PRAGMA table_info(forms)")}
    if "category" not in cols:
        con.execute("ALTER TABLE forms ADD COLUMN category TEXT")
        con.commit()
    # K2a (H181) migration: verb columns on `inflections` (nullable, so
    # pre-K2a nominal rows keep working; `--stage inflections` repopulates
    # both nominals and verbs). ALTER can't widen the PRIMARY KEY of an
    # existing table, but verb rows carry NULL gcase (NULLs never collide in a
    # SQLite unique index) and are Python-deduped in build_inflections, so the
    # old PK stays correct; a fresh DB gets the wider PK from SCHEMA above.
    icols = {row[1] for row in con.execute("PRAGMA table_info(inflections)")}
    for c in ("person", "tense", "voice"):
        if c not in icols:
            con.execute(f"ALTER TABLE inflections ADD COLUMN {c} TEXT")
    # E1 hybridize (H185) migration: `source` predates this DB build, but
    # `disputed` may not. Add it (NOT NULL DEFAULT 0) so a pre-E1 kosha.db
    # queried before `--stage hybrid` runs doesn't error on the missing column.
    if "disputed" not in icols:
        con.execute("ALTER TABLE inflections ADD COLUMN disputed INTEGER NOT NULL DEFAULT 0")
    if "source" not in icols:
        con.execute(
            "ALTER TABLE inflections ADD COLUMN source TEXT NOT NULL "
            "DEFAULT 'cologne_mwinflect'")
    con.commit()
    _normalize_inflections(con)
    # P3 migration: evidence-layer columns on lemmas (band, first_era,
    # example_*) -- see scripts/build_evidence.py ensure_columns(), called
    # again at --stage evidence time; done here too so a pre-existing DB
    # queried before that stage runs doesn't error on missing columns.
    from build_evidence import ensure_columns
    ensure_columns(con)
    return con


def build_lemmas(con):
    """D1 — vendor union_headwords.tsv, LEFT-JOIN the frequency sidecar."""
    if not UNION_HEADWORDS.exists():
        raise SystemExit(f"missing sibling feed: {UNION_HEADWORDS}")
    if not FREQ_TSV.exists():
        raise SystemExit(f"missing frequency sidecar: {FREQ_TSV}")

    freq = {}
    with open(FREQ_TSV, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            freq[row["lemma_slp1"]] = row

    con.execute("DELETE FROM lemmas")

    def _lemma_rows():
        # Generator (H4407): streams straight into `executemany` instead of
        # materializing all ~323k union_headwords rows as a Python list first.
        with open(UNION_HEADWORDS, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                slp1 = r["slp1"]
                fr = freq.get(slp1)
                yield (
                    slp1, r["iast"], int(r["n_dicts"]) if r["n_dicts"] else None,
                    r["dicts"], r["gender"] or None,
                    int(fr["count_all"]) if fr and fr["count_all"] else None,
                    fr["grammar_all"] if fr else None,
                    int(fr["rank_all"]) if fr and fr["rank_all"] else None,
                    fr["periods"] if fr else None,
                    int(fr["periods_sum"]) if fr and fr["periods_sum"] else None,
                    float(fr["coverage_pct"]) if fr and fr.get("coverage_pct") else None,
                    int(fr["core_rank"]) if fr and fr.get("core_rank") else None,
                )

    con.executemany(
        "INSERT INTO lemmas (slp1, iast, n_dicts, dicts, gender, "
        "count_all, grammar_all, rank_all, periods, periods_sum, "
        "coverage_pct, core_rank) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        _lemma_rows(),
    )
    con.commit()
    count = con.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
    joined = con.execute("SELECT COUNT(*) FROM lemmas WHERE count_all IS NOT NULL").fetchone()[0]
    print(f"[D1] lemmas: {count} rows loaded, {joined} carry a frequency signal")
    return count, joined


def build_heritage(con):
    """H345 — ingest the MW↔Heritage crosswalk verbatim (consume, don't
    rebuild). Sibling feed like union_headwords; needs the SanskritLexicography
    checkout. Idempotent: full delete + reload."""
    if not HERITAGE_CROSSWALK.exists():
        raise SystemExit(f"missing sibling feed: {HERITAGE_CROSSWALK}")

    con.execute("DELETE FROM heritage_anchor")

    def _heritage_rows():
        with open(HERITAGE_CROSSWALK, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                yield (
                    r["mw_key1"],
                    int(r["covered_flag"]),
                    r["heritage_entry_anchor"] or None,
                )

    con.executemany(
        "INSERT INTO heritage_anchor (mw_key1, covered, anchor) VALUES (?,?,?)",
        _heritage_rows(),
    )
    con.commit()
    total = con.execute("SELECT COUNT(*) FROM heritage_anchor").fetchone()[0]
    covered = con.execute("SELECT COUNT(*) FROM heritage_anchor WHERE covered=1").fetchone()[0]
    anchored = con.execute(
        "SELECT COUNT(*) FROM heritage_anchor WHERE covered=1 AND anchor IS NOT NULL"
    ).fetchone()[0]
    joined = con.execute(
        "SELECT COUNT(DISTINCT h.mw_key1) FROM heritage_anchor h "
        "JOIN entries e ON e.dict='mw' AND e.slp1_key=h.mw_key1 WHERE h.covered=1"
    ).fetchone()[0]
    print(f"[heritage] {total} MW keys loaded: {covered} Heritage-covered "
          f"({anchored} anchor-resolved, {covered - anchored} unresolved), "
          f"{joined} covered keys join a loaded MW entry")
    return total, covered, anchored, joined


def main(argv=None):
    """Thin CLI over the declarative DAG.

    W0B (H1944) moved the decision of *what runs* out of this function. It
    used to be a chain of `if args.stage in (None, "x")` tests in which five of
    the ten stages were reachable only by explicit flag, so the no-flag build
    silently produced a database missing entries, forms, inflections, hybrid,
    and stem_bridge — [integrity issue #210](https://github.com/gasyoun/kosha/issues/210).
    The order now lives in
    [`kosha.build.stages`](https://github.com/gasyoun/kosha/blob/main/src/kosha/build/stages.py)
    and cannot omit a stage by forgetting an `if`.
    """
    src = str(ROOT / "src")
    if src not in sys.path:
        # Compatibility shim (D11/D12): works whether or not the package has
        # been `pip install -e .`-ed. The installed import wins when present.
        sys.path.insert(0, src)
    from kosha.build import cli

    return cli.main(argv)


if __name__ == "__main__":
    raise SystemExit(main())
