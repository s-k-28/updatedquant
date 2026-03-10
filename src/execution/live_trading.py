"""Live trading executor wrapper for brokerage API integrations."""

from __future__ import annotations

from dataclasses import dataclass

from src.execution.oms import ManagedOrder, OrderManager
from src.execution.pms import PositionManager


class BrokerageClientProtocol:
    """Minimal brokerage API protocol required by LiveTradingExecutor."""

    def submit_order(self, payload: dict) -> dict:
        raise NotImplementedError

    def cancel_order(self, broker_order_id: str) -> dict:
        raise NotImplementedError


@dataclass
class LiveOrderResult:
    order_id: str
    broker_order_id: str
    status: str


class LiveTradingExecutor:
    """Handle live order placement/modification/cancel with robust errors."""

    def __init__(self, *, brokerage_client: BrokerageClientProtocol) -> None:
        self.brokerage_client = brokerage_client
        self.oms = OrderManager()
        self.pms = PositionManager()

    def place_order(self, order: ManagedOrder) -> LiveOrderResult:
        self.oms.submit_order(order)
        payload = {
            "client_order_id": order.order_id,
            "symbol": order.symbol,
            "side": order.side,
            "quantity": order.quantity,
            "order_type": order.order_type,
            "limit_price": order.limit_price,
        }
        try:
            response = self.brokerage_client.submit_order(payload)
            broker_order_id = str(response.get("broker_order_id", order.order_id))
            status = str(response.get("status", "submitted"))
            if status == "rejected":
                self.oms.mark_rejected(order.order_id, reason=str(response.get("reason", "broker_rejected")))
            else:
                self.oms.orders[order.order_id].status = status
            return LiveOrderResult(order_id=order.order_id, broker_order_id=broker_order_id, status=status)
        except Exception as exc:  # deliberate runtime protection around external API calls
            self.oms.mark_rejected(order.order_id, reason="exception")
            raise RuntimeError(f"Broker submit failed: {exc}") from exc

    def cancel_order(self, *, order_id: str, broker_order_id: str) -> LiveOrderResult:
        try:
            response = self.brokerage_client.cancel_order(broker_order_id)
            status = str(response.get("status", "canceled"))
            self.oms.cancel_order(order_id)
            return LiveOrderResult(order_id=order_id, broker_order_id=broker_order_id, status=status)
        except Exception as exc:  # deliberate runtime protection around external API calls
            raise RuntimeError(f"Broker cancel failed: {exc}") from exc

    def on_fill(self, *, symbol: str, side: str, quantity: int, fill_price: float) -> None:
        signed_qty = quantity if side.lower() in {"buy", "long"} else -quantity
        self.pms.apply_fill(symbol=symbol, quantity=signed_qty, fill_price=fill_price)
