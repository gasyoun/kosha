"""Reflection sweep over the served HTML surface (H6908).

Enumerates every HTML-emitting route of app.main (response_class
HTMLResponse) and drives a script-tag payload, a double-quote svg-onload
payload and a single-quote img-onerror payload through every path and query
parameter, asserting the response body never contains a raw payload tag and
that an HTML 404 always echoes its key escaped. A new HTML-emitting route is
picked up automatically; a new unescaped interpolation fails here instead of
shipping. The fixture build (scripts/build_db.py --profile fixture) is the
data tier; payloads are attacker-shaped garbage, so every case lands on the
house 404 — exactly the branch BH-K1 escaped.
"""

from __future__ import annotations

import inspect
import re
import urllib.parse

import pytest

#: The three H6908 payload families plus a single-segment script tag (the
#: full tag with a closing slash cannot survive as one path segment — the
#: router 404s it first — so the open tag variant is what reaches the route).
PAYLOADS = [
    "<script>alert(1)</script>",
    "<script>alert(1)",
    '<svg onload="alert(1)">',
    "<img src=x onerror='alert(1)'>",
]
PAYLOAD_IDS = ["script-tag", "script-tag-open", "svg-onload-dq", "img-onerror-sq"]

#: Raw tag openers that must never appear unescaped in any swept body.
RAW_TAG_MARKERS = ("<script", "<svg", "<img")

#: H6908 floor: the sweep must never silently lose the word-page route.
ROUTE_FLOOR = {"/w/{slp1}"}


def _html_routes():
    from fastapi.responses import HTMLResponse

    from app.main import app

    routes = [r for r in app.routes if getattr(r, "response_class", None) is HTMLResponse]
    assert routes, "no HTML-emitting routes discovered — the enumeration rotted"
    return routes


def _path_params(route) -> list[str]:
    return re.findall(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", route.path_format)


def _query_params(route) -> list[str]:
    """Plain query parameters of the endpoint (Request/Response/Depends skipped)."""
    from fastapi import Request, Response

    skip_types = (Request, Response)
    out: list[str] = []
    for name, param in inspect.signature(route.endpoint).parameters.items():
        if param.name in _path_params(route):
            continue
        if param.annotation in skip_types or param.kind in (
            inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD,
        ):
            continue
        # fastapi Depends/Security instances (params module) inject, not query
        if type(param.default).__module__ == "fastapi.params":
            continue
        if param.annotation is inspect.Parameter.empty and param.default is inspect.Parameter.empty:
            continue
        out.append(name)
    return out


def _assert_clean(resp, ctx: str) -> None:
    assert resp.status_code < 500, f"{ctx}: server error {resp.status_code}"
    low = resp.text.lower()
    for marker in RAW_TAG_MARKERS:
        assert marker not in low, f"{ctx}: raw {marker!r} tag leaked into the body"
    ctype = resp.headers.get("content-type", "")
    if resp.status_code == 404 and "text/html" in ctype:
        assert "&lt;" in resp.text, f"{ctx}: HTML 404 echoes its key without escaping"


@pytest.mark.parametrize("payload", PAYLOADS, ids=PAYLOAD_IDS)
def test_reflection_sweep(fixture_client, payload):
    """Every HTML route × every path/query parameter × payload stays inert."""
    routes = _html_routes()
    found = {r.path_format for r in routes}
    assert ROUTE_FLOOR <= found, f"HTML route enumeration lost: {ROUTE_FLOOR - found}"
    cases: list[tuple[str, object, str]] = []
    for route in routes:
        cases.extend(("path", route, p) for p in _path_params(route))
        cases.extend(("query", route, p) for p in _query_params(route))
    assert cases, "no path/query parameters discovered on HTML routes"
    for kind, route, param in cases:
        if kind == "path":
            url = route.path_format.replace(
                "{" + param + "}", urllib.parse.quote(payload, safe="")
            )
            resp = fixture_client.get(url)
        else:
            # fill path placeholders with a benign fixture key so the request
            # reaches the route; the payload rides the query string alone
            url = _path_params(route) and re.sub(
                r"\{[^}]+\}", "ka", route.path_format
            )
            resp = fixture_client.get(url, params={param: payload})
        ctx = f"{route.path_format} {kind}={param!r} payload={payload!r}"
        print(f"[sweep] {ctx} -> {resp.status_code} {resp.headers.get('content-type')}")
        _assert_clean(resp, ctx)


def test_own_data_canary_script_key_404_escaped(fixture_client):
    """H6908 own-data canary: an HTML-shaped key gets the house 404 with the
    payload escaped in the body — never a raw echo (BH-K1 branch)."""
    r = fixture_client.get("/w/" + urllib.parse.quote("<script>alert(1)", safe=""))
    assert r.status_code == 404
    assert "text/html" in r.headers["content-type"]
    assert "&lt;script&gt;alert(1)" in r.text
    assert "<script" not in r.text.lower()

    # The closing-tag form carries a slash: it can never survive as one path
    # segment, so the router answers its static JSON not-found. Nothing may
    # echo the payload there either.
    r2 = fixture_client.get(
        "/w/" + urllib.parse.quote("<script>alert(1)</script>", safe="")
    )
    assert r2.status_code == 404
    assert "<script" not in r2.text.lower()


def test_malformed_key_same_house_404_as_unknown_key(fixture_client):
    """A malformed key renders the identical house 404 page shape as an
    unknown key (browsing surface: 404, deliberately not 400 — route
    docstring contract)."""
    import html as html_mod

    r_known = fixture_client.get("/w/zzzznotakey")
    r_bad = fixture_client.get("/w/" + urllib.parse.quote("<img src=x onerror='alert(1)'>", safe=""))
    assert r_known.status_code == r_bad.status_code == 404
    assert r_bad.headers["content-type"] == r_known.headers["content-type"]
    assert "&lt;img src=x onerror=&#x27;alert(1)&#x27;&gt;" in r_bad.text
    # the echo is html.escape'd the same way both branches escape it
    assert html_mod.escape("zzzznotakey", quote=True) in r_known.text
