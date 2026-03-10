"""Position sizing utilities for risk-bounded 0DTE options trading."""

from __future__ import annotations


def calculate_contracts_by_risk(
    *,
    account_equity: float,
    risk_per_trade: float,
    entry_price: float,
    stop_price: float,
    contract_multiplier: int = 100,
    max_contracts: int | None = None,
) -> int:
    """Calculate contracts using fixed-fraction risk and stop distance."""
    if account_equity <= 0 or risk_per_trade <= 0 or contract_multiplier <= 0:
        return 0

    stop_distance = abs(entry_price - stop_price)
    if stop_distance <= 0:
        return 0

    dollars_at_risk = account_equity * risk_per_trade
    per_contract_risk = stop_distance * contract_multiplier
    contracts = int(dollars_at_risk / per_contract_risk)
    if max_contracts is not None:
        contracts = min(contracts, max_contracts)
    return max(0, contracts)


def calculate_contracts_atr_adjusted(
    *,
    account_equity: float,
    risk_per_trade: float,
    atr: float,
    atr_stop_multiple: float = 2.0,
    contract_multiplier: int = 100,
    max_contracts: int | None = None,
) -> int:
    """Calculate contracts using ATR-scaled risk distance."""
    stop_distance = max(0.0, atr * atr_stop_multiple)
    if stop_distance <= 0:
        return 0

    dollars_at_risk = account_equity * risk_per_trade
    per_contract_risk = stop_distance * contract_multiplier
    contracts = int(dollars_at_risk / per_contract_risk)
    if max_contracts is not None:
        contracts = min(contracts, max_contracts)
    return max(0, contracts)


def enforce_total_exposure_limit(
    *,
    current_exposure: float,
    proposed_trade_exposure: float,
    max_total_exposure: float,
) -> bool:
    """Return True if proposed trade respects portfolio total exposure limit."""
    if max_total_exposure < 0:
        return False
    return (current_exposure + proposed_trade_exposure) <= max_total_exposure
