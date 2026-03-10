"""Intraday feature engineering utilities for QQQ 0DTE signals."""

from __future__ import annotations

import math


def _series(frame, column: str) -> list[float]:
    return [float(value) for value in frame[column]]


def _rolling_mean(values: list[float], window: int) -> list[float | None]:
    output: list[float | None] = []
    for idx in range(len(values)):
        if idx + 1 < window:
            output.append(None)
            continue
        subset = values[idx + 1 - window : idx + 1]
        output.append(sum(subset) / window)
    return output


def _rolling_std(values: list[float], window: int) -> list[float | None]:
    output: list[float | None] = []
    for idx in range(len(values)):
        if idx + 1 < window:
            output.append(None)
            continue
        subset = values[idx + 1 - window : idx + 1]
        mean = sum(subset) / window
        variance = sum((value - mean) ** 2 for value in subset) / window
        output.append(math.sqrt(variance))
    return output


def _ema(values: list[float], span: int) -> list[float]:
    multiplier = 2.0 / (span + 1)
    output = [values[0]]
    for value in values[1:]:
        output.append((value - output[-1]) * multiplier + output[-1])
    return output


def add_intraday_features(
    frame,
    *,
    high_col: str = "high",
    low_col: str = "low",
    close_col: str = "close",
    volume_col: str = "volume",
    atr_period: int = 14,
    hv_period: int = 20,
    rsi_period: int = 14,
    roc_period: int = 10,
    macd_fast: int = 12,
    macd_slow: int = 26,
    macd_signal: int = 9,
):
    """Add ATR, HV, VWAP dev, RSI, MACD, and ROC feature columns."""
    if atr_period < 1 or hv_period < 2 or rsi_period < 2 or roc_period < 1:
        raise ValueError("Invalid lookback period configuration.")

    high = _series(frame, high_col)
    low = _series(frame, low_col)
    close = _series(frame, close_col)
    volume = _series(frame, volume_col)

    true_range: list[float] = []
    for idx in range(len(close)):
        prev_close = close[idx - 1] if idx > 0 else close[idx]
        tr = max(high[idx] - low[idx], abs(high[idx] - prev_close), abs(low[idx] - prev_close))
        true_range.append(tr)
    frame["atr"] = _rolling_mean(true_range, atr_period)

    log_returns: list[float | None] = [None]
    for idx in range(1, len(close)):
        if close[idx - 1] <= 0:
            log_returns.append(None)
        else:
            log_returns.append(math.log(close[idx] / close[idx - 1]))
    hv = _rolling_std([value if value is not None else 0.0 for value in log_returns], hv_period)
    frame["historical_volatility"] = [value * math.sqrt(252) if value is not None else None for value in hv]

    cumulative_pv = 0.0
    cumulative_volume = 0.0
    vwap: list[float | None] = []
    for idx in range(len(close)):
        typical_price = (high[idx] + low[idx] + close[idx]) / 3.0
        cumulative_pv += typical_price * volume[idx]
        cumulative_volume += volume[idx]
        vwap.append((cumulative_pv / cumulative_volume) if cumulative_volume else None)
    frame["vwap"] = vwap
    frame["vwap_deviation"] = [((close[idx] - vwap[idx]) if vwap[idx] is not None else None) for idx in range(len(close))]

    gains = [0.0]
    losses = [0.0]
    for idx in range(1, len(close)):
        change = close[idx] - close[idx - 1]
        gains.append(max(change, 0.0))
        losses.append(abs(min(change, 0.0)))
    avg_gain = _rolling_mean(gains, rsi_period)
    avg_loss = _rolling_mean(losses, rsi_period)
    rsi: list[float | None] = []
    for idx in range(len(close)):
        if avg_gain[idx] is None or avg_loss[idx] is None:
            rsi.append(None)
            continue
        if avg_loss[idx] == 0:
            rsi.append(100.0)
            continue
        rs = avg_gain[idx] / avg_loss[idx]
        rsi.append(100.0 - (100.0 / (1.0 + rs)))
    frame["rsi"] = rsi

    ema_fast = _ema(close, macd_fast)
    ema_slow = _ema(close, macd_slow)
    macd_line = [ema_fast[idx] - ema_slow[idx] for idx in range(len(close))]
    signal_line = _ema(macd_line, macd_signal)
    frame["macd"] = macd_line
    frame["macd_signal"] = signal_line
    frame["macd_histogram"] = [macd_line[idx] - signal_line[idx] for idx in range(len(close))]

    roc: list[float | None] = []
    for idx in range(len(close)):
        if idx < roc_period or close[idx - roc_period] == 0:
            roc.append(None)
            continue
        roc.append(((close[idx] - close[idx - roc_period]) / close[idx - roc_period]) * 100.0)
    frame["roc"] = roc

    return frame
