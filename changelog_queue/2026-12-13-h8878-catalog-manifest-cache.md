# 2026-12-13 — Dataset catalog: manifest read+parse becomes a lazy surface

P3 pilot of the lazy-surfaces programme (epic E037, handoff H8878), executed by
**DeepSeek V4.1 Flash 1017** (`ollama-cloud/deepseek-v4.1-flash:1017`).

`kosha.api.catalog.load_manifest()` re-read and re-parsed the 336 KB
`data/manifest/datasets.json` on **every** `/api/v1/datasets` request. The manifest
is read-only at runtime, so the parsed dict is now cached per process, keyed on
resolved path + `mtime_ns` + size — a rewritten manifest reloads, a missing file
still fails loud.

- Receipt (same box, medians of 20): **3.445 ms → 0.040 ms** per call; p90
  4.414 ms → 0.051 ms.
- Trigger: first catalog request in the process.
- Eager fallback: `KOSHA_CATALOG_NO_CACHE=1` restores the pre-P3 read+parse path.
- Measured by `Uprava/tools/products_lazy_census.py` (P3 census, `kosha.datasets_manifest.parse`).
