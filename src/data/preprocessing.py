"""Pandas-based preprocessing utilities for market data quality controls."""

from __future__ import annotations

from typing import Iterable


def _require_pandas():
    import importlib

    if importlib.util.find_spec("pandas") is None:
        raise RuntimeError("pandas is required for preprocessing functions. Install project dependencies first.")
    return importlib.import_module("pandas")


def handle_missing_values(frame, *, strategy: str = "interpolate"):
    """Handle missing values via interpolation or forward fill."""
    if strategy not in {"interpolate", "ffill"}:
        raise ValueError("strategy must be 'interpolate' or 'ffill'")

    if strategy == "interpolate":
        return frame.interpolate(method="linear").ffill().bfill()
    return frame.ffill().bfill()


def detect_outliers_iqr(frame, numeric_columns: Iterable[str], *, iqr_multiplier: float = 1.5):
    """Return boolean mask where rows contain outliers by IQR rule."""
    pd = _require_pandas()

    mask = pd.Series(False, index=frame.index)
    for column in numeric_columns:
        q1 = frame[column].quantile(0.25)
        q3 = frame[column].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - iqr_multiplier * iqr
        upper = q3 + iqr_multiplier * iqr
        mask = mask | frame[column].lt(lower) | frame[column].gt(upper)
    return mask


def convert_timestamp_column(frame, column: str, *, utc: bool = True):
    """Convert a column to pandas datetime type."""
    pd = _require_pandas()

    result = frame.copy()
    result[column] = pd.to_datetime(result[column], utc=utc)
    return result


def resample_ohlcv(frame, *, timestamp_col: str, freq: str = "1min"):
    """Resample OHLCV data to a target interval."""
    working = convert_timestamp_column(frame, timestamp_col)
    indexed = working.set_index(timestamp_col)

    aggregation_map = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
    }
    existing = {key: value for key, value in aggregation_map.items() if key in indexed.columns}
    return indexed.resample(freq).agg(existing).dropna(how="all").reset_index()
