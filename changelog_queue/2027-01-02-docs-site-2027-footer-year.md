- **Regenerated `docs-site/` HTML pages for the 2027 calendar-year rollover.**
  `ZettelkastenWiki@081865666da` renders `<footer>© {datetime.now(timezone.utc).year} ...`
  dynamically at build time, so after 2027-01-01 UTC `tests/test_docs_site.py::test_committed_output_is_current`
  failed in CI against committed `© 2026` footers. Rebuilt `docs-site/` against the pinned
  `ZettelkastenWiki@081865666da` commit (7 HTML files, `© 2026` -> `© 2027` footer year only; no wiki
  or code changes).
