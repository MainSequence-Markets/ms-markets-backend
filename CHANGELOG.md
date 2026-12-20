# Changelog

All notable changes to the Markets API are recorded here.

## [Unreleased]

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
