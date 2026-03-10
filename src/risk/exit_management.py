"""Dynamic stop-loss and take-profit calculations for open positions."""

from __future__ import annotations


def calculate_initial_stop(
    *,
    entry_price: float,
    atr: float,
    side: str,
    atr_multiple: float = 2.0,
) -> float:
    """Calculate ATR-based initial stop level."""
    distance = atr * atr_multiple
    if side == "long":
        return entry_price - distance
    if side == "short":
        return entry_price + distance
    raise ValueError("side must be 'long' or 'short'.")


def update_trailing_stop(
    *,
    current_price: float,
    prior_stop: float,
    atr: float,
    side: str,
    trailing_multiple: float = 1.5,
) -> float:
    """Update trailing stop while never loosening risk."""
    trail = atr * trailing_multiple
    if side == "long":
        candidate = current_price - trail
        return max(prior_stop, candidate)
    if side == "short":
        candidate = current_price + trail
        return min(prior_stop, candidate)
    raise ValueError("side must be 'long' or 'short'.")


def calculate_take_profit(
    *,
    entry_price: float,
    stop_price: float,
    side: str,
    reward_to_risk: float = 1.5,
) -> float:
    """Calculate fixed reward-to-risk take-profit level."""
    risk = abs(entry_price - stop_price)
    reward = risk * reward_to_risk
    if side == "long":
        return entry_price + reward
    if side == "short":
        return entry_price - reward
    raise ValueError("side must be 'long' or 'short'.")


def should_time_exit(*, minutes_in_trade: int, max_minutes_in_trade: int = 360) -> bool:
    """Exit 0DTE position if time-in-trade limit has been reached."""
    return minutes_in_trade >= max_minutes_in_trade
