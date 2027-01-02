"""Clearing an account's target with an empty positions list (route, service, statement)."""

from __future__ import annotations

import datetime as dt
import uuid

import pytest
from fastapi.testclient import TestClient

from apps.v1.main import app

CLEARED_AT = dt.datetime(2026, 11, 9, 15, 0, tzinfo=dt.UTC)


def test_add_target_positions_route_accepts_an_empty_list(monkeypatch) -> None:
    account_uid = str(uuid.uuid4())
    position_set_uid = str(uuid.uuid4())
    captured: dict[str, object] = {}

    def fake_add_account_target_positions(*, account_uid, payload):
        captured["positions"] = payload.positions
        return {
            "related_account_uid": account_uid,
            "target_positions_date": payload.target_positions_date,
            "position_set_uid": position_set_uid,
            "positions": [],
        }

    monkeypatch.setattr(
        "apps.v1.routers.accounts.add_account_target_positions",
        fake_add_account_target_positions,
    )

    response = TestClient(app).post(
        f"/api/v1/account/{account_uid}/add-target-positions/",
        json={"target_positions_date": CLEARED_AT.isoformat(), "overwrite": False, "positions": []},
    )

    assert response.status_code == 200
    assert captured["positions"] == []
    assert response.json()["position_set_uid"] == position_set_uid
    assert response.json()["positions"] == []


def test_add_target_positions_still_requires_the_positions_field() -> None:
    response = TestClient(app).post(
        f"/api/v1/account/{uuid.uuid4()}/add-target-positions/",
        json={"target_positions_date": CLEARED_AT.isoformat(), "overwrite": False},
    )

    assert response.status_code == 422


def _patch_account(monkeypatch, services, account_uid: str) -> None:
    monkeypatch.setattr(
        services,
        "read_account_with_stored_target_allocation",
        lambda context, account_uid: {
            "row": {
                "uid": account_uid,
                "account_name": "Some account",
                "stored_target_allocation_uid": None,
            }
        },
    )


def test_clearing_writes_an_empty_snapshot_and_answers_it(monkeypatch) -> None:
    from msm.services import target_positions as services

    account_uid = str(uuid.uuid4())
    position_set_uid = str(uuid.uuid4())
    captured: dict[str, object] = {}
    _patch_account(monkeypatch, services, account_uid)

    def fake_replace(context, **kwargs):
        captured.update(kwargs)
        return {"rows": [{"uid": position_set_uid}]}

    def unexpected_read(context, **kwargs):
        raise AssertionError("A cleared snapshot is answered from the write.")

    monkeypatch.setattr(
        "msm.repositories.accounts.replace_account_target_positions_snapshot", fake_replace
    )
    monkeypatch.setattr(services, "get_account_target_positions_snapshot_response", unexpected_read)

    snapshot = services.add_account_target_positions_snapshot_response(
        object(),
        account_uid=account_uid,
        target_positions_date=CLEARED_AT,
        positions=[],
    )

    assert captured["positions"] == []
    assert captured["overwrite"] is False
    assert snapshot == {
        "related_account_uid": account_uid,
        "target_positions_date": CLEARED_AT,
        "position_set_uid": position_set_uid,
        "positions": [],
    }


def test_a_refused_clear_reports_the_existing_snapshot(monkeypatch) -> None:
    from msm.services import target_positions as services

    account_uid = str(uuid.uuid4())
    _patch_account(monkeypatch, services, account_uid)
    monkeypatch.setattr(
        "msm.repositories.accounts.replace_account_target_positions_snapshot",
        lambda context, **kwargs: {"rows": []},
    )

    with pytest.raises(services.AccountTargetPositionsSnapshotExistsError):
        services.add_account_target_positions_snapshot_response(
            object(),
            account_uid=account_uid,
            target_positions_date=CLEARED_AT,
            positions=[],
        )


def _replacement(positions: list[dict[str, object]], *, overwrite: bool):
    from msm.repositories import accounts as account_repository

    class FakeContext:
        data_source_uid = None
        limits = None

    return account_repository.build_replace_account_target_positions_snapshot_operation(
        FakeContext(),
        account_allocation_model_uid=uuid.uuid4(),
        account_target_allocation_uid=uuid.uuid4(),
        position_set_uid=uuid.uuid4(),
        account_uid=uuid.uuid4(),
        account_name="Some account",
        target_positions_date=CLEARED_AT,
        positions=positions,
        overwrite=overwrite,
    )


def test_clear_deactivates_the_target_and_writes_no_rows(offline_postgresql_runtime) -> None:
    write = _replacement([], overwrite=True)
    model, allocation, position_set, cleared_rows, answer = write.statements

    assert write.operation == "upsert"
    assert "INSERT INTO mainsequence_markets.account_allocation_model" in model.sql
    assert allocation.parameters["is_active"] is False
    assert "is_active = excluded.is_active" in allocation.sql
    assert "INSERT INTO mainsequence_markets.position_set" in position_set.sql
    assert cleared_rows.sql.startswith("DELETE FROM mainsequence_markets.target_positions")
    # The transaction answers the PositionSet that records when the target was cleared.
    assert answer.sql.startswith("SELECT mainsequence_markets.position_set.uid")


def test_target_activation_follows_the_snapshot_write(offline_postgresql_runtime) -> None:
    asset_uid = uuid.uuid4()
    write = _replacement(
        [
            {
                "target_type": "asset",
                "target_uid": str(asset_uid),
                "asset_uid": str(asset_uid),
                "portfolio_uid": None,
                "weight_notional_exposure": 1.0,
                "single_asset_quantity": None,
                "metadata_json": {},
            }
        ],
        overwrite=False,
    )
    _model, allocation, position_set, rows = write.statements

    assert allocation.parameters["is_active"] is True
    # Without overwrite the guard refuses a stored snapshot, and the transaction changes
    # nothing, the target's change included.
    assert (position_set.label, position_set.expect_rows) == ("position_set", 1)
    assert "DO NOTHING" in position_set.sql
    assert "INSERT INTO mainsequence_markets.target_positions" in rows.sql
