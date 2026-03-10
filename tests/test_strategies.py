from src.strategies.orb_strategy import ORB0DTEStrategy
from src.strategies.vol_regime_strategy import VolRegime0DTEStrategy


def test_orb_strategy_generates_long_call_signal():
    strategy = ORB0DTEStrategy(stop_multiple=1.0, take_profit_multiple=2.0)
    signal = strategy.generate_signals(
        {"price": 502.0, "orb_high": 500.0, "orb_low": 495.0, "atr": 2.0},
        "uptrend",
    )

    assert signal["direction"] == "long_call"
    assert strategy.determine_entry(signal) is True


def test_orb_strategy_exit_logic_for_long_put():
    strategy = ORB0DTEStrategy()
    position = {"direction": "long_put", "stop": 505.0, "take_profit": 495.0}

    assert strategy.determine_exit({"price": 494.0}, position) is True


def test_vol_regime_strategy_switches_by_regime():
    strategy = VolRegime0DTEStrategy()
    low_signal = strategy.generate_signals({"implied_move": 1.2}, "low_volatility")
    high_signal = strategy.generate_signals({"implied_move": 4.0}, "high_volatility")

    assert low_signal["structure"] == "iron_condor"
    assert high_signal["structure"] == "long_straddle"
    assert strategy.determine_entry(high_signal) is True
