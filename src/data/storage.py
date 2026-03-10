"""Storage layer functions for persisting and querying cleaned data."""

from __future__ import annotations

from typing import Any

from src.data.database import assert_sqlalchemy_available


def _require_pandas():
    import importlib

    if importlib.util.find_spec("pandas") is None:
        raise RuntimeError("pandas is required for storage functions. Install project dependencies first.")
    return importlib.import_module("pandas")


def upsert_dataframe(session, model_class, frame, *, unique_columns: list[str]) -> int:
    """Upsert rows from a pandas DataFrame into a SQLAlchemy model table."""
    assert_sqlalchemy_available()

    inserted_or_updated = 0
    for row in frame.to_dict(orient="records"):
        filters = {key: row[key] for key in unique_columns}
        existing = session.query(model_class).filter_by(**filters).one_or_none()
        if existing is None:
            session.add(model_class(**row))
            inserted_or_updated += 1
            continue

        for key, value in row.items():
            setattr(existing, key, value)
        inserted_or_updated += 1

    session.commit()
    return inserted_or_updated


def fetch_table_as_dataframe(session, model_class, *, limit: int = 1000, order_column: str = "event_ts"):
    """Fetch table rows into pandas DataFrame for downstream analytics."""
    assert_sqlalchemy_available()
    pd = _require_pandas()

    column_attr = getattr(model_class, order_column)
    rows = session.query(model_class).order_by(column_attr.desc()).limit(limit).all()
    payload: list[dict[str, Any]] = []
    for item in rows:
        payload.append({column.name: getattr(item, column.name) for column in model_class.__table__.columns})
    return pd.DataFrame(payload)
