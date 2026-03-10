"""Performance evaluation utilities for backtest results."""

from __future__ import annotations

import math


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _std(values: list[float]) -> float:
    if not values:
        return 0.0
    mu = _mean(values)
    variance = sum((value - mu) ** 2 for value in values) / len(values)
    return math.sqrt(variance)


def daily_returns_from_equity(equity_curve: list[float]) -> list[float]:
    """Compute simple returns from equity curve points."""
    if len(equity_curve) < 2:
        return []
    returns: list[float] = []
    for idx in range(1, len(equity_curve)):
        prev = equity_curve[idx - 1]
        curr = equity_curve[idx]
        returns.append(0.0 if prev == 0 else (curr - prev) / prev)
    return returns


def max_drawdown(equity_curve: list[float]) -> float:
    """Compute max drawdown from equity curve."""
    if not equity_curve:
        return 0.0
    peak = equity_curve[0]
    mdd = 0.0
    for value in equity_curve:
        peak = max(peak, value)
        if peak > 0:
            mdd = max(mdd, (peak - value) / peak)
    return mdd


def sharpe_ratio(returns: list[float], *, periods_per_year: int = 252) -> float:
    """Annualized Sharpe ratio with zero risk-free approximation."""
    sigma = _std(returns)
    if sigma == 0:
        return 0.0
    return (_mean(returns) / sigma) * math.sqrt(periods_per_year)


def sortino_ratio(returns: list[float], *, periods_per_year: int = 252) -> float:
    """Annualized Sortino ratio using downside deviation."""
    downside = [ret for ret in returns if ret < 0]
    if not downside:
        return 0.0
    downside_sigma = _std(downside)
    if downside_sigma == 0:
        return 0.0
    return (_mean(returns) / downside_sigma) * math.sqrt(periods_per_year)


def win_rate(trade_pnls: list[float]) -> float:
    """Fraction of winning trades."""
    if not trade_pnls:
        return 0.0
    return sum(1 for pnl in trade_pnls if pnl > 0) / len(trade_pnls)


def profit_factor(trade_pnls: list[float]) -> float:
    """Gross profits divided by gross losses."""
    gross_profit = sum(pnl for pnl in trade_pnls if pnl > 0)
    gross_loss = abs(sum(pnl for pnl in trade_pnls if pnl < 0))
    if gross_loss == 0:
        return float("inf") if gross_profit > 0 else 0.0
    return gross_profit / gross_loss


def calculate_performance_metrics(equity_curve: list[float], trade_pnls: list[float]) -> dict[str, float]:
    """Calculate core backtest performance metrics."""
    returns = daily_returns_from_equity(equity_curve)
    return {
        "sharpe_ratio": sharpe_ratio(returns),
        "sortino_ratio": sortino_ratio(returns),
        "max_drawdown": max_drawdown(equity_curve),
        "win_rate": win_rate(trade_pnls),
        "profit_factor": profit_factor(trade_pnls),
        "num_trades": float(len(trade_pnls)),
    }


def generate_plot_data(equity_curve: list[float]) -> dict[str, list[float]]:
    """Generate serializable plot-friendly data (no GUI dependency)."""
    returns = daily_returns_from_equity(equity_curve)
    running_peak = []
    peak = equity_curve[0] if equity_curve else 0.0
    drawdown_curve = []

    for value in equity_curve:
        peak = max(peak, value)
        running_peak.append(peak)
        drawdown_curve.append(0.0 if peak == 0 else (peak - value) / peak)

    return {
        "equity_curve": equity_curve,
        "drawdown_curve": drawdown_curve,
        "daily_returns": returns,
    }
