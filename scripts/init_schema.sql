-- Initial PostgreSQL schema for QQQ 0DTE market and context data.

CREATE TABLE IF NOT EXISTS qqq_price_volume (
    id BIGSERIAL PRIMARY KEY,
    event_ts TIMESTAMPTZ NOT NULL,
    open NUMERIC(12, 4) NOT NULL,
    high NUMERIC(12, 4) NOT NULL,
    low NUMERIC(12, 4) NOT NULL,
    close NUMERIC(12, 4) NOT NULL,
    volume BIGINT NOT NULL,
    vwap NUMERIC(12, 4),
    source VARCHAR(32) NOT NULL DEFAULT 'primary_feed',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_qqq_price_volume_event_ts
    ON qqq_price_volume (event_ts DESC);

CREATE TABLE IF NOT EXISTS nasdaq_futures_context (
    id BIGSERIAL PRIMARY KEY,
    event_ts TIMESTAMPTZ NOT NULL,
    symbol VARCHAR(16) NOT NULL,
    last_price NUMERIC(12, 4) NOT NULL,
    bid NUMERIC(12, 4),
    ask NUMERIC(12, 4),
    spread NUMERIC(12, 4),
    session VARCHAR(16) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_nasdaq_futures_context_symbol_ts
    ON nasdaq_futures_context (symbol, event_ts DESC);

CREATE TABLE IF NOT EXISTS mega_cap_tech_leadership (
    id BIGSERIAL PRIMARY KEY,
    event_ts TIMESTAMPTZ NOT NULL,
    ticker VARCHAR(8) NOT NULL,
    last_price NUMERIC(12, 4) NOT NULL,
    pct_change NUMERIC(8, 4) NOT NULL,
    rel_strength_score NUMERIC(8, 4) NOT NULL,
    is_leader BOOLEAN NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (event_ts, ticker)
);

CREATE INDEX IF NOT EXISTS idx_mega_cap_tech_leadership_ts
    ON mega_cap_tech_leadership (event_ts DESC);

CREATE INDEX IF NOT EXISTS idx_mega_cap_tech_leadership_is_leader
    ON mega_cap_tech_leadership (is_leader, event_ts DESC);
