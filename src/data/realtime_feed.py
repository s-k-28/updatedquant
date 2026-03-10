"""Realtime market data feed abstraction and simple provider adapter."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass
class MarketEvent:
    """Normalized real-time market event."""

    timestamp: str
    symbol: str
    price: float
    source: str


class RealtimeDataFeed:
    """Realtime feed wrapper that publishes MarketEvents to subscribers."""

    def __init__(self, *, provider_name: str, symbols: Iterable[str]) -> None:
        self.provider_name = provider_name
        self.symbols = list(symbols)
        self._subscribers: list[Callable[[MarketEvent], None]] = []
        self._connected = False

    def connect(self) -> None:
        """Simulate provider connection lifecycle."""
        self._connected = True

    def disconnect(self) -> None:
        """Close provider connection."""
        self._connected = False

    @property
    def is_connected(self) -> bool:
        return self._connected

    def subscribe(self, callback: Callable[[MarketEvent], None]) -> None:
        """Register callback to receive market events."""
        self._subscribers.append(callback)

    def publish_tick(self, *, timestamp: str, symbol: str, price: float) -> MarketEvent:
        """Create and dispatch a normalized market event to subscribers."""
        if not self._connected:
            raise RuntimeError("RealtimeDataFeed must be connected before publishing ticks.")
        if symbol not in self.symbols:
            raise ValueError(f"Symbol {symbol} is not configured for this feed.")

        event = MarketEvent(timestamp=timestamp, symbol=symbol, price=price, source=self.provider_name)
        for callback in self._subscribers:
            callback(event)
        return event
