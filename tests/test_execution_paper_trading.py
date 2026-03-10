from src.execution.oms import ManagedOrder
from src.execution.paper_trading import PaperTradingExecutor


def test_paper_trading_executor_fills_and_updates_position():
    executor = PaperTradingExecutor(commission_per_order=1.0, slippage_bps=2.0)
    order = ManagedOrder(order_id="o1", symbol="QQQ", side="buy", quantity=2, order_type="market")

    fill = executor.place_order(order, market_price=500.0)
    executor.on_market_event(symbol="QQQ", price=501.0)

    assert fill.fill_price > 500.0
    assert executor.oms.orders["o1"].status == "filled"
    assert executor.pms.positions["QQQ"].quantity == 2
    assert executor.pms.total_unrealized_pnl() > 0
