"""Strategy orchestration for selecting best-fit strategy by regime and alpha."""

from __future__ import annotations

from src.strategies.base_strategy import BaseStrategy


class StrategyOrchestrator:
    """Select and execute the most appropriate strategy for current market state."""

    def __init__(self, strategies: list[BaseStrategy]) -> None:
        if not strategies:
            raise ValueError("At least one strategy is required.")
        self._strategies = {strategy.name: strategy for strategy in strategies}

    def select_strategy(
        self,
        volatility_regime: dict[str, float | str],
        trend_regime: dict[str, float | str],
        alpha_probability_up: float,
    ) -> BaseStrategy:
        """Choose strategy using regime labels and alpha-model confidence."""
        vol = str(volatility_regime.get("regime", "unknown"))
        vol_conf = float(volatility_regime.get("confidence", 0.0))
        trend = str(trend_regime.get("regime", "unknown"))

        if vol in {"high_volatility", "low_volatility"} and vol_conf >= 0.55 and "vol_regime_0dte" in self._strategies:
            return self._strategies["vol_regime_0dte"]

        if trend in {"uptrend", "downtrend"} and alpha_probability_up >= 0.5 and "orb_0dte" in self._strategies:
            return self._strategies["orb_0dte"]

        if "orb_0dte" in self._strategies:
            return self._strategies["orb_0dte"]
        return next(iter(self._strategies.values()))

    def run(
        self,
        data: dict[str, float],
        volatility_regime: dict[str, float | str],
        trend_regime: dict[str, float | str],
        alpha_probability_up: float,
    ) -> dict[str, float | str]:
        """Select strategy and emit a final signal payload."""
        strategy = self.select_strategy(volatility_regime, trend_regime, alpha_probability_up)
        current_regime = f"{volatility_regime.get('regime','unknown')}|{trend_regime.get('regime','unknown')}"
        signal = strategy.generate_signals(data, current_regime)
        signal["selected_strategy"] = strategy.name
        signal["alpha_probability_up"] = alpha_probability_up
        return signal
