"""Robustness analysis tools for strategy stress testing."""

from __future__ import annotations

import random
from itertools import product
from typing import Callable, Iterable


def monte_carlo_resample_returns(
    returns: list[float],
    *,
    n_simulations: int = 500,
    seed: int = 42,
) -> list[float]:
    """Bootstrap returns and report distribution of cumulative returns."""
    if not returns:
        return []

    rng = random.Random(seed)
    outcomes: list[float] = []
    for _ in range(n_simulations):
        sampled = [rng.choice(returns) for _ in range(len(returns))]
        cumulative = 1.0
        for value in sampled:
            cumulative *= (1.0 + value)
        outcomes.append(cumulative - 1.0)
    return outcomes


def monte_carlo_shuffle_trades(
    trade_pnls: list[float],
    *,
    n_simulations: int = 500,
    seed: int = 42,
) -> list[float]:
    """Shuffle trade sequence and report minimum equity path outcome."""
    if not trade_pnls:
        return []

    rng = random.Random(seed)
    outcomes: list[float] = []
    for _ in range(n_simulations):
        shuffled = trade_pnls[:]
        rng.shuffle(shuffled)
        equity = 0.0
        trough = 0.0
        for pnl in shuffled:
            equity += pnl
            trough = min(trough, equity)
        outcomes.append(trough)
    return outcomes


def sensitivity_analysis(
    *,
    parameter_grid: dict[str, Iterable[float]],
    evaluator: Callable[[dict[str, float]], float],
) -> list[dict[str, float]]:
    """Evaluate metric across cartesian parameter grid."""
    keys = list(parameter_grid.keys())
    combos = product(*(parameter_grid[k] for k in keys))
    results: list[dict[str, float]] = []

    for combo in combos:
        params = {k: float(v) for k, v in zip(keys, combo)}
        score = float(evaluator(params))
        results.append({**params, "score": score})

    return sorted(results, key=lambda item: item["score"], reverse=True)
