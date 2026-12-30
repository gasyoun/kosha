- **The `/w/{slp1}` route now enforces the typed SLP1 key contract at the
  boundary (H6908).** A new `slp1_path_key()` validate-and-normalise helper
  admits only keys inside the SLP1 alphabet (ASCII letters plus `~` and `|`,
  the two non-letter characters the 323,422-key union spine actually carries);
  a malformed key answers the house 404 page — deliberately not a 400, because
  `/w/` is a browsing surface, and the choice is recorded in the route
  docstring. The 404 body moved into one `_word_page_404()` builder shared by
  the malformed-key and unknown-key branches; `html.escape` stays as the
  second layer. Rendered output for legitimate keys is byte-identical to the
  previous behaviour (127,404 bytes of captured renders compared).
- **Two new CI gates cover the whole served HTML surface.**
  `tests/test_reflection_sweep.py` enumerates every HTML-emitting route and
  drives a script-tag, a double-quote svg-onload and a single-quote
  img-onerror payload through every path and query parameter, asserting no raw
  payload and no unescaped event handler; `tests/test_no_unescaped_html.py`
  is an AST scan of `app/*.py` f-strings containing `<` whose interpolations
  are not provably safe (esc-wrapped, transitively safe dataflow, static
  constants, numeric calls), with a curated file:line allowlist where every
  row carries a written reason and goes stale (fails) when the code moves.
  The gate was proven red on a temporary revert of the 404-branch escape
  (`app/main.py:299: {safe_key}` flagged) and green after restore.
