from src.strategies.orb_strategy import ORB0DTEStrategy
from src.strategies.orchestrator import StrategyOrchestrator
from src.strategies.vol_regime_strategy import VolRegime0DTEStrategy


def test_orchestrator_prefers_vol_strategy_in_strong_vol_regime():
    orchestrator = StrategyOrchestrator([ORB0DTEStrategy(), VolRegime0DTEStrategy()])
    selected = orchestrator.select_strategy(
        {"regime": "high_volatility", "confidence": 0.8},
        {"regime": "ranging", "confidence": 0.6},
        0.45,
    )

    assert selected.name == "vol_regime_0dte"


def test_orchestrator_falls_back_to_orb_when_trending_with_alpha():
    orchestrator = StrategyOrchestrator([ORB0DTEStrategy(), VolRegime0DTEStrategy()])
    selected = orchestrator.select_strategy(
        {"regime": "normal_volatility", "confidence": 0.4},
        {"regime": "uptrend", "confidence": 0.7},
        0.64,
    )

    assert selected.name == "orb_0dte"


def test_orchestrator_run_returns_signal_payload():
    orchestrator = StrategyOrchestrator([ORB0DTEStrategy(), VolRegime0DTEStrategy()])
    signal = orchestrator.run(
        {"price": 503.0, "orb_high": 500.0, "orb_low": 496.0, "atr": 1.8, "implied_move": 3.2},
        {"regime": "high_volatility", "confidence": 0.8},
        {"regime": "uptrend", "confidence": 0.7},
        0.59,
    )

    assert signal["selected_strategy"] in {"orb_0dte", "vol_regime_0dte"}
    assert signal["alpha_probability_up"] == 0.59
