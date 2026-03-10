"""Volatility-regime-adaptive options strategy."""

from __future__ import annotations

from src.strategies.base_strategy import BaseStrategy


class VolRegime0DTEStrategy(BaseStrategy):
    """Deploy condor in compression and straddle in expansion."""

    def __init__(self) -> None:
        super().__init__(name="vol_regime_0dte")

    def generate_signals(self, data: dict[str, float], current_regime: str) -> dict[str, float | str]:
        implied_move = data.get("implied_move", 0.0)
        if current_regime == "low_volatility":
            structure = "iron_condor"
            confidence = 0.70
        elif current_regime == "high_volatility":
            structure = "long_straddle"
            confidence = 0.72
        else:
            structure = "delta_neutral_small"
            confidence = 0.45

        return {
            "strategy": self.name,
            "regime": current_regime,
            "structure": structure,
            "expected_move": implied_move,
            "confidence": confidence,
        }

    def determine_entry(self, signal: dict[str, float | str]) -> bool:
        return float(signal.get("confidence", 0.0)) >= 0.5

    def determine_exit(self, data: dict[str, float], position: dict[str, float]) -> bool:
        pnl = data.get("pnl", 0.0)
        max_loss = position.get("max_loss", -1.0)
        target_gain = position.get("target_gain", 1.0)
        return pnl <= max_loss or pnl >= target_gain

    def calculate_position_size(self, account_equity: float, risk_per_trade: float, stop_distance: float) -> int:
        risk_unit = max(0.5, stop_distance)
        return max(1, int((account_equity * risk_per_trade) / risk_unit))
