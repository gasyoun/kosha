"""kosha D4 pytest suite — the four kosha API v1 endpoints + /health, and
Salt facade parity for agni/indra/ka (PHASE1_PLAN.md D4's required check).

Requires data/db/kosha.db built (scripts/build_db.py, D1-D3). Local-only
(A3: local-first) — no CI wiring implied.
"""
import sys
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.main import app
from kosha.settings import get_settings

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_meta():
    r = client.get("/api/v1/meta")
    assert r.status_code == 200
    body = r.json()
    # Independently query the same configured core database read-only.
    with closing(sqlite3.connect(
        get_settings().core_db.resolve().as_uri() + "?mode=ro", uri=True,
    )) as con:
        expected = con.execute("SELECT COUNT(*) FROM lemmas").fetchone()[0]
    assert body["counts"]["lemmas"] == expected
    assert {s["dict"] for s in body["sources"]} == {"mw", "pwg", "ap90"}


def test_lemma_found():
    r = client.get("/api/v1/lemma/agni")
    assert r.status_code == 200
    body = r.json()
    assert len(body["results"]) > 0
    assert all(e["kosha"]["dict"] in ("mw", "pwg", "ap90") for e in body["results"])
    assert all(e["kosha"]["sense_ids"] for e in body["results"])


def test_lemma_not_found():
    r = client.get("/api/v1/lemma/zzznonexistentzzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "lemma_not_found"


def test_lemma_encoding_auto_detect():
    # deva, iast, slp1 for the same word all resolve to the same entry set
    slp1 = client.get("/api/v1/lemma/agni?in=slp1").json()["results"]
    iast = client.get("/api/v1/lemma/agni?in=iast").json()["results"]  # agni has no diacritics but scheme still explicit
    assert len(slp1) == len(iast) > 0


def test_form_bhagavan_resolves():
    r = client.get("/api/v1/form/BagavAn?in=slp1")
    assert r.status_code == 200
    lemmas = {l_["lemma_slp1"] for l_ in r.json()["results"][0]["lemmas"]}
    assert "Bagavant" in lemmas


def test_form_miss_returns_empty_not_error():
    r = client.get("/api/v1/form/zzznonexistentformzzz?in=slp1")
    assert r.status_code == 200
    assert r.json()["results"][0]["lemmas"] == []


def test_search_prefix_and_pagination():
    r = client.get("/api/v1/search?q=agn&mode=prefix&limit=5&offset=0")
    assert r.status_code == 200
    body = r.json()
    assert len(body["results"]) == 5
    assert body["query"]["total"] > 5


def test_search_limit_over_200_rejected():
    r = client.get("/api/v1/search?q=a&limit=500")
    assert r.status_code == 400


def test_search_prefix_case_significant_excludes_kha():
    # H838: SLP1 is case-significant ('k' = ka, 'K' = kha). A 'ka'-prefix
    # search must never return 'Ka'-initial (kha) lemmas -- the case-insensitive
    # `LIKE 'ka%'` this replaced let 15 kha lemmas leak into just the first
    # ranked page (Kalu, KaRqa, Ka, ... verified against data/db/kosha.db).
    r = client.get("/api/v1/search?q=ka&mode=prefix&limit=200")
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) > 0
    assert all(res["slp1"].startswith("ka") for res in results)
    assert not any(res["slp1"].startswith("Ka") for res in results)


def test_sense_roundtrip_from_lemma():
    lemma_r = client.get("/api/v1/lemma/agni")
    sense_id = lemma_r.json()["results"][0]["kosha"]["sense_ids"][0]
    r = client.get(f"/api/v1/sense/{sense_id}")
    assert r.status_code == 200
    result = r.json()["results"][0]
    assert result["sense_id"] == sense_id
    assert result["cite"]["text"] == sense_id


def test_sense_not_found():
    r = client.get("/api/v1/sense/mw.999999999.1@0.1.0-dev")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "sense_not_found"


def test_sense_bad_id_format():
    r = client.get("/api/v1/sense/not-a-valid-id")
    assert r.status_code == 400


# ---------------------------------------------------------------------------
# Salt facade parity (PHASE1_PLAN.md D4 check): agni, indra, ka against real
# MW data. Ground truth: csl-apidev api1/salt_common.php id-minting logic
# (no live csl-apidev instance exists to hit — see data/SOURCES.md D4 note)
# plus doc/salt_api_handoff.md's documented counts/examples.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("headword,expected_count", [("agni", 10), ("indra", 17), ("ka", 31)])
def test_salt_entries_record_counts(headword, expected_count):
    r = client.get(f"/dicts/mw/restful/entries?query={headword}")
    assert r.status_code == 200
    entries = r.json()["data"]["entries"]
    assert len(entries) == expected_count
    ids = [e["id"] for e in entries]
    assert len(set(ids)) == len(ids), "Salt ids must be unique within a homonym group"


