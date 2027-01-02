from __future__ import annotations

from collections.abc import Sequence
from typing import Any

V1_RUNTIME_MODELS = [
    "asset_type",
    "asset",
    "openfigi_asset_details",
    "asset_category",
    "asset_category_membership",
    "calendar",
    "calendar_session_rule",
    "calendar_exception",
    "asset_calendar",
    "index_type",
    "index",
    "index_formula_definition",
    "index_formula_input",
    "index_dataset_availability",
    "future_asset_details",
    "issuer",
    "bond_asset_details",
    "currency_spot_asset_details",
    "account_allocation_model",
    "account_group",
    "account",
    "account_holdings_set",
    "account_holdings",
    "account_target_allocation",
    "position_set",
    "order_manager",
    "order",
    "order_state",
    "trades",
    "order_events",
    "portfolio",
    "portfolio_group",
    "portfolio_group_membership",
    "portfolio_metadata",
    "signal_metadata",
    "rebalance_strategy_metadata",
    "portfolio_weights",
    "portfolio_values",
    "signal_weights",
    "portfolio_rebalance_state",
    "portfolio_analytics",
    "portfolio_event_ledger",
    "portfolio_state",
    "portfolio_cash_flows",
    "target_positions",
    "virtual_fund",
    "virtual_fund_holdings_set",
    "virtual_fund_holdings",
    "account_allocation_lines",
    "asset_snapshots",
]
V1_PORTFOLIO_RUNTIME_MODELS = [
    "asset_type",
    "asset",
    "calendar",
    "index_type",
    "index",
    "account_allocation_model",
    "account_group",
    "account",
    "account_holdings_set",
    "account_target_allocation",
    "position_set",
    "portfolio",
    "portfolio_group",
    "portfolio_group_membership",
    "portfolio_metadata",
    "signal_metadata",
    "portfolio_weights",
    "portfolio_values",
    "signal_weights",
    "portfolio_rebalance_state",
    "portfolio_analytics",
    "portfolio_event_ledger",
    "portfolio_state",
    "portfolio_cash_flows",
    "target_positions",
    "virtual_fund",
    "virtual_fund_holdings_set",
    "virtual_fund_holdings",
    "account_allocation_lines",
    "asset_snapshots",
]
V1_PRICING_RUNTIME_MODELS = [
    "asset",
    "index_type",
    "index",
    "index_convention_details",
    "curve",
    "curve_building_details",
    "index_fixings",
    "asset_current_pricing_details",
    "asset_pricing_details",
    "pricing_market_data_set",
    "pricing_market_data_set_binding",
    "pricing_market_data_set_curve_binding",
    "discount_curves",
]
_BOOTSTRAP_COMPLETE = False
_PORTFOLIO_BOOTSTRAP_COMPLETE = False
_PRICING_BOOTSTRAP_COMPLETE = False


def ensure_apps_v1_runtime() -> Any | None:
    global _BOOTSTRAP_COMPLETE

    if _BOOTSTRAP_COMPLETE:
        return None

    import msm_portfolios

    runtime = msm_portfolios.start_engine(models=V1_RUNTIME_MODELS)
    _BOOTSTRAP_COMPLETE = True
    return runtime


def ensure_apps_v1_portfolio_runtime() -> Any | None:
    global _PORTFOLIO_BOOTSTRAP_COMPLETE

    if _PORTFOLIO_BOOTSTRAP_COMPLETE:
        return None

    runtime = ensure_apps_v1_runtime()
    if runtime is None and not _BOOTSTRAP_COMPLETE:
        return None

    _PORTFOLIO_BOOTSTRAP_COMPLETE = True
    return runtime


def ensure_apps_v1_pricing_runtime() -> Any | None:
    global _PRICING_BOOTSTRAP_COMPLETE

    if _PRICING_BOOTSTRAP_COMPLETE:
        return None

    from msm_pricing.bootstrap import attach_pricing_schemas

    runtime = attach_pricing_schemas(
        models=V1_PRICING_RUNTIME_MODELS,
        seed_default_market_data_bindings=False,
        replace_default_market_data_bindings=False,
    )
    _PRICING_BOOTSTRAP_COMPLETE = True
    return runtime


def resolve_apps_v1_runtime(
    *,
    models: Sequence[Any],
    row_model_name: str,
):
    ensure_apps_v1_runtime()

    from msm.bootstrap import resolve_runtime

    return resolve_runtime(
        models=models,
        row_model_name=row_model_name,
    )


def resolve_apps_v1_portfolio_runtime(
    *,
    models: Sequence[Any],
    row_model_name: str,
):
    ensure_apps_v1_portfolio_runtime()

    from msm_portfolios.bootstrap import resolve_portfolio_models
    from msm.bootstrap import resolve_runtime

    return resolve_runtime(
        models=resolve_portfolio_models(models),
        row_model_name=row_model_name,
    )


__all__ = [
    "V1_PORTFOLIO_RUNTIME_MODELS",
    "V1_PRICING_RUNTIME_MODELS",
    "V1_RUNTIME_MODELS",
    "ensure_apps_v1_portfolio_runtime",
    "ensure_apps_v1_pricing_runtime",
    "ensure_apps_v1_runtime",
    "resolve_apps_v1_portfolio_runtime",
    "resolve_apps_v1_runtime",
]
