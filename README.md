# updatedquant

Foundational architecture for a high-frequency quantitative trading platform targeting QQQ 0DTE options workflows.

## Project structure

- `src/` core application modules
- `src/data/` ingestion, preprocessing, database ORM, and storage utilities
- `src/features/` intraday + market-context feature engineering utilities
- `data/` local runtime data (logs, CSV fixtures)
- `config/` static configuration artifacts
- `tests/` unit and integration-style tests
- `notebooks/` research notebooks
- `docs/` architecture and operational docs
- `scripts/` SQL and automation scripts
- `models/` model-related code/assets
- `strategies/` trading logic
- `backtests/` backtesting engine + runs
- `risk/` risk controls and policy logic

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
pytest
python -m src.main
```

## Data pipeline modules

- `src/data/ingestion.py`: abstract `MarketDataSource` + CSV-backed `QQQDataSource`, `NasdaqFuturesDataSource`, `MegaCapTechDataSource`
- `src/data/preprocessing.py`: missing-value handling, outlier detection, timestamp conversion, and OHLCV resampling helpers
- `src/data/database.py`: SQLAlchemy ORM model definitions and session factory helpers
- `src/data/storage.py`: table upsert and retrieval helpers with duplicate prevention

## Database schema

Run schema bootstrap script:

```bash
psql "$DATABASE_URL" -f scripts/init_schema.sql
```

For design rationale and assumptions, see `docs/architecture.md`.


## Feature engineering modules

- `src/features/intraday_features.py`: ATR, historical volatility, VWAP + deviation, RSI, MACD, ROC
- `src/features/market_context_features.py`: mega-cap leadership factor, IV rank/percentile, Bollinger vs Keltner volatility regime detection


## Alpha modeling

- `src/models/alpha_model.py`: `BaseAlphaModel`, `LogisticRegressionAlphaModel`, and `EnsembleAlphaModel` implementations for directional up/down prediction.
- `scripts/train_model.py`: command-line training pipeline to load engineered features from CSV, fit a selected model, evaluate in-sample metrics, and serialize the artifact.


## Strategy engine

- `src/regimes/classifiers.py`: volatility and trend regime classifiers used to contextualize deployment.
- `src/strategies/base_strategy.py`: abstract strategy interface for signals, entries/exits, and risk sizing.
- `src/strategies/orb_strategy.py`: opening range breakout implementation for directional 0DTE setups.
- `src/strategies/vol_regime_strategy.py`: volatility-adaptive structure selection (condor/straddle).
- `src/strategies/orchestrator.py`: selects active strategy from regime + alpha confidence inputs.


## Risk management

- `src/risk/position_sizing.py`: fixed-fraction and ATR-adjusted contract sizing plus exposure limit checks.
- `src/risk/exit_management.py`: ATR-based initial stop, trailing stop updates, take-profit targets, and time exits.
- `src/risk/portfolio_monitor.py`: exposure, drawdown, VaR, open-position metrics, emergency stop triggers, and alert generation.


## Backtesting and evaluation

- `src/backtesting/engine.py`: event classes, queue, simulated execution, portfolio accounting, and orchestrated event loop.
- `src/backtesting/performance.py`: Sharpe/Sortino, max drawdown, win rate, profit factor, and plot-ready equity/drawdown/returns data.
- `src/backtesting/robustness.py`: Monte Carlo return resampling, trade-sequence shuffling, and parameter sensitivity analysis.


## Execution system

- `src/data/realtime_feed.py`: provider-agnostic realtime feed that normalizes and publishes market events.
- `src/execution/paper_trading.py`: paper trading executor for simulated fills and portfolio state updates.
- `src/execution/live_trading.py`: live broker integration wrapper with submit/cancel/fill handling and error protection.
- `src/execution/oms.py`: order lifecycle manager translating generic order intent to managed states.
- `src/execution/pms.py`: position manager for open positions and real-time mark-to-market P&L.


## Continuous learning and monitoring

- `src/ml/retraining_pipeline.py`: automated retraining workflow with holdout evaluation and artifact persistence.
- `src/ml/model_monitor.py`: live accuracy/P&L attribution monitoring with data and concept drift alerts.
- `src/ml/model_deployment.py`: model deployment manager with version activation and rollback support.


## Visual trade execution

- Run `python scripts/render_trade_panel.py` to generate `data/trade_panel.html`.
- Open `data/trade_panel.html` in a browser to visually see where to execute BUY/SELL trade actions.
- The panel explicitly maps trade actions to execution code paths (`PaperTradingExecutor` / `LiveTradingExecutor`).
