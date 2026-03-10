"""Market data ingestion interfaces and CSV-backed source implementations."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


def _require_pandas():
    import importlib

    if importlib.util.find_spec("pandas") is None:
        raise RuntimeError("pandas is required for ingestion functions. Install project dependencies first.")
    return importlib.import_module("pandas")


class MarketDataSource(ABC):
    """Abstract market data source contract."""

    def __init__(self, source_name: str, csv_path: str) -> None:
        self.source_name = source_name
        self.csv_path = Path(csv_path)

    @abstractmethod
    def fetch_data(self):
        """Fetch raw data from provider and return a pandas DataFrame."""

    @abstractmethod
    def save_data(self, destination_path: str) -> None:
        """Persist fetched data to disk for traceability."""


class CSVMarketDataSource(MarketDataSource):
    """Base class for local CSV simulation of live market feeds."""

    def fetch_data(self):
        pd = _require_pandas()
        if not self.csv_path.exists():
            raise FileNotFoundError(f"Missing CSV source for {self.source_name}: {self.csv_path}")
        frame = pd.read_csv(self.csv_path)
        frame.attrs["source_name"] = self.source_name
        return frame

    def save_data(self, destination_path: str) -> None:
        frame = self.fetch_data()
        output_path = Path(destination_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output_path, index=False)


class QQQDataSource(CSVMarketDataSource):
    """QQQ intraday data source."""

    def __init__(self, csv_path: str = "data/samples/qqq_intraday.csv") -> None:
        super().__init__("qqq", csv_path)


class NasdaqFuturesDataSource(CSVMarketDataSource):
    """Nasdaq futures intraday data source."""

    def __init__(self, csv_path: str = "data/samples/nq_intraday.csv") -> None:
        super().__init__("nasdaq_futures", csv_path)


class MegaCapTechDataSource(CSVMarketDataSource):
    """Mega-cap tech intraday data source."""

    def __init__(self, csv_path: str = "data/samples/aapl_intraday.csv") -> None:
        super().__init__("mega_cap_tech", csv_path)
