"""Portfolio-level risk monitoring and emergency controls."""

from __future__ import annotations

from math import sqrt


def calculate_current_exposure(positions: list[dict[str, float]]) -> float:
    """Calculate gross exposure using options delta-equivalent notional."""
    total = 0.0
    for position in positions:
        total += abs(position.get("delta", 0.0) * position.get("underlying_price", 0.0) * position.get("contracts", 0.0) * 100.0)
    return total


def calculate_realtime_equity(*, cash: float, positions_market_value: float) -> float:
    """Compute mark-to-market equity from cash plus open position value."""
    return cash + positions_market_value


def calculate_realtime_drawdown(*, current_equity: float, peak_equity: float) -> float:
    """Compute instantaneous drawdown percentage from running equity peak."""
    if peak_equity <= 0:
        return 0.0
    return max(0.0, (peak_equity - current_equity) / peak_equity)


def calculate_max_drawdown(equity_curve: list[float]) -> float:
    """Compute maximum drawdown from an equity curve."""
    if not equity_curve:
        return 0.0
    peak = equity_curve[0]
    max_dd = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        if peak > 0:
            drawdown = (peak - value) / peak
            max_dd = max(max_dd, drawdown)
    return max_dd


def calculate_var_95(returns: list[float]) -> float:
    """Historical-parametric hybrid VaR estimate at 95% confidence."""
    if not returns:
        return 0.0
    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    std = sqrt(variance)
    z_95 = 1.645
    var = -(mean - z_95 * std)
    return max(0.0, var)


def count_open_positions(positions: list[dict[str, float]]) -> int:
    """Count currently open positions."""
    return sum(1 for p in positions if p.get("is_open", True))


def evaluate_emergency_stop(
    *,
    current_drawdown: float,
    current_exposure: float,
    max_drawdown_threshold: float,
    max_exposure_threshold: float,
) -> bool:
    """Trigger emergency stop when drawdown or exposure breaches threshold."""
    return current_drawdown >= max_drawdown_threshold or current_exposure >= max_exposure_threshold


def build_alerts(
    *,
    current_drawdown: float,
    current_exposure: float,
    open_positions: int,
    max_drawdown_threshold: float,
    max_exposure_threshold: float,
    max_open_positions_threshold: int,
) -> list[str]:
    """Generate portfolio risk alerts for operations integration."""
    alerts: list[str] = []
    if current_drawdown >= max_drawdown_threshold:
        alerts.append("drawdown_threshold_breached")
    if current_exposure >= max_exposure_threshold:
        alerts.append("exposure_threshold_breached")
    if open_positions >= max_open_positions_threshold:
        alerts.append("open_positions_threshold_breached")
    return alerts
