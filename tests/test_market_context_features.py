from src.features.market_context_features import (
    aggregate_mega_cap_leadership,
    calculate_iv_rank_percentile,
    detect_volatility_regime,
)


def test_aggregate_mega_cap_leadership_outputs_factor_columns():
    returns_frame = {
        "AAPL": [0.01, -0.01],
        "MSFT": [0.02, -0.02],
        "NVDA": [0.03, -0.03],
        "AMZN": [0.04, -0.04],
        "META": [0.05, -0.05],
        "TSLA": [0.06, -0.06],
    }

    result = aggregate_mega_cap_leadership(returns_frame, threshold=0.0)

    assert result["mega_cap_leader_count"] == [6, 0]
    assert result["mega_cap_leadership_ratio"] == [1.0, 0.0]


def test_calculate_iv_rank_percentile():
    rank, percentile = calculate_iv_rank_percentile([10, 12, 14, 16, 20], lookback=5)

    assert round(rank, 2) == 100.0
    assert round(percentile, 2) == 100.0


def test_detect_volatility_regime_generates_widths_and_labels():
    frame = {
        "high": [101, 102, 103, 104, 105, 106, 107, 108],
        "low": [99, 100, 101, 102, 103, 104, 105, 106],
        "close": [100, 101, 102, 103, 104, 105, 106, 107],
    }

    result = detect_volatility_regime(
        frame,
        bb_window=3,
        kc_window=3,
    )

    assert len(result["bollinger_width"]) == len(frame["close"])
    assert len(result["keltner_width"]) == len(frame["close"])
    assert result["volatility_regime"][0] is None
    assert result["volatility_regime"][-1] in {"compression", "expansion"}
