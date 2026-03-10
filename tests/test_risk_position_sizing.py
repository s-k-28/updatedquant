from src.risk.position_sizing import (
    calculate_contracts_atr_adjusted,
    calculate_contracts_by_risk,
    enforce_total_exposure_limit,
)


def test_calculate_contracts_by_risk_basic():
    contracts = calculate_contracts_by_risk(
        account_equity=100_000,
        risk_per_trade=0.01,
        entry_price=5.0,
        stop_price=4.5,
        contract_multiplier=100,
    )
    assert contracts == 20


def test_calculate_contracts_atr_adjusted_with_cap():
    contracts = calculate_contracts_atr_adjusted(
        account_equity=50_000,
        risk_per_trade=0.02,
        atr=0.8,
        atr_stop_multiple=2.0,
        max_contracts=5,
    )
    assert contracts == 5


def test_enforce_total_exposure_limit():
    assert enforce_total_exposure_limit(
        current_exposure=150_000,
        proposed_trade_exposure=20_000,
        max_total_exposure=200_000,
    ) is True
    assert enforce_total_exposure_limit(
        current_exposure=190_000,
        proposed_trade_exposure=20_000,
        max_total_exposure=200_000,
    ) is False
