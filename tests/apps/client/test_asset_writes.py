"""Asset writes through `msm.client`, on a migrated SQLite database (ms-markets #184)."""

from __future__ import annotations

import datetime as dt
import uuid

import pytest
from fastapi.testclient import TestClient

from apps.v1.main import app
from msm.api.accounts import Account, AccountHoldingsSnapshots
from msm.api.assets import Asset, AssetType, CurrencySpot
from msm.api.remote import use_remote_backend, use_runtime_backend
from msm.client import MarketsClient
from tests.support.database_refusals import refusals_as_the_client_raises_them
from tests.support.sqlite_markets import make_sqlite_markets, serve_row_operations

HELD_AT = dt.datetime(2027, 1, 2, 10, tzinfo=dt.UTC)


@pytest.fixture
def remote(tmp_path, monkeypatch, sqlite_revisions) -> MarketsClient:
    markets = make_sqlite_markets(tmp_path, monkeypatch, template=sqlite_revisions.file("head"))
    serve_row_operations(monkeypatch, markets)
    client = MarketsClient("http://testserver", session=TestClient(app))
    use_remote_backend(client.backend)
    try:
        yield client
    finally:
        use_runtime_backend()


def test_a_bulk_upsert_answers_what_it_wrote_and_what_it_refused(remote) -> None:
    AssetType.upsert(asset_type="equity", display_name="Equity")

    answer = Asset.upsert_many(
        [
            {"unique_identifier": "AAA", "asset_type": "equity"},
            {"unique_identifier": "BBB", "asset_type": "equity", "calendar_identifier": "NOWHERE"},
        ]
    )

    assert [asset.unique_identifier for asset in answer.upserted] == ["AAA"]
    assert isinstance(answer.upserted[0], Asset)
    (refused,) = answer.failed
    assert refused.unique_identifier == "BBB" and "NOWHERE" in refused.detail
    assert Asset.filter(unique_identifier="BBB") == []


def test_a_type_that_is_not_registered_is_refused(remote, monkeypatch) -> None:
    refusals_as_the_client_raises_them(monkeypatch)
    answer = Asset.upsert_many([{"unique_identifier": "AAA", "asset_type": "unknown"}])

    assert answer.upserted == []
    assert [item.unique_identifier for item in answer.failed] == ["AAA"]


def test_a_currency_pair_is_written_with_its_details(remote) -> None:
    base, quote = (Asset.get_or_create_currency(code) for code in ("EUR", "USD"))

    pair = CurrencySpot.upsert(
        unique_identifier="EUR/USD", base_currency_uid=base.uid, quote_currency_uid=quote.uid
    )

    assert isinstance(pair, CurrencySpot)
    assert (pair.base_currency_uid, pair.quote_currency_uid) == (base.uid, quote.uid)
    assert [spot.uid for spot in CurrencySpot.filter(asset_uids=[pair.uid])] == [pair.uid]


def test_add_holdings_records_an_account_that_holds_nothing(remote, monkeypatch) -> None:
    """The route stores a flat snapshot, and the reads answer it (ms-markets #185)."""

    monkeypatch.setattr("apps.v1.runtime_bootstrap.ensure_apps_v1_runtime", lambda: None)

    account = Account.upsert(unique_identifier="desk", account_name="Desk")
    route = f"/api/v1/account/{account.uid}/add-holdings/"
    api = TestClient(app)

    written = api.post(route, json={"holdings_date": HELD_AT.isoformat(), "positions": []})

    assert written.status_code == 200, written.text
    set_uid = written.json()["holdings_set_uid"]
    assert uuid.UUID(set_uid) and written.json()["holdings"] == []
    (latest,) = AccountHoldingsSnapshots.get_many(account_uid=str(account.uid), limit=1)
    assert (latest["holdings_set_uid"], latest["holdings"]) == (set_uid, [])
    assert api.post(route, json={"holdings_date": HELD_AT.isoformat()}).status_code == 422
