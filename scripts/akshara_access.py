"""Fail-closed transport for the authorized Akshara client.

This does not grant access or amend robots.txt. Keep network jobs off until
the site owner supplies a working, authorized method and robots allow it.
"""
from __future__ import annotations

import os
import re
import threading
import time
from typing import NoReturn
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

ORIGIN = "https://akshara.ru"
UA = "kosha-research-bot/0.2 (lexical catalog validation; contact: hello@samskrtam.ru)"
CONSENT_FLAG = "AKSHARA_OWNER_AUTHORIZED"
HALT_HTTP = {401, 403, 407, 429, 451}
MAX_BODY = 32 * 1024 * 1024
_LOCK = threading.Lock()
_LAST_REQUEST = 0.0
_REP: tuple[RobotFileParser, list[re.Pattern], float] | None = None
_STOP: tuple[str, int] | None = None


class AccessStopped(RuntimeError):
    def __init__(self, message: str, http: int = 0):
        super().__init__(message)
        self.http = http


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = build_opener(_NoRedirect())


def require_owner_authorization() -> None:
    if os.environ.get(CONSENT_FLAG) != "1":
        raise AccessStopped("Network disabled: use only an existing approved archive, "
                            "or obtain a working export route from the site owner.")


def _halt(message: str, status: int = 0) -> NoReturn:
    global _STOP
    _STOP = message, status
    raise AccessStopped(message, status)


def _open(url: str, delay: float, expected: tuple[str, ...], cap: int, ua: str) -> bytes:
    global _LAST_REQUEST
    time.sleep(max(0, _LAST_REQUEST + delay - time.monotonic()))
    req = Request(url, headers={"User-Agent": ua, "Accept-Language": "ru"})
    try:
        with _OPENER.open(req, timeout=20) as resp:
            if resp.status != 200 or resp.headers.get_content_type() not in expected:
                _halt("Unexpected response from site; stopped", resp.status)
            body = resp.read(cap + 1)
            if len(body) > cap or not body:
                _halt("Unexpected response size; stopped")
            if _is_block(body, resp.headers.get("CF-Mitigated")):
                _halt("Access interstitial, consent restriction or challenge; stopped",
                      resp.status)
            return body
    except HTTPError as exc:
        if (exc.code in HALT_HTTP or url.endswith("/robots.txt")
                or 300 <= exc.code < 400 or exc.code == 503):
            _halt(f"Server refused request (HTTP {exc.code}); stopped without retry", exc.code)
        raise
    except (URLError, TimeoutError):
        _halt("Site or robots response unavailable; stopped without retry")
    finally:
        _LAST_REQUEST = time.monotonic()


def _is_block(body: bytes, mitigation: str | None) -> bool:
    page = body[:65536].decode("utf-8", "replace").casefold()
    return mitigation == "challenge" or any(s in page for s in (
        "<title>just a moment", "<title>access denied", "<title>sign in",
        "cf-chl-", "captcha-delivery.com", "automated collection of this site",
        "автоматический сбор данных с сайта"
    ))


def _rules(ua: str) -> tuple[RobotFileParser, list[re.Pattern], float]:
    global _REP
    if _REP is None:
        body = _open(ORIGIN + "/robots.txt", 2, ("text/plain",), 512000, ua)
        try:
            lines = body.decode("utf-8-sig").splitlines()
        except UnicodeDecodeError:
            _halt("robots.txt is not valid UTF-8; stopped")
        if not any(re.match(r"^\s*user-agent\s*:", l, re.I) for l in lines):
            _halt("robots.txt rules could not be verified; stopped")
        robot = RobotFileParser()
        robot.parse(lines)
        # Conservative extra check: Python's robotparser omits REP wildcard
        # support. Honor a matching wildcard Disallow even if an Allow or UA
        # group elsewhere would have narrowed it.
        wildcards = []
        for line in lines:
            key, _, value = line.split("#", 1)[0].partition(":")
            value = value.strip()
            if key.strip().lower() != "disallow" or not value or ("*" not in value and not value.endswith("$")):
                continue
            end = value.endswith("$")
            expr = re.escape(value[:-1] if end else value).replace(r"\*", ".*")
            wildcards.append(re.compile("^" + expr + ("$" if end else "")))
        delay = max(2.0, robot.crawl_delay(ua) or 0)
        rate = robot.request_rate(ua)
        if rate and rate.requests:
            delay = max(delay, rate.seconds / rate.requests)
        _REP = robot, wildcards, delay
    return _REP


def fetch_allowed(url: str, expected: tuple[str, ...], ua: str = UA) -> bytes:
    require_owner_authorization()
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "akshara.ru" or parts.fragment:
        raise AccessStopped("URL is outside the authorized site")
    with _LOCK:
        if _STOP:
            raise AccessStopped(*_STOP)
        robot, wildcards, delay = _rules(ua)
        target = parts.path + ("?" + parts.query if parts.query else "")
        if not robot.can_fetch(ua, url) or any(rule.search(target) or rule.search(unquote(target))
                                               for rule in wildcards):
            _halt("Current robots.txt forbids this URL; stopped")
        return _open(url, delay, expected, MAX_BODY, ua)
