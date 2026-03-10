"""Opening Range Breakout strategy implementation."""

from __future__ import annotations

from src.strategies.base_strategy import BaseStrategy


class ORB0DTEStrategy(BaseStrategy):
    """Trade breakouts above/below opening range with stop/take-profit guidance."""

    def __init__(self, *, stop_multiple: float = 1.0, take_profit_multiple: float = 2.0) -> None:
        super().__init__(name="orb_0dte")
        self.stop_multiple = stop_multiple
        self.take_profit_multiple = take_profit_multiple

    def generate_signals(self, data: dict[str, float], current_regime: str) -> dict[str, float | str]:
        price = data["price"]
        orb_high = data["orb_high"]
        orb_low = data["orb_low"]
        atr = max(0.01, data.get("atr", 1.0))

        direction = "flat"
        if price > orb_high:
            direction = "long_call"
        elif price < orb_low:
            direction = "long_put"

        stop_distance = atr * self.stop_multiple
        return {
            "strategy": self.name,
            "regime": current_regime,
            "direction": direction,
            "entry": price,
            "stop": price - stop_distance if direction == "long_call" else price + stop_distance,
            "take_profit": price + (stop_distance * self.take_profit_multiple) if direction == "long_call" else price - (stop_distance * self.take_profit_multiple),
            "confidence": 0.75 if direction != "flat" else 0.0,
        }

    def determine_entry(self, signal: dict[str, float | str]) -> bool:
        return signal["direction"] in {"long_call", "long_put"}

    def determine_exit(self, data: dict[str, float], position: dict[str, float]) -> bool:
        current_price = data["price"]
        side = position["direction"]
        stop = position["stop"]
        take_profit = position["take_profit"]

        if side == "long_call":
            return current_price <= stop or current_price >= take_profit
        return current_price >= stop or current_price <= take_profit

    def calculate_position_size(self, account_equity: float, risk_per_trade: float, stop_distance: float) -> int:
        if stop_distance <= 0:
            return 0
        dollars_at_risk = account_equity * risk_per_trade
        return max(1, int(dollars_at_risk / stop_distance))
