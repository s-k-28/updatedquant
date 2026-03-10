from src.risk.portfolio_monitor import (
    build_alerts,
    calculate_current_exposure,
    calculate_max_drawdown,
    calculate_realtime_drawdown,
    calculate_realtime_equity,
    calculate_var_95,
    count_open_positions,
    evaluate_emergency_stop,
)


def test_calculate_current_exposure_delta_equivalent():
    positions = [
        {"delta": 0.5, "underlying_price": 500.0, "contracts": 2, "is_open": True},
        {"delta": -0.3, "underlying_price": 500.0, "contracts": 1, "is_open": True},
    ]
    exposure = calculate_current_exposure(positions)
    assert exposure == 65_000.0


def test_realtime_equity_and_drawdown():
    equity = calculate_realtime_equity(cash=90_000.0, positions_market_value=12_000.0)
    drawdown = calculate_realtime_drawdown(current_equity=95_000.0, peak_equity=100_000.0)
    assert equity == 102_000.0
    assert drawdown == 0.05


def test_drawdown_and_var_and_open_positions():
    dd = calculate_max_drawdown([100_000, 105_000, 95_000, 90_000, 97_000])
    assert round(dd, 4) == 0.1429

    var = calculate_var_95([0.01, -0.02, 0.005, -0.01, 0.002])
    assert var >= 0.0

    open_count = count_open_positions([
        {"is_open": True},
        {"is_open": False},
        {"is_open": True},
    ])
    assert open_count == 2


def test_emergency_stop_and_alerts():
    trigger = evaluate_emergency_stop(
        current_drawdown=0.12,
        current_exposure=400_000,
        max_drawdown_threshold=0.10,
        max_exposure_threshold=500_000,
    )
    assert trigger is True

    alerts = build_alerts(
        current_drawdown=0.12,
        current_exposure=550_000,
        open_positions=8,
        max_drawdown_threshold=0.10,
        max_exposure_threshold=500_000,
        max_open_positions_threshold=6,
    )
    assert set(alerts) == {
        "drawdown_threshold_breached",
        "exposure_threshold_breached",
        "open_positions_threshold_breached",
    }
