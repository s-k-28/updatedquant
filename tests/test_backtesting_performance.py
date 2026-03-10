from src.backtesting.performance import (
    calculate_performance_metrics,
    generate_plot_data,
    profit_factor,
)


def test_performance_metrics_output_shape():
    equity_curve = [100_000, 100_500, 100_200, 101_000, 100_800]
    trade_pnls = [100, -50, 200, -25]

    metrics = calculate_performance_metrics(equity_curve, trade_pnls)

    for key in ["sharpe_ratio", "sortino_ratio", "max_drawdown", "win_rate", "profit_factor", "num_trades"]:
        assert key in metrics


def test_profit_factor_handles_zero_losses():
    assert profit_factor([10, 20, 5]) == float("inf")


def test_generate_plot_data_returns_all_series():
    payload = generate_plot_data([100, 101, 99, 102])

    assert "equity_curve" in payload
    assert "drawdown_curve" in payload
    assert "daily_returns" in payload
    assert len(payload["drawdown_curve"]) == 4
