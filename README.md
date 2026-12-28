# ms-markets-backend

The Markets API: the Main Sequence project that serves the `apps/v1` FastAPI app and
migrates the Markets tables. It runs the [ms-markets](https://github.com/MainSequence-Markets/MainSequenceMarkets)
library, installed from PyPI at the version `requirements.txt` pins
([ms-markets ADR 0069](https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/0069-the-library-and-the-markets-api-ship-separately/)).

## Layout

| Path | What it is |
| --- | --- |
| `apps/v1/` | the FastAPI app: routes, schemas, services, startup |
| `api/main.py` | the entrypoint the platform serves (`source_path`) |
| `jobs/migrate_markets.py` | the `migrate-markets` Job: applies the pinned ms-markets release's migrations |
| `jobs/resync_calendars.py` | the `resync-calendars` admin Job, run by a person |
| `.mainsequence/workflows/ms-markets-api.yaml` | image, migration Job, API deployment |
| `requirements.txt` | what the image installs, exported from `uv.lock` |
| `docs/routes/` | the route reference |
| `docs/deployment.md` | rollouts, MetaTables access, adopting an ms-markets release |
| `scripts/export_apps_v1_openapi.py` | writes the OpenAPI document as JSON |

## Versions

The API has its own version, in `pyproject.toml`. `/health`, `/api/v1/settings/` and
the OpenAPI document report it; `/health` and the settings also report the ms-markets
version the API runs.

To adopt an ms-markets release, see [Deploying the Markets API](docs/deployment.md).

## Development

```bash
uv sync
uv run pytest -q -n auto
uv run ruff check .
```

Relock with uv 0.13.4, as CI does, and export `requirements.txt` after every relock:

```bash
uv lock
uv export --locked --no-dev --no-hashes -o requirements.txt
```

## Conventions

- ADR numbers in code and docs are ms-markets ADRs:
  <https://mainsequence-markets.github.io/MainSequenceMarkets/ADR/>.
- Paths under `src/` in docstrings and docs are in the ms-markets repository.
- `tests/support/` holds copies of the ms-markets test helpers these tests use.
- Work on `development`. `main` changes only through a merge-commit pull request from
  `development`.

## License

ms-markets-backend is licensed under the PolyForm Shield License 1.0.0. See
[LICENSE](LICENSE) for the complete terms.
