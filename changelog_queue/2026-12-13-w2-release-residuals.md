# 2026-12-13 — W2 release residuals: the two blocking data statements + the frozen-manifest release gate

Executes the named W2 residuals of the sole live roadmap
([docs/ROADMAP_KOSHA_2026_2027.md](https://github.com/gasyoun/kosha/blob/main/docs/ROADMAP_KOSHA_2026_2027.md),
H3788 §5), by **SubQ Savant 1.4 Free** (`subq-savant-1.4-free`, opencode-go).

1. **The `data-v0.6.0` blocker is cleared.**
   `pwg-sense-attestation-window` and `kosha-mastery-schedule` carried neither
   `release_asset` nor `data_statement`. Both rows are now filled
   (`pwg_sense_attestation_window.jsonl`, `combined_schedule.json`) and each has
   an authored data statement:
   [pwg-sense-attestation-window.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/pwg-sense-attestation-window.meta.md)
   (53,003 rows, counts re-derived from the live JSONL) and
   [kosha-mastery-schedule.meta.md](https://github.com/gasyoun/kosha/blob/main/docs/data-statements/kosha-mastery-schedule.meta.md)
   (35,517 rows, family counts re-counted). The cut itself still needs the
   release PR.
2. **A data release can no longer ship a stale frozen manifest.**
   `scripts/freeze_release_manifest.py` gains a fail-closed `gate` subcommand
   (GO/NO-GO): it requires `data/manifest/frozen/<tag>.datasets.json` to exist,
   to name that tag, to match a fresh freeze of the manifest, and every released
   public row to carry `release_asset` + `data_statement`. The comparison is the
   existing `check` logic, now shared (`compare_frozen`). Wired twice:
   - `.github/workflows/data-release-gate.yml` runs it on every `data-v*` tag
     push, so the checkout IS the release commit (post-release manifest edits
     make older frozen files drift by design — tag time is the only meaningful
     moment);
   - the release ritual in `docs/PIPELINE_OPERATOR_RUNBOOK.md` §5 runs it before
     the tag is created.

   Live evidence on this commit: `gate --tag data-v0.3.0` = GO (exit 0);
   `data-v0.5.0` = NO-GO (exit 1, `dcs-cdsl-xref` rows 15,902 → 98,606);
   `data-v0.6.0` = NO-GO (missing frozen file, no row carries the tag yet).
4 new tests in `tests/test_freeze_release_manifest.py` (9 pass).
