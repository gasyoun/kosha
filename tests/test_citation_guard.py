"""Synthetic tests of citation identity, not actual archive verification."""
import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src"))

from versions import parse_sense_id
from kosha.cite import cite_object, release_asset_url
from kosha.citation_guard import verify_candidate


class StrictCitationGuardTests(unittest.TestCase):
    def test_contract(self):
        sid = "mw.900.1@1.2.3"
        v = "1.2.3"
        toy_text = "fixture only"
        row = dict(sense_id=sid, dict="mw", L="900", sense_n=1, text_raw=toy_text,
                   cite=cite_object("mw", "900", 1, v, "https://example.invalid"))
        response = dict(data_version=v, results=[row])
        digest = hashlib.sha256(b"inert archive").hexdigest()
        evidence = dict(verified=True, version=v, url=release_asset_url(v),
                        archive_sha256=digest, actual_archive_sha256=digest,
                        sense_id=sid, text_sha256=hashlib.sha256(toy_text.encode()).hexdigest(),
                        rights="approved")

        def R(**kw):
            return dict(response, **kw)

        def RR(**kw):
            return R(results=[dict(row, **kw)])

        def A(**kw):
            return dict(evidence, **kw)

        cases = [
            ("exact toy positive", sid, response, evidence, None, "CONTRACT_MATCH_ONLY"),
            ("missing pin", "mw.900.1", response, evidence, None, "HOLD_PIN_REQUIRED"),
            ("empty pin", "mw.900.1@", response, evidence, None, "HOLD_PIN_REQUIRED"),
            ("whitespace pin", "mw.900.1@ ", response, evidence, None, "HOLD_PIN_REQUIRED"),
            ("multiple pin", "mw.900.1@1.2.3@x", response, evidence, None, "HOLD_PIN_REQUIRED"),
            ("bad sense index", "mw.900.x@1.2.3", response, evidence, None, "HOLD_BAD_ID"),
            ("zero sense index", "mw.900.0@1.2.3", response, evidence, None, "HOLD_BAD_ID"),
            ("conflicting comparison pin", sid, response, evidence, "9.9.9", "HOLD_CONFLICTING_PIN"),
            ("response version mismatch", sid, R(data_version="9.9.9"), evidence, None, "HOLD_RESPONSE_VERSION"),
            ("wrong canonical sense", sid, RR(sense_id="mw.900.2@1.2.3"), evidence, None, "HOLD_RESPONSE_SENSE"),
            ("wrong homonym L", sid, RR(L="900.1"), evidence, None, "HOLD_RESPONSE_SENSE"),
            ("bool index", sid, RR(sense_n=True), evidence, None, "HOLD_RESPONSE_SENSE"),
            ("duplicate matches", sid, R(results=[row, row]), evidence, None, "HOLD_RESULT_CARDINALITY"),
            ("no matches", sid, R(results=[]), evidence, None, "HOLD_RESULT_CARDINALITY"),
            ("URL only", sid, response, {"url": evidence["url"]}, None, "HOLD_ASSET_UNVERIFIED"),
            ("unverified asset", sid, response, A(verified=False), None, "HOLD_ASSET_UNVERIFIED"),
            ("unknown asset version", sid, response, A(version="9.9.9"), None, "HOLD_ASSET_IDENTITY"),
            ("wrong URL", sid, response, A(url="https://example.invalid"), None, "HOLD_ASSET_IDENTITY"),
            ("archive mutated", sid, response, A(actual_archive_sha256="0" * 64), None, "HOLD_ASSET_DIGEST"),
            ("bad archive digest", sid, response, A(archive_sha256="x", actual_archive_sha256="x"), None, "HOLD_ASSET_DIGEST"),
            ("asset sense absent", sid, response, A(sense_id=None), None, "HOLD_ASSET_SENSE_CONTENT"),
            ("asset contains wrong text", sid, response, A(text_sha256="0" * 64), None, "HOLD_ASSET_SENSE_CONTENT"),
            ("rights unknown", sid, response, A(rights="unknown"), None, "HOLD_RIGHTS"),
            ("dev version", "mw.900.1@1.2.3-dev",
             R(data_version="1.2.3-dev", results=[dict(row, sense_id="mw.900.1@1.2.3-dev")]),
             evidence, None, "HOLD_NOT_RELEASE"),
            ("untyped response", sid, [], evidence, None, "HOLD_RESPONSE_SHAPE"),
            ("blank text", sid, RR(text_raw=" "), evidence, None, "HOLD_RESPONSE_CONTENT"),
            ("invalid Unicode", sid, RR(text_raw="\ud800"), evidence, None, "HOLD_RESPONSE_CONTENT"),
            ("valid Unicode", sid, RR(text_raw="tāpa ताप"),
             A(text_sha256=hashlib.sha256("tāpa ताप".encode("utf-8")).hexdigest()), None,
             "CONTRACT_MATCH_ONLY"),
        ]
        for name, s, r, a, override, expected in cases:
            with self.subTest(name=name):
                self.assertEqual(verify_candidate(s, r, a, override, parse_sense_id=parse_sense_id), expected)
