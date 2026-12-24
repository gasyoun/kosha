# Dataset + surface manifests — machine-readable kosha indices

_Created: 06-07-2026 · Last updated: 18-10-2026_

## Datasets

**Scope (F7, 26-08-2026):** `datasets.json` is the machine-readable manifest of
**published, fetchable** datasets — the release/download side. It stays deliberately
separate from
[Veche/DATA_LAYERS_CENSUS.md](https://github.com/gasyoun/Veche/blob/main/DATA_LAYERS_CENSUS.md),
the human survey of large on-disk data across the org, including unregistered and
unpublishable assets that never reach this manifest.

[`datasets.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/datasets.json)
is the ONE machine-readable list of canonical derived Sanskrit datasets across the ~85
sibling repos, in three tiers: **public** (downloadable from
[GitHub Releases `data-v*`](https://github.com/gasyoun/kosha/releases), later
`samskrtam.ru/kosha/data/`), **restricted** (rights-encumbered or local-only assets
that exist but are not published), and **intermediate** (raw/working data that feeds
another registered dataset — not standalone-citable, not rights-gated, just not a
finished asset in its own right; excluded from the rendered public directory page).

Rules, architecture, and phase plan:
[`DATA_HUB_ROADMAP.md`](https://github.com/gasyoun/kosha/blob/main/DATA_HUB_ROADMAP.md).
Human-readable catalogues this file serves the bytes for:
[`REUSE_INDEX.md`](https://github.com/gasyoun/Veche/blob/main/REUSE_INDEX.md) ·
[`FEATURES_INDEX.md`](https://github.com/gasyoun/SanskritLexicography/blob/master/FEATURES_INDEX.md).

**Agent contract (datasets):** before deriving any alignment / frequency / headword /
crosswalk asset, check this manifest. A session that creates or changes a derived
dataset must add/update its row here in the same pass — a deliverable without a
manifest row does not exist for reuse purposes.

**Provenance contract (manifest_version 0.4.0, H6979):** every row carries machine
provenance — `made_by` (`human` | `ai` | `human+ai` | `upstream` | `unknown`),
`model` (an EXACT id or `null`, never a bare family name), `handoff` (`H####` or
`null`), `layer_status` (`active` | `dormant` | `retired`), `provenance_source`
(how the fields were derived) and `built_at`. A layer with no consumer is not an
error, but it must say so: `dormant` rows carry `owner` + `review_after`, and a
builder writing the layer's `<layer>.meta.json` sidecar through
`sanskrit_util.write_sidecar` is REFUSED without a consumer or a dormant
declaration. The lifecycle key is `layer_status`, not `status` — `status` keeps
the older planning vocabulary (`awaiting-consumer` …) that
`scripts/build_dataset_disciplines.py` reads. Spec:
[`docs/LAYER_SIDECAR_SPEC.md`](../../docs/LAYER_SIDECAR_SPEC.md); verify with
`python scripts/backfill_sidecars.py --check` (149/149).

## Generated surfaces (W1B / D15)

[`surfaces.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/surfaces.json)
lists every committed and out-of-band public surface that ships with kosha (API,
SSR, static cards, Pages tools, reading/concordance viewers). Each row declares
id, audience, source datasets, builder, output paths, rights tier, acceptance
command, deploy owner, and rollback method. Validate with:

```text
python scripts/validate_surfaces.py
```

**Agent contract (surfaces):** a session that adds or materially changes a shipping
surface must update this registry in the same pass. Dictionary-payload surfaces must
consume `kosha.api.repository` + `kosha.api.serializer` (no mirrored payload code).

## Deployment bundle recipe (W1D / H2344)

[`deploy_bundle.json`](https://github.com/gasyoun/kosha/blob/main/data/manifest/deploy_bundle.json)
is the machine-readable list of files, env keys, runtime probes, and rollback
steps that make a versioned public-API deploy unit. Assemble and rehearse
locally (never production):

```text
python scripts/assemble_deploy_bundle.py --validate-only
python scripts/assemble_deploy_bundle.py --profile fixture
python scripts/rehearse_deploy.py
```

Human procedure + rollback:
[KOSHA_DEPLOYMENT.md](https://github.com/gasyoun/kosha/blob/main/KOSHA_DEPLOYMENT.md).

## Public catalog API (W2B / P-D6)

Read-only HTTP over the same `datasets.json` (no second registry):

- `GET /api/v1/datasets` — public-tier rows only
- `GET /api/v1/datasets/{id}` — one public row; restricted / intermediate /
  unknown share `dataset_not_found` 404

Implementation: [`src/kosha/api/catalog.py`](https://github.com/gasyoun/kosha/blob/main/src/kosha/api/catalog.py).
Surface registry id: `api-v1-datasets`.

Public-tier data license: stated in each row; see [LICENSE-DATA.md](https://github.com/gasyoun/kosha/blob/main/LICENSE-DATA.md).

_Dr. Mārcis Gasūns_
