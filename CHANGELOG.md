# Changelog

All notable changes to the Markets API are recorded here.

## [Unreleased]

## [1.2.0] - 2027-01-02

**Do not deploy it in an Environment that still has Markets tables of ms-markets 6.6 or
earlier.** The migration Job stops there until they are dropped. See
[Adopting ms-markets 6.7.0](docs/deployment.md#adopting-ms-markets-670).

### Changed

- **The API runs [ms-markets 6.7.0](https://github.com/MainSequence-Markets/MainSequenceMarkets/blob/v6.7.0/CHANGELOG.md)**,
  MetaTables 0.1.104 and Main Sequence 9.0.60 (floors `ms-markets>=6.7.0`,
  `mainsequence-metatable>=0.1.103`, `mainsequence>=9.0.58`).
  - Every Markets table has a new name in the schema `mainsequence_markets`, and the
    migration Job creates them from one first revision. `GET /api/v1/settings/` answers
    the new namespace.
  - **Breaking change for clients.** `upsert_many` of `asset`, `currency-spot` and `future`
    answers `upserted` and `failed`, not a list. Upgrade applications together with the API.
  - An asset's type and an index's type must be registered before they are used.
- `POST /api/v1/account/{account_uid}/add-holdings/` and account registration accept an
  empty `positions` list, which records that the account holds nothing at that time.

## [1.1.4] - 2026-12-29

### Changed

- Import collections, discovery, bulk actions and HTTP errors from
  `mainsequence-command-center[fastapi]`. Use MetaTables for table impacts. The Markets
  API owns the tabular frame and delete preflight response models. Existing v1 responses
  and storage remain compatible with ms-markets 6.6.3 and the upcoming HTTP removal.

## [1.1.3] - 2026-12-28

### Changed

- Run [ms-markets 6.6.3](https://github.com/MainSequence-Markets/MainSequenceMarkets/blob/v6.6.3/CHANGELOG.md)
  in the API and migration Job. The release fixes historical event revisions when a portfolio
  adds an asset (MainSequenceMarkets #173) and daily bars with missing optional data
  (MainSequenceMarkets #172). The Markets schema is unchanged. Applications upgrading their
  portfolio engine must follow the upstream one-time ledger rebuild procedure for
  portfolios that have traded.

## [1.1.2] - 2026-12-28

### Changed

- The Markets API is now under the PolyForm Shield License 1.0.0, in place of the Apache
  License 2.0. The OpenAPI document reports it.
- **The API runs MetaTables 0.1.97 and Main Sequence 9.0.54** (floors
  `mainsequence-metatable>=0.1.97`, `mainsequence>=9.0.54`). ms-markets stays at 6.6.1.
  - The migration runs again. Markets' revision 0037 gave the order, order event and trade
    tables another key, and the catalog kept the old one, so MetaTables 0.1.94 to 0.1.96
    refused every migration. The next run corrects the three tables
    (MainSequenceCorp/MetaTables#197); their rows, UIDs and access stay, and there is no new
    revision. Reads of orders and order events work again.
  - The API answers the platform's deployment health check itself.
  - `websockets` is a dependency. The platform now starts the API with uvicorn's websockets
    protocol, and without the package the server does not start.

## [1.1.1] - 2026-12-20

### Changed

- **The API runs ms-markets 6.6.1** (floor `>=6.6.1`), which no longer depends on
  `psycopg2` or `pip`. Nothing here uses `psycopg2`; MetaTables still brings
  `psycopg2-binary`. This project declares `pip>=26.2.2` itself, so the image's
  `requirements.txt` keeps the patched pip. 6.6.1 has no migration, so the schema does
  not change.

### Added

- `.agents/skills/markets_api/public_api/SKILL.md`, the rules for the routes under
  `apps/v1`, moved here from the library.

## [1.1.0] - 2026-12-20

### Changed

- **The API runs ms-markets 6.6.0** (floor `>=6.6.0`). Its migration declares `editor` on
  `mainsequence.markets` for this repository's branch after each run (`BRANCH_ACCESS`), so
  the Job, the API and the calendar re-sync Job keep their role when the platform
  recreates them. 6.6.0 has no migration, so the schema does not change. `uvicorn` now
  comes only from this project's own dependency.

## [1.0.0] - 2026-12-20

### Added

- The Markets API, its migration Job and its calendar re-sync Job move here from the
  ms-markets repository, which is now only the library
  ([ms-markets ADR 0069](https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/0069-the-library-and-the-markets-api-ship-separately/)).
  The routes, the Jobs and the workflow file are unchanged.
- The API has its own version, 1.0.0. The OpenAPI document reports it. `/health` and
  `/api/v1/settings/` report it and, in the new `ms_markets_version` field, the ms-markets
  version the API runs, 6.5.1 from PyPI.
- The OpenAPI document's `externalDocs.url` is this repository.

### Changed

- **The Markets workloads hold their MetaTables role through this repository's branch**
  (ms-markets 6.6.0, MetaTables ADR 0029). From the ms-markets release that declares
  `BRANCH_ACCESS`, the `migrate-markets` Job gives `editor` on `mainsequence.markets` to
  every workload of this branch after each migration. `markets-api` and
  `resync-calendars` hold `editor` through the branch instead of a `data_writer` grant of
  their own. In development and Production an owner grants this branch `editor` once
  before its first rollout ([Deploying](docs/deployment.md#metatables-access-in-each-environment)).
