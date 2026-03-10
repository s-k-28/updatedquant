"""Core event-driven backtesting engine for QQQ 0DTE strategies."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Event:
    """Base event type used by the event queue."""

    event_type: str
    timestamp: str


@dataclass
class MarketEvent(Event):
    """Incoming market data event."""

    symbol: str
    price: float
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class SignalEvent(Event):
    """Strategy-generated signal event."""

    symbol: str
    direction: str
    confidence: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class OrderEvent(Event):
    """Portfolio-generated order event."""

    symbol: str
    direction: str
    quantity: int
    order_type: str = "market"


@dataclass
class FillEvent(Event):
    """Execution fill event with fees and slippage."""

    symbol: str
    direction: str
    quantity: int
    fill_price: float
    commission: float
    slippage: float


class EventQueue:
    """FIFO event queue for event-driven processing."""

    def __init__(self) -> None:
        self._queue: deque[Event] = deque()

    def put(self, event: Event) -> None:
        self._queue.append(event)

    def get(self) -> Event:
        return self._queue.popleft()

    def empty(self) -> bool:
        return len(self._queue) == 0


class DataHandler:
    """Abstract-like iterator over market events."""

    def stream_next(self) -> MarketEvent | None:
        raise NotImplementedError


class ListDataHandler(DataHandler):
    """Simple in-memory market event provider for tests and local runs."""

    def __init__(self, market_events: list[MarketEvent]) -> None:
        self._events = market_events
        self._index = 0

    def stream_next(self) -> MarketEvent | None:
        if self._index >= len(self._events):
            return None
        event = self._events[self._index]
        self._index += 1
        return event


class OrderExecutor:
    """Simulated order execution with slippage and commission."""

    def __init__(self, *, commission_per_order: float = 1.0, slippage_bps: float = 2.0) -> None:
        self.commission_per_order = commission_per_order
        self.slippage_bps = slippage_bps

    def execute(self, order: OrderEvent, market_price: float) -> FillEvent:
        slip_amount = market_price * (self.slippage_bps / 10_000.0)
        if order.direction.lower().startswith("buy") or order.direction.lower().startswith("long"):
            fill_price = market_price + slip_amount
        else:
            fill_price = market_price - slip_amount

        return FillEvent(
            event_type="FILL",
            timestamp=order.timestamp,
            symbol=order.symbol,
            direction=order.direction,
            quantity=order.quantity,
            fill_price=fill_price,
            commission=self.commission_per_order,
            slippage=slip_amount,
        )


class Portfolio:
    """Portfolio state and order generation for strategy signals."""

    def __init__(self, *, initial_cash: float = 100_000.0, trade_size: int = 1) -> None:
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.trade_size = trade_size
        self.position = 0
        self.last_price = 0.0
        self.equity_curve: list[float] = []
        self.fills: list[FillEvent] = []

    def on_signal(self, signal: SignalEvent) -> OrderEvent | None:
        if signal.direction == "flat":
            return None
        direction = "buy" if signal.direction in {"long", "long_call", "buy"} else "sell"
        return OrderEvent(
            event_type="ORDER",
            timestamp=signal.timestamp,
            symbol=signal.symbol,
            direction=direction,
            quantity=self.trade_size,
            order_type="market",
        )

    def on_fill(self, fill: FillEvent) -> None:
        signed_qty = fill.quantity if fill.direction == "buy" else -fill.quantity
        self.position += signed_qty
        self.cash -= (signed_qty * fill.fill_price * 100.0)
        self.cash -= fill.commission
        self.last_price = fill.fill_price
        self.fills.append(fill)
        self._mark_to_market(fill.fill_price)

    def on_market(self, market_event: MarketEvent) -> None:
        self.last_price = market_event.price
        self._mark_to_market(market_event.price)

    def _mark_to_market(self, price: float) -> None:
        equity = self.cash + (self.position * price * 100.0)
        self.equity_curve.append(equity)


class Backtester:
    """Main event-driven backtester orchestrator."""

    def __init__(
        self,
        *,
        data_handler: DataHandler,
        strategy: Any,
        portfolio: Portfolio,
        executor: OrderExecutor,
    ) -> None:
        self.data_handler = data_handler
        self.strategy = strategy
        self.portfolio = portfolio
        self.executor = executor
        self.events = EventQueue()

    def run(self) -> dict[str, Any]:
        """Run event loop to completion and return summary stats."""
        while True:
            market = self.data_handler.stream_next()
            if market is None:
                break
            self.events.put(market)

            while not self.events.empty():
                event = self.events.get()

                if isinstance(event, MarketEvent):
                    self.portfolio.on_market(event)
                    signal_payload = self.strategy.generate_signals(
                        {
                            "price": event.price,
                            "orb_high": event.payload.get("orb_high", event.price),
                            "orb_low": event.payload.get("orb_low", event.price),
                            "atr": event.payload.get("atr", 1.0),
                            "implied_move": event.payload.get("implied_move", 0.0),
                        },
                        event.payload.get("regime", "unknown"),
                    )
                    signal = SignalEvent(
                        event_type="SIGNAL",
                        timestamp=event.timestamp,
                        symbol=event.symbol,
                        direction=str(signal_payload.get("direction", "flat")),
                        confidence=float(signal_payload.get("confidence", 0.0)),
                        metadata=signal_payload,
                    )
                    self.events.put(signal)

                elif isinstance(event, SignalEvent):
                    order = self.portfolio.on_signal(event)
                    if order is not None:
                        self.events.put(order)

                elif isinstance(event, OrderEvent):
                    fill = self.executor.execute(order=event, market_price=self.portfolio.last_price)
                    self.events.put(fill)

                elif isinstance(event, FillEvent):
                    self.portfolio.on_fill(event)

        return {
            "ending_cash": self.portfolio.cash,
            "final_position": self.portfolio.position,
            "fills": len(self.portfolio.fills),
            "equity_points": len(self.portfolio.equity_curve),
        }
