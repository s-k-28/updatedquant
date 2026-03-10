"""Paper trading executor that simulates broker behavior without real capital."""

from __future__ import annotations

from dataclasses import dataclass

from src.execution.oms import ManagedOrder, OrderManager
from src.execution.pms import PositionManager


@dataclass
class PaperFill:
    order_id: str
    symbol: str
    side: str
    quantity: int
    fill_price: float
    commission: float


class PaperTradingExecutor:
    """Simulated execution and portfolio management for paper trading."""

    def __init__(self, *, commission_per_order: float = 1.0, slippage_bps: float = 2.0) -> None:
        self.commission_per_order = commission_per_order
        self.slippage_bps = slippage_bps
        self.oms = OrderManager()
        self.pms = PositionManager()
        self.fills: list[PaperFill] = []

    def place_order(self, order: ManagedOrder, *, market_price: float) -> PaperFill:
        """Submit and immediately fill marketable paper order."""
        self.oms.submit_order(order)

        slippage = market_price * (self.slippage_bps / 10_000.0)
        if order.side.lower() in {"buy", "long"}:
            fill_price = market_price + slippage
            signed_qty = order.quantity
        else:
            fill_price = market_price - slippage
            signed_qty = -order.quantity

        self.oms.mark_filled(order.order_id)
        self.pms.apply_fill(symbol=order.symbol, quantity=signed_qty, fill_price=fill_price)

        fill = PaperFill(
            order_id=order.order_id,
            symbol=order.symbol,
            side=order.side,
            quantity=order.quantity,
            fill_price=fill_price,
            commission=self.commission_per_order,
        )
        self.fills.append(fill)
        return fill

    def on_market_event(self, *, symbol: str, price: float) -> None:
        """Update mark-to-market prices for real-time paper P&L."""
        self.pms.mark_price(symbol=symbol, price=price)
