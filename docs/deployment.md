# Deploying the Markets API

This repository is the Markets Main Sequence project. Its workflow file builds one image
from `requirements.txt`, runs the `migrate-markets` Job, and deploys the API. ms-markets
comes from PyPI at the version `requirements.txt` pins, and the Job applies that
version's migrations ([ms-markets ADR 0069](https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/0069-the-library-and-the-markets-api-ship-separately/)).

## Adopting an ms-markets release

1. Release ms-markets first.
2. Here, raise the `ms-markets` floor in `pyproject.toml` if the API needs the new
   release, then run `uv lock --upgrade-package ms-markets` and
   `uv export --locked --no-dev --no-hashes -o requirements.txt`.
3. Run the tests, declare the next API version in `pyproject.toml`, and add it to
   `CHANGELOG.md`.
4. Push `development`. Its rollout migrates that Environment to the new release.

Applications that install ms-markets upgrade to a release only once the API runs it:
their table classes must match the schema the Job applied.

## Rollout

`.mainsequence/workflows/ms-markets-api.yaml` sets `automatic_deployment: true`
with `tag_regex: null`, so every push to a branch that has a platform release
rebuilds the image, runs the `migrate-markets` Job and redeploys the API. Pushes to
`main` happen only through release merges, so the `main` deployment follows
stable releases.

### Legacy 0017 compatibility

