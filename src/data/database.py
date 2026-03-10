"""SQLAlchemy database setup and ORM models for market data storage."""

from __future__ import annotations

import importlib


if importlib.util.find_spec("sqlalchemy") is None:
    Base = None
    SessionLocal = None
    engine = None
else:
    from sqlalchemy import BIGINT, BOOLEAN, NUMERIC, TIMESTAMP, VARCHAR, BigInteger, Column, DateTime, Index, UniqueConstraint, create_engine, func
    from sqlalchemy.orm import declarative_base, sessionmaker

    Base = declarative_base()

    class QQQPriceVolume(Base):
        __tablename__ = "qqq_price_volume"

        id = Column(BigInteger, primary_key=True, autoincrement=True)
        event_ts = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
        open = Column(NUMERIC(12, 4), nullable=False)
        high = Column(NUMERIC(12, 4), nullable=False)
        low = Column(NUMERIC(12, 4), nullable=False)
        close = Column(NUMERIC(12, 4), nullable=False)
        volume = Column(BIGINT, nullable=False)
        vwap = Column(NUMERIC(12, 4), nullable=True)
        source = Column(VARCHAR(32), nullable=False, default="primary_feed")
        created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    class NasdaqFuturesContext(Base):
        __tablename__ = "nasdaq_futures_context"

        id = Column(BigInteger, primary_key=True, autoincrement=True)
        event_ts = Column(TIMESTAMP(timezone=True), nullable=False)
        symbol = Column(VARCHAR(16), nullable=False)
        last_price = Column(NUMERIC(12, 4), nullable=False)
        bid = Column(NUMERIC(12, 4), nullable=True)
        ask = Column(NUMERIC(12, 4), nullable=True)
        spread = Column(NUMERIC(12, 4), nullable=True)
        session = Column(VARCHAR(16), nullable=False)
        created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

        __table_args__ = (Index("idx_nasdaq_futures_context_symbol_ts", "symbol", "event_ts"),)

    class MegaCapTechLeadership(Base):
        __tablename__ = "mega_cap_tech_leadership"

        id = Column(BigInteger, primary_key=True, autoincrement=True)
        event_ts = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
        ticker = Column(VARCHAR(8), nullable=False)
        last_price = Column(NUMERIC(12, 4), nullable=False)
        pct_change = Column(NUMERIC(8, 4), nullable=False)
        rel_strength_score = Column(NUMERIC(8, 4), nullable=False)
        is_leader = Column(BOOLEAN, nullable=False)
        created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

        __table_args__ = (
            UniqueConstraint("event_ts", "ticker", name="uq_mega_cap_tech_leadership_event_ts_ticker"),
            Index("idx_mega_cap_tech_leadership_is_leader", "is_leader", "event_ts"),
        )

    def get_engine(database_url: str):
        return create_engine(database_url, future=True)

    def create_session_factory(database_url: str):
        target_engine = get_engine(database_url)
        return sessionmaker(bind=target_engine, autoflush=False, autocommit=False, future=True)


def assert_sqlalchemy_available() -> None:
    """Raise an actionable error when sqlalchemy is unavailable."""
    if Base is None:
        raise RuntimeError("sqlalchemy is required for database ORM operations. Install project dependencies first.")
