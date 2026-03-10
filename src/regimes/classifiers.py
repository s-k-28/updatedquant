"""Regime classifiers for volatility and trend state estimation."""

from __future__ import annotations

import math


class VolatilityRegimeClassifier:
    """Classify low/normal/high volatility from ATR and Bollinger width."""

    def __init__(self, *, atr_window: int = 14, bb_window: int = 20) -> None:
        self.atr_window = atr_window
        self.bb_window = bb_window

    @staticmethod
    def _rolling_mean(values: list[float], window: int) -> list[float | None]:
        result: list[float | None] = []
        for idx in range(len(values)):
            if idx + 1 < window:
                result.append(None)
            else:
                sample = values[idx + 1 - window : idx + 1]
                result.append(sum(sample) / window)
        return result

    @staticmethod
    def _rolling_std(values: list[float], window: int) -> list[float | None]:
        result: list[float | None] = []
        for idx in range(len(values)):
            if idx + 1 < window:
                result.append(None)
            else:
                sample = values[idx + 1 - window : idx + 1]
                mean = sum(sample) / window
                variance = sum((item - mean) ** 2 for item in sample) / window
                result.append(math.sqrt(variance))
        return result

    def classify(self, market_data: dict[str, list[float]]) -> dict[str, float | str]:
        """Return regime label plus confidence using latest bar context."""
        high = market_data["high"]
        low = market_data["low"]
        close = market_data["close"]

        tr: list[float] = []
        for idx in range(len(close)):
            prev_close = close[idx - 1] if idx > 0 else close[idx]
            tr.append(max(high[idx] - low[idx], abs(high[idx] - prev_close), abs(low[idx] - prev_close)))

        atr_series = self._rolling_mean(tr, self.atr_window)
        bb_mid = self._rolling_mean(close, self.bb_window)
        bb_std = self._rolling_std(close, self.bb_window)

        if atr_series[-1] is None or bb_mid[-1] is None or bb_std[-1] is None or bb_mid[-1] == 0:
            return {"regime": "unknown", "confidence": 0.0}

        latest_atr = atr_series[-1]
        latest_width = (2.0 * 2.0 * bb_std[-1]) / bb_mid[-1]

        atr_baseline = sum(item for item in atr_series if item is not None) / len([item for item in atr_series if item is not None])
        width_baseline = sum(item for item in ((2.0 * 2.0 * bb_std[i] / bb_mid[i]) for i in range(len(close)) if bb_mid[i] not in (None, 0) and bb_std[i] is not None)) / max(1, len([1 for i in range(len(close)) if bb_mid[i] not in (None, 0) and bb_std[i] is not None]))

        score = 0.5 * (latest_atr / atr_baseline) + 0.5 * (latest_width / width_baseline)

        if score >= 1.2:
            return {"regime": "high_volatility", "confidence": min(1.0, (score - 1.0))}
        if score <= 0.8:
            return {"regime": "low_volatility", "confidence": min(1.0, (1.0 - score))}
        return {"regime": "normal_volatility", "confidence": 1.0 - abs(1.0 - score)}


class TrendRegimeClassifier:
    """Classify trending or ranging regime using RSI and slope heuristics."""

    def __init__(self, *, lookback: int = 14) -> None:
        self.lookback = lookback

    @staticmethod
    def _rsi(closes: list[float], period: int) -> list[float | None]:
        gains = [0.0]
        losses = [0.0]
        for idx in range(1, len(closes)):
            delta = closes[idx] - closes[idx - 1]
            gains.append(max(delta, 0.0))
            losses.append(abs(min(delta, 0.0)))

        out: list[float | None] = []
        for idx in range(len(closes)):
            if idx + 1 < period:
                out.append(None)
                continue
            avg_gain = sum(gains[idx + 1 - period : idx + 1]) / period
            avg_loss = sum(losses[idx + 1 - period : idx + 1]) / period
            if avg_loss == 0:
                out.append(100.0)
            else:
                rs = avg_gain / avg_loss
                out.append(100.0 - (100.0 / (1.0 + rs)))
        return out

    def classify(self, market_data: dict[str, list[float]]) -> dict[str, float | str]:
        closes = market_data["close"]
        if len(closes) < self.lookback + 1:
            return {"regime": "unknown", "confidence": 0.0}

        latest_rsi = self._rsi(closes, self.lookback)[-1]
        price_slope = (closes[-1] - closes[-self.lookback]) / max(1e-9, closes[-self.lookback])

        if latest_rsi is None:
            return {"regime": "unknown", "confidence": 0.0}

        if latest_rsi >= 60 and price_slope > 0:
            return {"regime": "uptrend", "confidence": min(1.0, abs(price_slope) * 10)}
        if latest_rsi <= 40 and price_slope < 0:
            return {"regime": "downtrend", "confidence": min(1.0, abs(price_slope) * 10)}
        return {"regime": "ranging", "confidence": 1.0 - min(1.0, abs(price_slope) * 10)}
