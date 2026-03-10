"""Market context feature engineering utilities."""

from __future__ import annotations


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
        output.append(variance ** 0.5)
    return output


def aggregate_mega_cap_leadership(returns_frame, tickers: list[str] | None = None, *, threshold: float = 0.0):
    """Create leadership factor from returns across mega-cap tech universe."""
    use_tickers = tickers or ["AAPL", "MSFT", "NVDA", "AMZN", "META", "TSLA"]
    row_count = len(returns_frame[use_tickers[0]])

    equal_weighted_return: list[float] = []
    leader_count: list[int] = []
    leadership_ratio: list[float] = []

    for idx in range(row_count):
        row = [float(returns_frame[ticker][idx]) for ticker in use_tickers]
        leaders = [value for value in row if value > threshold]
        equal_weighted_return.append(sum(row) / len(row))
        leader_count.append(len(leaders))
        leadership_ratio.append(len(leaders) / len(row))

    returns_frame["mega_cap_equal_weight_return"] = equal_weighted_return
    returns_frame["mega_cap_leader_count"] = leader_count
    returns_frame["mega_cap_leadership_ratio"] = leadership_ratio
    return returns_frame


def calculate_iv_rank_percentile(iv_values: list[float], *, lookback: int = 252) -> tuple[float, float]:
    """Compute implied volatility rank and percentile over lookback window."""
    if len(iv_values) < 2:
        raise ValueError("At least two IV values are required.")

    sample = iv_values[-lookback:] if len(iv_values) >= lookback else iv_values[:]
    current = sample[-1]
    low = min(sample)
    high = max(sample)

    iv_rank = 0.0 if high == low else ((current - low) / (high - low)) * 100.0
    below_or_equal = sum(1 for value in sample if value <= current)
    iv_percentile = (below_or_equal / len(sample)) * 100.0
    return iv_rank, iv_percentile


def detect_volatility_regime(
    frame,
    *,
    high_col: str = "high",
    low_col: str = "low",
    close_col: str = "close",
    bb_window: int = 20,
    bb_multiplier: float = 2.0,
    kc_window: int = 20,
    kc_multiplier: float = 1.5,
):
    """Detect compression/expansion from Bollinger and Keltner channel widths."""
    high = [float(value) for value in frame[high_col]]
    low = [float(value) for value in frame[low_col]]
    close = [float(value) for value in frame[close_col]]

    bb_mid = _rolling_mean(close, bb_window)
    bb_std = _rolling_std(close, bb_window)

    bb_width: list[float | None] = []
    for idx in range(len(close)):
        if bb_mid[idx] is None or bb_std[idx] is None or bb_mid[idx] == 0:
            bb_width.append(None)
            continue
        upper = bb_mid[idx] + (bb_multiplier * bb_std[idx])
        lower = bb_mid[idx] - (bb_multiplier * bb_std[idx])
        bb_width.append((upper - lower) / bb_mid[idx])

    true_range: list[float] = []
    for idx in range(len(close)):
        prev_close = close[idx - 1] if idx > 0 else close[idx]
        tr = max(high[idx] - low[idx], abs(high[idx] - prev_close), abs(low[idx] - prev_close))
        true_range.append(tr)

    atr = _rolling_mean(true_range, kc_window)
    kc_mid = _rolling_mean(close, kc_window)

    kc_width: list[float | None] = []
    for idx in range(len(close)):
        if atr[idx] is None or kc_mid[idx] is None or kc_mid[idx] == 0:
            kc_width.append(None)
            continue
        upper = kc_mid[idx] + (kc_multiplier * atr[idx])
        lower = kc_mid[idx] - (kc_multiplier * atr[idx])
        kc_width.append((upper - lower) / kc_mid[idx])

    squeeze_state: list[str | None] = []
    for idx in range(len(close)):
        if bb_width[idx] is None or kc_width[idx] is None:
            squeeze_state.append(None)
        elif bb_width[idx] < kc_width[idx]:
            squeeze_state.append("compression")
        else:
            squeeze_state.append("expansion")

    frame["bollinger_width"] = bb_width
    frame["keltner_width"] = kc_width
    frame["volatility_regime"] = squeeze_state
    return frame
