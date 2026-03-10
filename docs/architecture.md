# Architecture Notes and Assumptions

## Runtime and environment

- **Python version:** Python 3.11+ target for modern typing and ecosystem support.
- **Virtual environment:** Use `python -m venv .venv` for deterministic local dependency isolation.
- **Configuration strategy:** lightweight dotenv-style loader (similar to `python-dotenv`) where shell environment variables override `.env` values.

## Configuration contract

The following variables are part of the initial baseline:

- `DATABASE_URL` (computed from DB parts)
- `API_KEY`
- `LOG_LEVEL`
- `DATA_DIR`
- Supporting DB fields: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

## Data pipeline architecture

- `src/data/ingestion.py` defines `MarketDataSource` and concrete local-CSV adapters for QQQ, Nasdaq futures, and mega-cap tech.
- `src/data/preprocessing.py` provides pandas-oriented transformations:
  - missing value handling (interpolate / forward-fill)
  - IQR outlier detection
  - timestamp normalization
  - OHLCV resampling
- `src/data/database.py` provides SQLAlchemy ORM models for:
  - `qqq_price_volume`
  - `nasdaq_futures_context`
  - `mega_cap_tech_leadership`
- `src/data/storage.py` adds persistence helpers for idempotent upsert and analytical retrieval.

## Logging design

- Centralized logger utility at `src/utils/logger.py`.
- JSON structured output for easier ingestion into log pipelines.
- Dual handlers:
  - Console stream for local ops and container logs.
  - Rotating file handler (`data/logs/updatedquant.log`) for persistent local diagnostics.

## Database choice and schema rationale

- **Database:** PostgreSQL selected for strong time-series support, indexing flexibility, and ecosystem maturity.
- **Indexing:** timestamp-first indexes optimized for descending time-window queries and composite index on `(symbol, event_ts)` for context lookups.

## Production-quality foundations

- Centralized, typed settings object with deterministic environment parsing.
- Structured JSON logging with consistent envelope fields.
- Data ingestion abstraction that can swap local CSV inputs for live APIs later.
- Unit and integration-style tests validating ingestion behavior, preprocessing rules, and duplicate-safe storage logic.


## Feature engineering assumptions

- Default lookbacks reflect common intraday practice: ATR 14, HV 20, RSI 14, ROC 10, MACD (12, 26, 9).
- Mega-cap leadership defaults to equal-weight aggregation across AAPL, MSFT, NVDA, AMZN, META, TSLA.
- IV rank/percentile defaults to a 252-session lookback proxy.
- Volatility compression/expansion is inferred from Bollinger width vs Keltner width relationships.


## Alpha modeling assumptions

- **Target variable:** binary `target_up` label where `1` indicates next-bar upward move and `0` indicates non-upward move.
- **Baseline features:** VWAP deviation, RSI, and ORB-style directional context (when available).
- **Ensemble feature set:** expands baseline to include volatility, liquidity, momentum, and leadership features.
- **Initial hyperparameters:** logistic max_iter=500; random forest depth-limited with minimum leaf constraints; gradient boosting with conservative learning rate to reduce overfitting risk.
- **Overfitting controls:** use train/validation splits, monitor precision/recall stability, and keep model complexity bounded before production deployment.


## Strategy engine assumptions

- **Market open handling:** ORB logic assumes a precomputed opening range (`orb_high`, `orb_low`) from initial session bars.
- **Regime confidence usage:** strategy switching requires minimum confidence to avoid frequent churn.
- **Alpha interaction:** orchestrator consumes alpha probability as a directional confidence gate for trend strategies.
- **Risk model:** position sizing uses account-equity and risk-per-trade budget with stop-distance normalization.
- **Overfitting control:** keep regime thresholds simple and stable before introducing data-mined parameter optimization.


## Risk management assumptions

- **Capital definition:** account equity is mark-to-market liquid capital used for risk-per-trade budgets.
- **Stop-loss model:** ATR-derived stops are approximations and should be calibrated to option liquidity/slippage.
- **Take-profit model:** default reward-to-risk uses fixed multiples, with optional trailing updates as trade evolves.
- **Alert thresholds:** drawdown, exposure, and open-position limits are operator-defined and treated as hard controls.
- **Emergency stop behavior:** emergency flag implies no new entries and forced flattening workflow by execution layer.


## Backtesting assumptions

- **Data granularity:** current engine assumes bar-level event input (e.g., 1-minute bars) rather than full tick-by-tick microstructure.
- **Order types:** market orders are simulated by default with configurable slippage in basis points and fixed per-order commission.
- **Simulation realism:** fills use deterministic slippage/fee rules; partial fills and queue priority are out-of-scope for the initial baseline.
- **Performance metrics:** risk-adjusted metrics are computed from equity-step returns and intended for relative strategy comparison, not audited reporting.
- **Robustness testing:** Monte Carlo and sensitivity checks are used to detect fragility before production deployment.


## Execution system assumptions

- **Brokerage APIs:** live executor assumes a brokerage client adapter that supports submit/cancel semantics and order-status payloads.
- **Data providers:** realtime feed uses a provider-agnostic publisher model; websocket/provider adapters can wrap this interface.
- **Security model:** API keys should be injected via environment variables/secrets managers and never hard-coded in source.
- **Paper realism:** paper execution models deterministic slippage/commission; venue microstructure and latency are simplified.
- **Operational safety:** rejected/canceled states are explicit in OMS to support resilient reconciliation and alerting workflows.


## Continuous learning assumptions

- **Retraining frequency:** baseline cadence is daily retraining after market close with holdout validation.
- **Model versioning:** artifacts are version-tagged and stored immutably for reproducible rollback.
- **Monitoring thresholds:** accuracy and drift thresholds are configurable operational controls.
- **Deployment modes:** active, shadow, or AB-style rollout can be used before full promotion.
- **Auto-rollback:** deployment manager can revert to previous stable model on degradation alerts.


## Execution visibility assumptions

- A lightweight HTML trade panel is generated locally to provide an operator-visible location for BUY/SELL actions.
- The panel is intended as an execution control surface prototype; production use should add authentication and audit logging.