Release 2.2.7 bridges populated PostgreSQL databases at `0017` to `0020` in
place. `0018` and `0019` remain unchanged, and development at either revision
also reaches `0020`. Never reset, downgrade, or stamp a production database to
recover from the retired-history error. See
[the migration guide](https://mainsequence-markets.github.io/MainSequenceMarkets/knowledge/msm/migrations/) and
[ADR 0046](https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/0046-legacy-0017-schema-bridge).

In the ms-markets repository, run the original-history regression against an empty
disposable PostgreSQL database on localhost:

```bash
MS_MARKETS_LEGACY_TEST_POSTGRES_URL=postgresql+psycopg2://localhost/markets_migration_test \
  uv run --frozen --all-extras pytest -q tests/msm_migrations/test_legacy_schema_migration.py
```

Confirm the development migration succeeds and its API remains healthy before
merging into `main`. After the Production workflow, verify the Job's preserved
row counts/checksums and successful catalog finalization, the active API revision,
and delegated requests from both static sites to their own environment APIs.
A failed guard blocks rollout; investigate the drift or overlong values instead
of bypassing the check. The bridge's new revisions are forward-only.


Legacy TimescaleDB finalization also requires the shared **MetaTables API
0.1.34** ownership-before-conversion repair. On TimescaleDB 2.10.2, converting
a populated ordinary table and then reassigning it fails when the API login
lacks `CREATE` on `_timescaledb_internal`. The API now transfers the ordinary
table first, then converts it with `migrate_data`, in one transaction. This
requires no new grant or application revision. If `0020` committed but
finalization failed, deploy the repaired shared API and rerun the hosted Job at
head; keep all existing application data and applied revisions. An already
current development hypertable keeps its owner and rows. This is a server
requirement; the Markets migration client requirement is separate (currently 0.1.74).

FastAPI startup also uses `api_endpoint_scope(discovery_timeout=300)` for its
canonical and pricing runtime attachments. Discovery during shared-API wake or
rollout previously exhausted the ordinary 30-second budget. Attachment errors
still fail startup; the scope ends before normal request serving.

Startup retries the gateway’s explicit `503 authentication_unavailable` response
and temporary MetaTables deployment unavailability within one 300-second budget.
Each attempt performs read-only attachment with a fresh endpoint scope. Authentication
`401`, permission `403`, schema errors, and other server failures propagate immediately;
persistent temporary failures also stop startup. Normal requests do not use this retry.

### Upgrading the migration client

`pyproject.toml` states the `mainsequence` and `mainsequence-metatable` ranges, and
`uv.lock` and `requirements.txt` pin the versions the image runs. Move the SDK and the
client together: MetaTables clients before 0.1.51 fail on SDK 9.0.30, and 0.1.60
and later require SDK 9.0.31 or later. The SDK floor also excludes 9.0.25 and 9.0.26,
which raise on the request identity's Teams. After changing the dependency, run
`mainsequence code-repository sync --path .` and run the tests. Keep the
provider identity, version table, and applied revisions unchanged.

The candidate image uses the shared `upgrade_application()` runner and batched
inspections. The Job explicitly wraps the runner in
`api_endpoint_scope(discovery_timeout=300)` for a waking MetaTables API; ordinary
client discovery defaults to 30 seconds. Check that the Environment's MetaTables
deployment is ready before restarting a workflow that failed during discovery.
The updated runner also sends changed, non-empty authored table and column
metadata during finalization, even without a new Alembic revision. That payload
requires the matching MetaTables API; the updated API also fixes SQLite
multi-batch downgrade finalization. From client 0.1.74 it also sends a time-index
table's cadence when the model's differs from the catalog's, and an API before 0.1.74
refuses that with `422` after the revisions were applied: check the Environment's API
version first when a release changes a `__cadence__`. The Job enables INFO phase
timings and must run even when Alembic is already at head: catalog reconciliation is
not optional. The workflow remains image → migration Job → API deployment, all from the
same candidate image.

Deploy the shared MetaTables API as well to receive its server-side inspection,
unchanged-contract, and startup improvements. A client-only upgrade cannot
change an older deployed API. Verify image preparation, successful migration
finalization, and API rollout separately; a push or an `already current` Alembic
revision alone is not proof of deployment success. See
[Migration diagnostics](https://mainsequence-markets.github.io/MainSequenceMarkets/knowledge/msm/migrations/#migration-diagnostics-and-repeated-runs).

### Calendar re-sync Job

A stored calendar holds what `pandas-market-calendars` knew when it was written
([ADR 0055](https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/0055-calendars-as-rules-and-exceptions)). A release that upgrades
the library does not change any stored calendar: no step of the workflow runs
`resync-calendars`, it has no schedule, and the Markets API never writes a calendar
again by itself. A person runs the Job when they want the calendars to take what the
library in the deployed image knows:

```bash
mainsequence code-repository jobs list
mainsequence code-repository jobs run <JOB_UID> --arg=--dry-run
mainsequence code-repository jobs run <JOB_UID>
mainsequence code-repository jobs run <JOB_UID> --arg=NYSE --arg=CustomNYSE
mainsequence code-repository jobs runs logs <JOB_RUN_UID> --max-wait-seconds 900
```

- Without a name the Job takes every calendar the adapter wrote. With names it takes
  those.
- `--dry-run` prints the same report and writes nothing. Run it first: the report
  lists, per calendar, the library version before and after, the range, and the
  exceptions it would add and remove.
- Every `user` exception is kept.
- The Job exits with 1 when a calendar fails. The calendars before it are written and
  the ones after it are still tried.

Run it once after the release that carries revision 0027. That revision converts each
stored calendar from its own rows, so a calendar still ends where its rows ended and
keeps the hours it had stored. The Job takes it to the library's range, 1990-01-01 to
2200-12-31 for most calendars, and to the library's hours. Read the dry run before
writing: a calendar whose stored hours differ from the library's changes its sessions,
and with them the rebalance times of the portfolios on it.

### MetaTables access in each Environment

The `migrate-markets` Job and the `markets-api` release run as their own workload
Users. The workflow gives both the `reader` policy on the MetaTables branch
(`access.branches`), so they can find the Environment's MetaTables API. Their access
to the ms-markets tables is a MetaTables role on the `mainsequence.markets` namespace
(MetaTables ADR 0024). A role on the namespace covers every table in it, including
tables registered later. Workflow entries don't grant MetaTables roles and workloads
never grant them: the namespace's owners do, in the namespace's **Access** panel of
that Environment's MetaTables Admin or with `grant_role`.

| Principal | Role on `mainsequence.markets` | Why |
| --- | --- | --- |
| `migrate-markets` workload User | `editor` | registers and migrates the ms-markets tables |
| `markets-api` workload User | `data_writer` | reads and writes rows; never migrates, deletes or shares tables |
| `resync-calendars` workload User | `data_writer` | writes calendar rules and exceptions when a person runs the Job |
| a person, or a Team of people only | `owner` | decides who has access; a workload is never an owner |

Without `editor`, the Job's registration fails with `403` `namespace_access_required`
(`table_not_editable` for an existing table), naming its workload User as
`caller_user_uid`; the API rollout is blocked and the previous release keeps serving.
Without a role on the namespace, the API can't attach its tables at startup, so its
rollout fails and only the next push deploys it. A running API whose role is missing
has its MetaTables requests refused; they succeed from the next request after the
grant, with no redeployment.

The `resync-calendars` Job is not part of a rollout. Without its role, a run of it
fails and nothing else is affected.

**Where the namespace exists.** `mainsequence.markets` predates roles in the
development and Production Environments, so no migration creates it there. When
roles arrived, an Organization admin granted it a first owner, and the old Team
Writer binding became `editor` for every member of that Team, `markets-api`
included. The owner keeps the Job's `editor` and lowers the API: grant the API's
workload User `data_writer`, then take it out of the Team that holds `editor`.

**In a new Environment.** Nobody creates the namespace before the push. The first
`migrate-markets` run registers the tables, which creates `mainsequence.markets` and
grants the Job `editor`. The people who manage the Job then manage the namespace's
access: they grant `markets-api` `data_writer`, and `owner` to themselves or to a
Team they belong to, so the namespace keeps an owner when the Job is recreated. The
API's first rollout there fails at startup because it has no role yet; push again
after the grant.

**When the platform recreates the Job or the release**, its new workload User has no
role. With direct bindings, an owner grants the role again; with a Team that holds
the role, add the new workload User to the Team. The Job can then be run again, but a
blocked API rollout resumes only with the next push to the branch.
