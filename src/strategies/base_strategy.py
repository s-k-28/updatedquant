"""Base strategy contract for QQQ 0DTE options strategies."""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseStrategy(ABC):
    """Abstract strategy interface for signal generation and risk sizing."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def generate_signals(self, data: dict[str, float], current_regime: str) -> dict[str, float | str]:
        """Generate strategy signal payload."""

    @abstractmethod
    def determine_entry(self, signal: dict[str, float | str]) -> bool:
        """Determine if entry conditions are met."""

    @abstractmethod
    def determine_exit(self, data: dict[str, float], position: dict[str, float]) -> bool:
        """Determine if exit conditions are met."""

    @abstractmethod
    def calculate_position_size(
        self,
        account_equity: float,
        risk_per_trade: float,
        stop_distance: float,
    ) -> int:
        """Calculate quantity for risk-bounded position sizing."""
