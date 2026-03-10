"""Order management system for generic and broker-specific order lifecycle."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ManagedOrder:
    order_id: str
    symbol: str
    side: str
    quantity: int
    order_type: str
    status: str = "new"
    limit_price: float | None = None


class OrderManager:
    """Translate generic orders and maintain lifecycle state."""

    def __init__(self) -> None:
        self.orders: dict[str, ManagedOrder] = {}

    def submit_order(self, order: ManagedOrder) -> None:
        if order.order_id in self.orders:
            raise ValueError(f"Duplicate order id: {order.order_id}")
        order.status = "submitted"
        self.orders[order.order_id] = order

    def modify_order(self, *, order_id: str, quantity: int | None = None, limit_price: float | None = None) -> ManagedOrder:
        order = self.orders[order_id]
        if order.status in {"filled", "canceled", "rejected"}:
            raise RuntimeError("Cannot modify terminal order state.")
        if quantity is not None:
            order.quantity = quantity
        if limit_price is not None:
            order.limit_price = limit_price
        order.status = "modified"
        return order

    def cancel_order(self, order_id: str) -> ManagedOrder:
        order = self.orders[order_id]
        if order.status in {"filled", "canceled"}:
            return order
        order.status = "canceled"
        return order

    def mark_filled(self, order_id: str) -> ManagedOrder:
        order = self.orders[order_id]
        order.status = "filled"
        return order

    def mark_rejected(self, order_id: str, reason: str) -> ManagedOrder:
        order = self.orders[order_id]
        order.status = f"rejected:{reason}"
        return order
