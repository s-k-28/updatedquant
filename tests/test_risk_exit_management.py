from src.risk.exit_management import (
    calculate_initial_stop,
    calculate_take_profit,
    should_time_exit,
    update_trailing_stop,
)


def test_initial_stop_and_take_profit_for_long():
    stop = calculate_initial_stop(entry_price=10.0, atr=1.0, side="long", atr_multiple=2.0)
    take_profit = calculate_take_profit(entry_price=10.0, stop_price=stop, side="long", reward_to_risk=1.5)

    assert stop == 8.0
    assert take_profit == 13.0


def test_update_trailing_stop_only_tightens():
    stop = update_trailing_stop(current_price=12.0, prior_stop=9.0, atr=1.0, side="long", trailing_multiple=1.5)
    assert stop == 10.5

    stop_2 = update_trailing_stop(current_price=11.0, prior_stop=10.5, atr=1.0, side="long", trailing_multiple=1.5)
    assert stop_2 == 10.5


def test_time_exit_trigger():
    assert should_time_exit(minutes_in_trade=361, max_minutes_in_trade=360) is True
    assert should_time_exit(minutes_in_trade=120, max_minutes_in_trade=360) is False
