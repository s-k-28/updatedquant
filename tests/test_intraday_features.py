from src.features.intraday_features import add_intraday_features


def test_add_intraday_features_generates_expected_columns():
    frame = {
        "high": [101, 102, 103, 104, 105, 106],
        "low": [99, 100, 101, 102, 103, 104],
        "close": [100, 101, 102, 103, 104, 105],
        "volume": [1000, 1100, 1200, 1300, 1400, 1500],
    }

    result = add_intraday_features(
        frame,
        atr_period=3,
        hv_period=3,
        rsi_period=3,
        roc_period=2,
        macd_fast=3,
        macd_slow=4,
        macd_signal=2,
    )

    for key in [
        "atr",
        "historical_volatility",
        "vwap",
        "vwap_deviation",
        "rsi",
        "macd",
        "macd_signal",
        "macd_histogram",
        "roc",
    ]:
        assert key in result
        assert len(result[key]) == len(frame["close"])

    assert result["vwap"][0] is not None
    assert result["roc"][0] is None
    assert result["roc"][2] is not None


def test_add_intraday_features_rejects_invalid_periods():
    frame = {
        "high": [2, 3],
        "low": [1, 2],
        "close": [1.5, 2.5],
        "volume": [100, 100],
    }

    try:
        add_intraday_features(frame, hv_period=1)
        raise AssertionError("Expected ValueError")
    except ValueError:
        pass
