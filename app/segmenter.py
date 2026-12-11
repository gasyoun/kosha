"""kosha P4 Wave K2a (H181) -- vidyut-cheda segmentation fallback.

The reverse-lookup cascade's stage 3 (app/reverse_lookup.py): when a surface
form misses BOTH the `inflections` and `forms` tables, it is very often a
sandhied / compounded string rather than a single unknown word. This module
wraps vidyut's segmenter (vidyut-cheda, D3-sanctioned per H181 -- MIT-licensed,
the same stack the Wave-E1 paradigm engine will use) to split such a string
into padas so each segment can be re-resolved through stages 1-2.

Reuse-first discipline (RISKS.md R12): vidyut runs as a LOCAL library over
VENDORED data -- neither the build nor a query ever calls a live third-party
service. The linguistic data is vendored once (a one-time `vidyut.download_data`
into `data/vidyut/`, gitignored like the other regenerable data assets) and
pointed at by KOSHA_VIDYUT_DATA. If the data is absent (a dev machine that
hasn't vendored it), segmentation degrades gracefully: `available()` is False
and the cascade reports stage 3 as unavailable instead of crashing -- exactly
how `inflections`/`forms` behave when their sibling feeds are absent.

The Chedaka is loaded lazily and memoized: the ~model load cost is paid once,
on the first form that actually falls through to segmentation, not at import.

Multi-hypothesis mode (ADR 0001 decision 2): `segment_hypotheses()` returns up
to K ranked splits for an ambiguous form. Sources in priority order:
  1. vidyut-cheda (when vendored data is present);
  2. a LOCAL Heritage lexicon -- the caller passes an `is_form` predicate over
     the local DB (inflections/forms, Heritage rows included only when the
     caller opted into Heritage);
  3. an OPT-IN UoHyd Heritage HTTP call, used only when the caller asked for
     Heritage AND KOSHA_HERITAGE_HTTP=1 AND KOSHA_HERITAGE_URL is set. Off by
     default, so an ordinary query never touches the network (R12).
Any failure in the HTTP lane is a miss, never an error: segmentation must
never crash a lookup.
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

_DEFAULT_DATA = Path(__file__).resolve().parent.parent / "data" / "vidyut"

# DP guards: a split search is O(n * max_segment_len) lexicon probes.
MAX_SPLIT_INPUT = 60
MAX_SEGMENT_LEN = 30
MAX_SPLIT_SEGMENTS = 8
DEFAULT_K = 3

# UoHyd Heritage HTTP fallback -- strictly opt-in (ADR 0001; RISKS.md R12).
HERITAGE_HTTP_ENV = "KOSHA_HERITAGE_HTTP"
HERITAGE_URL_ENV = "KOSHA_HERITAGE_URL"
HERITAGE_HTTP_TIMEOUT = 5.0


# _chedaka: None = not yet attempted; False = attempted and unavailable;
# else a live Chedaka instance.
_chedaka = None


def _data_dir() -> Path:
    return Path(os.getenv("KOSHA_VIDYUT_DATA", str(_DEFAULT_DATA)))


def _load():
    global _chedaka
    if _chedaka is not None:
        return _chedaka
    data = _data_dir()
    # cheda needs cheda/model.msgpack + kosha/ + sandhi/ under the data root.
    if not (data / "cheda" / "model.msgpack").exists():
        _chedaka = False
        return _chedaka
    try:
        from vidyut.cheda import Chedaka
        _chedaka = Chedaka(str(data))
    except Exception as e:  # noqa: BLE001 -- any load failure => unavailable, never crash a query
        print(f"[K2a] vidyut-cheda unavailable ({e!r}); segmentation fallback disabled.")
        _chedaka = False
    return _chedaka


def available() -> bool:
    return bool(_load())


def segment(slp1_text: str):
    """Split an SLP1 string into padas via vidyut-cheda.

    Returns a list of {"text": <segment SLP1>, "lemma": <SLP1 lemma or None>}.
    A single-token result (no split) or an unavailable segmenter yields a list
    that the caller can detect (empty when unavailable). Never raises.
    """
    ch = _load()
    if not ch:
        return []
    try:
        tokens = ch.run(slp1_text)
    except Exception:  # noqa: BLE001 -- a segmentation failure is a miss, not an error
        return []
    return [{"text": t.text, "lemma": t.lemma} for t in tokens]


def _dp_splits(text: str, is_form, k: int = DEFAULT_K):
    """Rank up to k fully-attested splits of `text` into known substrings.

    `is_form(sub)` says whether a substring is a known form (the caller owns
    the lexicon). Ranking is deterministic: fewest segments first (two real
    words beat five), then longest first segment, then lexicographic.
    """
    n = len(text)
    if not text or n > MAX_SPLIT_INPUT:
        return []
    memo: dict[str, bool] = {}

    def known(sub: str) -> bool:
        if sub not in memo:
            memo[sub] = bool(is_form(sub))
        return memo[sub]

    best: list[list[tuple[int, tuple[str, ...]]]] = [[] for _ in range(n + 1)]
    best[0] = [(0, ())]
    for i in range(n):
        if not best[i]:
            continue
        for j in range(i + 1, min(n, i + MAX_SEGMENT_LEN) + 1):
            sub = text[i:j]
            if not known(sub):
                continue
            for nseg, segs in best[i]:
                if nseg >= MAX_SPLIT_SEGMENTS:
                    continue
                cand = (nseg + 1, segs + (sub,))
                bucket = best[j]
                if cand not in bucket:
                    bucket.append(cand)
                    bucket.sort(key=lambda c: (c[0], tuple(-len(s) for s in c[1]), c[1]))
                    del bucket[k:]
    return [list(segs) for _, segs in best[n][:k]]


def heritage_http_enabled() -> bool:
    """True only when the operator opted in: KOSHA_HERITAGE_HTTP=1 + a URL."""
    return os.getenv(HERITAGE_HTTP_ENV) == "1" and bool(os.getenv(HERITAGE_URL_ENV))


def heritage_http_split(slp1_text: str, k: int = DEFAULT_K, timeout: float = HERITAGE_HTTP_TIMEOUT):
    """Query the operator-configured UoHyd Heritage endpoint -- OPT-IN ONLY.

    Contract: POST `text=<SLP1>&input=slp1`; the response is either JSON
    ({"segments": [...]} or {"splits": [[...], ...]}, or the same as a bare
    list / list of lists) or one segment per line of plain text. A response is
    accepted only when its segments concatenate back to the input. Any
    failure is a miss -- this function never raises and never blocks a lookup.
    """
    if not heritage_http_enabled():
        return []
    url = os.environ[HERITAGE_URL_ENV]
    data = urllib.parse.urlencode({"text": slp1_text, "input": "slp1"}).encode()
    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 -- operator-configured, opt-in
            raw = r.read(65536).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001 -- the fallback is a miss, never an error
        return []

    payload = None
    try:
        payload = json.loads(raw)
    except ValueError:
        pass
    if payload is None:
        splits = [[ln.strip() for ln in raw.splitlines() if ln.strip()]]
    else:
        if isinstance(payload, dict):
            payload = payload.get("splits") or payload.get("segments") or []
        if payload and isinstance(payload[0], (list, tuple)):
            splits = [list(s) for s in payload]
        else:
            splits = [list(payload)] if payload else []
    out = []
    for split in splits:
        texts = [str(s.get("text", "")) if isinstance(s, dict) else str(s) for s in split]
        if len(texts) > 1 and "".join(texts) == slp1_text and texts not in out:
            out.append(texts)
    return out[:k]


def segment_hypotheses(slp1_text: str, k: int = DEFAULT_K, is_form=None,
                       heritage_http: bool = False):
    """Up to k ranked split hypotheses for an ambiguous sandhied/compounded form.

    Each hypothesis is {"source", "rank", "segments": [{"text", "lemma"}]},
    sources in priority order: "vidyut", "heritage_local", "heritage_http".
    `is_form` is the local Heritage/lexicon predicate (Heritage rows included
    by the caller only when it opted into Heritage); `heritage_http` admits the
    opt-in UoHyd HTTP lane on top (still env-gated inside). Never raises.
    """
    out: list[dict] = []
    seen: set[tuple[str, ...]] = set()

    def add(source: str, texts: list[str], lemma: str | None = None) -> None:
        key = tuple(texts)
        if len(key) < 2 or key in seen or len(out) >= k:
            return
        seen.add(key)
        segs = [{"text": t, "lemma": lemma if i == 0 else None} for i, t in enumerate(texts)]
        out.append({"source": source, "rank": len(out), "segments": segs})

    vidyut_segs = segment(slp1_text)
    if len(vidyut_segs) > 1:
        seen.add(tuple(s["text"] for s in vidyut_segs))
        out.append({"source": "vidyut", "rank": 0, "segments": vidyut_segs})
    if is_form:
        for texts in _dp_splits(slp1_text, is_form, k):
            add("heritage_local", texts)
    if heritage_http and len(out) < k:
        for texts in heritage_http_split(slp1_text, k - len(out)):
            add("heritage_http", texts)
    return out
