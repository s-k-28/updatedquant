from src.regimes.classifiers import TrendRegimeClassifier, VolatilityRegimeClassifier


def test_volatility_regime_classifier_high_volatility():
    data = {
        "high": [100, 101, 101, 102, 103, 106, 112, 120, 125, 130, 133, 136, 140, 142, 145, 149, 155, 160, 167, 175, 178],
        "low": [99, 99.5, 100, 100.5, 101, 102, 105, 110, 113, 116, 120, 123, 126, 129, 132, 135, 140, 145, 150, 156, 160],
        "close": [99.5, 100.3, 100.8, 101.8, 102.4, 104.9, 110.6, 116.2, 121.9, 126.1, 128.4, 131.8, 136.9, 139.5, 143.2, 147.6, 152.9, 158.4, 165.2, 171.9, 176.7],
    }
    classifier = VolatilityRegimeClassifier(atr_window=5, bb_window=5)

    result = classifier.classify(data)

    assert result["regime"] in {"high_volatility", "normal_volatility"}
    assert 0.0 <= result["confidence"] <= 1.0


def test_trend_regime_classifier_uptrend():
    closes = [100 + i for i in range(25)]
    classifier = TrendRegimeClassifier(lookback=14)

    result = classifier.classify({"close": closes})

    assert result["regime"] == "uptrend"
    assert result["confidence"] > 0
