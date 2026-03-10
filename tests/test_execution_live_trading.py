from src.execution.live_trading import LiveTradingExecutor
from src.execution.oms import ManagedOrder


class FakeBrokerClient:
    def submit_order(self, payload):
        return {"broker_order_id": "br-1", "status": "submitted"}

    def cancel_order(self, broker_order_id):
        return {"broker_order_id": broker_order_id, "status": "canceled"}


class RejectingBrokerClient:
    def submit_order(self, payload):
        return {"broker_order_id": "br-x", "status": "rejected", "reason": "insufficient_buying_power"}

    def cancel_order(self, broker_order_id):
        return {"status": "canceled"}


def test_live_executor_submit_cancel_and_fill_updates_pms():
    executor = LiveTradingExecutor(brokerage_client=FakeBrokerClient())
    order = ManagedOrder(order_id="o-live", symbol="QQQ", side="buy", quantity=1, order_type="market")

    submit = executor.place_order(order)
    cancel = executor.cancel_order(order_id="o-live", broker_order_id=submit.broker_order_id)
    executor.on_fill(symbol="QQQ", side="buy", quantity=1, fill_price=500.0)

    assert submit.status == "submitted"
    assert cancel.status == "canceled"
    assert executor.pms.positions["QQQ"].quantity == 1


def test_live_executor_handles_rejection():
    executor = LiveTradingExecutor(brokerage_client=RejectingBrokerClient())
    order = ManagedOrder(order_id="o-rej", symbol="QQQ", side="buy", quantity=1, order_type="market")

    result = executor.place_order(order)
    assert result.status == "rejected"
    assert "rejected" in executor.oms.orders["o-rej"].status
