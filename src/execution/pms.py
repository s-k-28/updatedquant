"""Position management and mark-to-market P&L tracking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Position:
    symbol: str
    quantity: int
    average_price: float
    last_price: float

    @property
    def market_value(self) -> float:
        return self.quantity * self.last_price * 100.0

    @property
    def unrealized_pnl(self) -> float:
        return self.quantity * (self.last_price - self.average_price) * 100.0


class PositionManager:
    """Track open positions and update mark-to-market values."""

    def __init__(self) -> None:
        self.positions: dict[str, Position] = {}

    def apply_fill(self, *, symbol: str, quantity: int, fill_price: float) -> None:
        """Apply fill to position book, updating weighted average entry."""
        existing = self.positions.get(symbol)
        if existing is None:
            self.positions[symbol] = Position(symbol=symbol, quantity=quantity, average_price=fill_price, last_price=fill_price)
            return

        new_qty = existing.quantity + quantity
        if new_qty == 0:
            self.positions.pop(symbol)
            return

        weighted_cost = (existing.average_price * existing.quantity) + (fill_price * quantity)
        average_price = weighted_cost / new_qty
        self.positions[symbol] = Position(symbol=symbol, quantity=new_qty, average_price=average_price, last_price=fill_price)

    def mark_price(self, *, symbol: str, price: float) -> None:
        """Update last traded price used for mark-to-market."""
        if symbol in self.positions:
            position = self.positions[symbol]
            self.positions[symbol] = Position(
                symbol=position.symbol,
                quantity=position.quantity,
                average_price=position.average_price,
                last_price=price,
            )

    def total_unrealized_pnl(self) -> float:
        return sum(position.unrealized_pnl for position in self.positions.values())

    def total_market_value(self) -> float:
        return sum(position.market_value for position in self.positions.values())
