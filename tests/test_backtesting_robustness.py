from src.backtesting.robustness import (
    monte_carlo_resample_returns,
    monte_carlo_shuffle_trades,
    sensitivity_analysis,
)


def test_monte_carlo_resample_returns_count():
    outcomes = monte_carlo_resample_returns([0.01, -0.02, 0.005], n_simulations=25, seed=7)
    assert len(outcomes) == 25


def test_monte_carlo_shuffle_trades_count():
    outcomes = monte_carlo_shuffle_trades([100, -50, 80, -20], n_simulations=20, seed=11)
    assert len(outcomes) == 20


def test_sensitivity_analysis_sorted_descending():
    grid = {"a": [1, 2], "b": [10, 20]}

    def evaluator(params):
        return params["a"] * 2 + params["b"]

    results = sensitivity_analysis(parameter_grid=grid, evaluator=evaluator)

    assert len(results) == 4
    assert results[0]["score"] >= results[-1]["score"]
