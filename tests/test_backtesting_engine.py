from src.backtesting.engine import (
    Backtester,
    ListDataHandler,
    MarketEvent,
    OrderExecutor,
    Portfolio,
)


class TestStrategy:
    def generate_signals(self, data, current_regime):
        if data["price"] > data["orb_high"]:
            return {"direction": "long", "confidence": 0.8}
        return {"direction": "flat", "confidence": 0.0}


def test_backtester_runs_event_loop_with_execution():
    events = [
        MarketEvent(event_type="MARKET", timestamp="2026-01-01T09:30:00Z", symbol="QQQ", price=500.0, payload={"orb_high": 501.0}),
        MarketEvent(event_type="MARKET", timestamp="2026-01-01T09:31:00Z", symbol="QQQ", price=503.0, payload={"orb_high": 501.0}),
    ]

    backtester = Backtester(
        data_handler=ListDataHandler(events),
        strategy=TestStrategy(),
        portfolio=Portfolio(initial_cash=100_000.0, trade_size=1),
        executor=OrderExecutor(commission_per_order=1.0, slippage_bps=2.0),
    )

    result = backtester.run()

    assert result["fills"] >= 1
    assert result["equity_points"] >= 2
    assert result["final_position"] >= 1