def test_salt_ka_homonym_ids_match_documented_subset():
    # doc/salt_api_handoff.md's illustrative example for 'ka': the 4
    # <info hui="N"/>-marked primary homonyms mint bare -N suffixes.
    r = client.get("/dicts/mw/restful/entries?query=ka")
    ids = {e["id"] for e in r.json()["data"]["entries"]}
    assert {"lemma-ka-1", "lemma-ka-2", "lemma-ka-3", "lemma-ka-4"} <= ids
    assert "lemma-ka-L41336.05" in ids  # doc-cited decimal-lnum fallback example


def test_salt_agni_l890_matches_documented_shape():
    r = client.get("/dicts/mw/restful/entries?query=agni")
    e890 = next(e for e in r.json()["data"]["entries"] if e["id"] == "lemma-agni-L890")
    assert e890["csl"]["page"] == "5"
    assert e890["csl"]["column"] == "1"
    assert e890["csl"]["accentedKey"] == "agni/"
    assert "Uṇ." in e890["csl"]["references"]


def test_salt_ids_roundtrip():
    r = client.get("/dicts/mw/restful/ids?ids=lemma-agni-L890&ids=lemma-agni-L891")
    assert r.status_code == 200
    ids = {e["id"] for e in r.json()["data"]["ids"]}
    assert ids == {"lemma-agni-L890", "lemma-agni-L891"}


def test_salt_ids_bare_lemma_returns_all_homonyms():
    r = client.get("/dicts/mw/restful/ids?ids=lemma-ka")
    assert r.status_code == 200
    assert len(r.json()["data"]["ids"]) == 31


def test_salt_unknown_dict():
    r = client.get("/dicts/zzz/restful/entries?query=agni")
    assert "error" in r.json()


def test_salt_entries_prefix_case_significant_excludes_kha():
    # H838 fix ported to the Salt facade (H1369): the same LIKE 'q%' scan
    # H838 replaced in /api/v1/search also lived here as query_type=prefix,
    # unfixed. SLP1 is case-significant ('k'=ka, 'K'=kha); the entries table
    # sorts 'K...' (kha) before 'k...' (ka) in BINARY collation, so under the
    # old case-insensitive LIKE the default size=25 first page was 100% kha
    # leakage -- a 'ka'-prefix Salt query returned zero real 'ka' entries.
    r = client.get("/dicts/mw/restful/entries?query=ka&query_type=prefix&size=25")
    assert r.status_code == 200
    entries = r.json()["data"]["entries"]
    assert len(entries) > 0
    ids = {e["id"] for e in entries}
    # Every returned Salt id must be minted from a 'ka'-prefixed (not 'Ka') key.
    assert all(i.startswith("lemma-ka") for i in ids), ids
    assert not any(i.startswith("lemma-Ka") for i in ids), ids


# ---------------------------------------------------------------------------
# Print co-location — /api/v1/page + /api/v1/neighbors (app/neighbors.py)
# ---------------------------------------------------------------------------

def test_page_column_colocation():
    # PWG vol 1 column 4 held exactly the aṃśa-cluster (13 entries).
    r = client.get("/api/v1/page/pwg", params={"vol": 1, "page": 4})
    assert r.status_code == 200
    body = r.json()
    assert body["query"]["unit"] == "column"
    assert body["query"]["label"] == "pwg 1-0004"
    assert body["query"]["count"] == 13
    assert all(e["pc_raw"] == "1-0004" for e in body["results"])
    assert body["results"][0]["headword"] == "aṃśa"


def test_page_merge_folds_two_columns():
    # merge=1 folds columns 3+4 into one physical leaf; superset of column 4.
    col = client.get("/api/v1/page/pwg", params={"vol": 1, "page": 4}).json()["query"]["count"]
    page = client.get("/api/v1/page/pwg", params={"vol": 1, "page": 2, "merge": 1}).json()
    assert page["query"]["label"] == "pwg 1-p0002"
    assert page["query"]["count"] > col


def test_neighbors_flags_query_entry():
    r = client.get("/api/v1/neighbors/pwg/13")
    assert r.status_code == 200
    body = r.json()
    q = [e for e in body["results"] if e["is_query"]]
    assert len(q) == 1 and q[0]["L"] == "13"
    # every neighbour shares the query entry's column
    assert {e["pc_raw"] for e in body["results"]} == {"1-0004"}
    # H839 (13-07-2026): PWG scan_url now folds vol into page ("1-0004", not
    # bare "4") -- Cologne's servepdf.php has no vol=/volume= param, so a bare
    # page number silently defaulted to volume 1 regardless of the true volume.
    assert q[0]["scan_url"].endswith("servepdf.php?page=1-0004")


def test_neighbors_unknown_entry():
    r = client.get("/api/v1/neighbors/pwg/99999999")
    assert r.status_code == 404


def test_page_unknown_dict():
    r = client.get("/api/v1/page/zzz", params={"page": 1})
    assert r.status_code == 404
