from src.execution.oms import ManagedOrder, OrderManager
from src.execution.pms import PositionManager


def test_order_manager_lifecycle():
    oms = OrderManager()
    order = ManagedOrder(order_id="ord-1", symbol="QQQ", side="buy", quantity=1, order_type="limit", limit_price=500.0)

    oms.submit_order(order)
    assert oms.orders["ord-1"].status == "submitted"

    oms.modify_order(order_id="ord-1", quantity=2, limit_price=501.0)
    assert oms.orders["ord-1"].quantity == 2

    oms.cancel_order("ord-1")
    assert oms.orders["ord-1"].status == "canceled"


def test_position_manager_mark_to_market():
    pms = PositionManager()
    pms.apply_fill(symbol="QQQ", quantity=1, fill_price=500.0)
    pms.mark_price(symbol="QQQ", price=505.0)

    assert pms.total_market_value() == 50_500.0
    assert pms.total_unrealized_pnl() == 500.0
