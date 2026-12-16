"""Offline regression checks for the Akshara archive parser and access fence."""
from __future__ import annotations

import hashlib
from http.client import HTTPMessage
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import akshara_access as access
from akshara_full_parse import parse_record
from akshara_pilot_parse import extract_card


def _check_attribute_order_multiple_panels_and_case():
    html = ("<body data-q-slp1='Kr'>"
            "<ARTICLE data-dict='mw' class='dict-entry padded'><p>one &amp; "
            "&#x41;</p></ARTICLE><!-- ignored -->"
            "<article class='dict-entry' data-dict='mw'><article>two</article></article>"
            "<article class='dict-entry' data-dict='ap90'>three</article>")
    assert extract_card(html) == ({"mw": "<p>one &amp; &#x41;</p>\n<article>two</article>",
                                  "ap90": "three"}, "Kr")


def _check_inert_markup_and_uncertain_head():
    html = ("<body data-q-slp1='a'><template><article data-dict='mw'"
            " class='dict-entry'>discard</article></template>"
            "<article data-dict='mw' class='dict-entry'><style>h1{}</style>"
            "<noscript>ignore</noscript><script>nothing()</script>real</article>"
            "<div data-q-slp1='A'></div>")
    assert extract_card(html) == ({"mw": "real"}, "")


def _check_truncated_or_unknown_does_not_assert_empty_dictionary():
    html = "<body data-q-slp1='a'><article data-dict='mw' class='dict-entry'>incomplete"
    assert parse_record(html.encode(), {"slp1": "a"}, "all") == (
        None, "no_recognized_panels")
    assert parse_record(b"<html><p>Maintenance</p></html>", {"slp1": "a"}, "all")[1] == \
        "no_recognized_panels"


def _check_checks_identity_requested_panel_sha_and_provenance():
    body = b"<body data-q-slp1='a'><article data-dict='mw' class='dict-entry'>x</article>"
    sha = hashlib.sha256(body).hexdigest()
    rec = {"slp1": "a", "sha256": sha, "url": "https://example.test/archive", "ts": "2026-01-01"}
    row, status = parse_record(body, rec, "all")
    assert status == "ok" and row["provenance"]["raw_sha256"] == sha
    assert row["provenance"]["manifest_match"] is True
    assert row["provenance"]["fetched_at"] == rec["ts"]
    assert parse_record(body, {**rec, "slp1": "A"}, "all")[1] == "wrong_served_head"
    assert parse_record(body, {**rec, "slp1": "a|mw_ru"}, "ru")[1] == \
        "missing_requested_dictionary"
    assert parse_record(body + b" ", rec, "all")[1] == "sha256_mismatch"


def _cli_replay_keeps_archive_and_resumes(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    body = b"<body data-q-slp1='a'><article class='dict-entry' data-dict='mw'>x</article>"
    a = raw / "a.html"
    a.write_bytes(body)
    log = tmp_path / "log.jsonl"
    log.write_text(json.dumps({"slp1":"a", "http":200, "sha256":hashlib.sha256(body).hexdigest()})
                   + "\n" + json.dumps({"slp1":"b", "http":200}) + "\n", encoding="utf-8")
    out = tmp_path / "new.jsonl"
    cmd = [sys.executable, "-B", str(SCRIPTS / "akshara_full_parse.py"),
           "--raw-dir", str(raw), "--log", str(log), "--out", str(out)]
    first = subprocess.run(cmd, capture_output=True, text=True, check=False)
    second = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert first.returncode == second.returncode == 1
    assert json.loads(first.stdout)["newly_parsed"] == 1
    assert json.loads(second.stdout)["newly_parsed"] == 0
    assert json.loads(second.stdout)["pending"] == {"raw_not_available":1}
    assert a.read_bytes() == body and len(out.read_text().splitlines()) == 1


def _response(body=b"User-agent: *\nDisallow: /kosha/card\n", kind="text/plain"):
    from io import BytesIO
    rsp = BytesIO(body)
    rsp.status = 200
    rsp.headers = HTTPMessage()
    rsp.headers["Content-Type"] = kind
    return rsp



CARD = "https://akshara.ru/kosha?q=sample&dict=all&script=slp1"


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        super().setUp()
        for fixture in (
            patch.object(access, "_STOP", None),
            patch.object(access, "_REP", None),
            patch.object(access, "_LAST_REQUEST", 0.0),
            patch.object(access.time, "sleep", lambda _s: None),
            patch.dict(os.environ, {access.CONSENT_FLAG: ""}),
        ):
            fixture.start()
            self.addCleanup(fixture.stop)

    def authorize_synthetic(self):
        os.environ[access.CONSENT_FLAG] = "1"

    def test_attributes_and_entities(self):
        _check_attribute_order_multiple_panels_and_case()

    def test_inert_and_missing_metadata(self):
        _check_inert_markup_and_uncertain_head()

    def test_unknown_never_caches(self):
        _check_truncated_or_unknown_does_not_assert_empty_dictionary()

    def test_bind_identity(self):
        _check_checks_identity_requested_panel_sha_and_provenance()

    def test_cli(self):
        with tempfile.TemporaryDirectory() as path:
            _cli_replay_keeps_archive_and_resumes(Path(path))

    def test_no_consent(self):
        with patch.object(access._OPENER, "open") as connection:
            with self.assertRaisesRegex(access.AccessStopped, "Network disabled"):
                access.fetch_allowed(CARD, ("text/html",))
        connection.assert_not_called()

    def test_robots_wildcard(self):
        self.authorize_synthetic()
        with patch.object(access._OPENER, "open", return_value=_response(
                b"User-agent: *\nDisallow: /kosha?*dict=all*")) as req:
            with self.assertRaisesRegex(access.AccessStopped, "robots.txt forbids"):
                access.fetch_allowed(CARD, ("text/html",))
        assert [c.args[0].full_url for c in req.call_args_list] == [access.ORIGIN + "/robots.txt"]

    def test_denials_are_not_retried(self):
        self.authorize_synthetic()
        for status in (401, 403, 429):
            with self.subTest(status=status), patch.object(access, "_STOP", None), \
                    patch.object(access, "_REP", None):
                failure = HTTPError(CARD, status, "refused", HTTPMessage(), None)
                with patch.object(access._OPENER, "open", side_effect=[_response(), failure]) as req:
                    for _ in range(2):
                        with self.assertRaises(access.AccessStopped) as exc:
                            access.fetch_allowed(CARD, ("text/html",))
                        assert exc.exception.http == status
                assert req.call_count == 2   # robots and first card request only

    def test_robots_403_no_cards(self):
        self.authorize_synthetic()
        failure = HTTPError(access.ORIGIN + "/robots.txt", 403, "refused", HTTPMessage(), None)
        with patch.object(access._OPENER, "open", side_effect=failure) as req:
            with self.assertRaisesRegex(access.AccessStopped, "HTTP 403"):
                access.fetch_allowed(CARD, ("text/html",))
        assert req.call_count == 1

    def test_challenge_like_200(self):
        self.authorize_synthetic()
        with patch.object(access._OPENER, "open", side_effect=[
            _response(), _response(b"<title>Just a moment</title>", "text/html")
        ]) as req:
            with self.assertRaisesRegex(access.AccessStopped, "interstitial"):
                access.fetch_allowed(CARD, ("text/html",))
        assert req.call_count == 2


if __name__ == "__main__":
    unittest.main()
