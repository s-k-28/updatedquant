<div align="center">

# updatedquant

**An intraday quant trading research platform for QQQ 0DTE options, built end to end in Python.**

Market data flows in, gets cleaned and engineered into features, classified into volatility and trend regimes, routed to the best-fit strategy by an orchestrator, sized and stopped by a risk layer, and executed through a paper or live order management stack. The whole loop is covered by an event-driven backtester, ML model monitoring with auto-rollback, and 26 test files.

[![Python](https://img.shields.io/badge/python-3.11+-blue?style=flat-square)](https://www.python.org/)
[![pandas](https://img.shields.io/badge/pandas-2.2+-150458?style=flat-square)](https://pandas.pydata.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4+-F7931E?style=flat-square)](https://scikit-learn.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-red?style=flat-square)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-schema-4169E1?style=flat-square)](https://www.postgresql.org/)
[![tests](https://img.shields.io/badge/tests-26_files_/_53_cases-brightgreen?style=flat-square)](tests/)
[![pytest](https://img.shields.io/badge/pytest-8.0+-0A9EDC?style=flat-square)](https://docs.pytest.org/)

</div>

## What it does

updatedquant is a full research-to-execution pipeline for intraday QQQ 0DTE options strategies. It is not a single script that prints a backtest number. Every stage of a real trading system exists as its own module with its own tests:

- **Data**: CSV-simulated feeds for QQQ, Nasdaq futures, and mega-cap tech, a realtime tick feed with pub/sub subscribers, pandas preprocessing (missing values, IQR outliers, OHLCV resampling), and a PostgreSQL storage layer with SQLAlchemy ORM models and idempotent upserts.
- **Signals**: intraday features (ATR, historical volatility, VWAP deviation, RSI, MACD, ROC), market context features (mega-cap leadership, IV rank and percentile, Bollinger vs Keltner squeeze detection), and regime classifiers for volatility and trend.
- **Strategies**: an Opening Range Breakout strategy and a volatility-regime strategy, coordinated by an orchestrator that picks the best fit for the current regime and alpha-model confidence.
- **ML**: pluggable directional alpha models (logistic regression, random forest, gradient boosting), a retraining pipeline with temporal holdout, a deployment manager with rollback, and a monitor that watches accuracy, PnL attribution, and data or concept drift.
- **Risk and execution**: fixed-fraction and ATR-adjusted position sizing, trailing stops that never loosen, portfolio drawdown and VaR monitoring with an emergency stop, and an OMS/PMS execution stack shared by paper and live executors.
- **Validation**: an event-driven backtester with commission and slippage modeling, performance metrics (Sharpe, Sortino, max drawdown, profit factor), and robustness tools (Monte Carlo resampling, trade shuffling, parameter sensitivity grids).

## Architecture

```
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│    Data Sources     │     │    Preprocessing     │     │      Features       │
│  QQQ / NQ / megacap │────►│  missing values, IQR │────►│ ATR, HV, VWAP, RSI, │
│  CSV + realtime feed│     │  outliers, resampling│     │ MACD, IV rank,      │
└─────────────────────┘     └──────────┬───────────┘     │ leadership, squeeze │
                                       │                 └──────────┬──────────┘
                                       ▼                            │
                            ┌──────────────────────┐                ▼
                            │  Storage (Postgres)  │     ┌─────────────────────┐
                            │  SQLAlchemy ORM +    │     │  Regime Classifiers │
                            │  idempotent upserts  │     │  volatility + trend │
                            └──────────────────────┘     └──────────┬──────────┘
                                                                    │
              ┌─────────────────────────────────────────────────────┘
              ▼
┌─────────────────────────┐     ┌───────────────────────────────────────────┐
│  Strategy Orchestrator  │◄────│  Alpha Model (P(up))                      │
│  ORB 0DTE / vol regime  │     │  logistic / RF / GB                       │
└───────────┬─────────────┘     │  retrain ─► deploy ─► monitor ─► rollback │
            │ signal            └───────────────────────────────────────────┘
            ▼
┌─────────────────────────┐     ┌───────────────────────────────────────────┐
│      Risk Layer         │     │  Backtesting                              │
│  position sizing, exits,│     │  event engine ─► performance metrics      │
│  portfolio monitor, VaR,│     │  ─► robustness (Monte Carlo, param grids) │
│  emergency stop         │     └───────────────────────────────────────────┘
└───────────┬─────────────┘
            ▼
┌─────────────────────────────────────────────┐     ┌─────────────────────┐
│  Execution                                  │────►│  Trade Panel (HTML) │
│  OMS lifecycle ─► paper / live executor     │     │  + JSON logging     │
│  ─► PMS mark-to-market P&L                  │     └─────────────────────┘
└─────────────────────────────────────────────┘
```

## How it works

**Regime classification** (`src/regimes/classifiers.py`). The `VolatilityRegimeClassifier` scores the latest bar's ATR and Bollinger band width against their own baselines: a blended score above 1.2 means high volatility, below 0.8 means low, with a confidence value attached. The `TrendRegimeClassifier` combines RSI with price slope over a lookback window to label uptrend, downtrend, or ranging.

**Strategies** (`src/strategies/`). Both implement the `BaseStrategy` contract (signal generation, entry, exit, sizing). `ORB0DTEStrategy` trades breakouts above or below the opening range, attaching an ATR-scaled stop and a 2R take-profit to every signal. `VolRegime0DTEStrategy` adapts the option structure to the regime: iron condor in low volatility, long straddle in high volatility, small delta-neutral otherwise. The `StrategyOrchestrator` routes each decision: strong volatility regimes go to the vol strategy, confirmed trends with alpha probability at or above 0.5 go to ORB, and ORB is the fallback.

**Alpha model and the ML loop** (`src/models/`, `src/ml/`). Directional classifiers predict next-move direction from engineered features behind a shared `BaseAlphaModel` interface, evaluated on accuracy, precision, recall, and F1. The retraining pipeline retrains on a temporally ordered train/holdout split (no shuffle leakage) and pickles the artifact. `ModelDeploymentManager` loads versioned artifacts, deploys them in active or shadow mode, and can roll back to the prior version. The model monitor tracks live accuracy, PnL attribution, data drift (feature mean shift), and concept drift (error rate); a `performance_degradation` alert triggers automatic rollback via `maybe_auto_rollback`.

**Risk** (`src/risk/`). Position sizing converts a fixed fraction of equity into contract counts using stop distance or ATR multiples, capped by max-contract and total-exposure limits. Exit management computes ATR-based initial stops, trailing stops that only ever tighten, reward-to-risk take-profits, and time-based exits for 0DTE decay. The portfolio monitor computes delta-equivalent gross exposure, realtime drawdown, max drawdown, and 95% VaR, and flips an emergency stop when drawdown or exposure breaches a threshold.

**Backtesting** (`src/backtesting/`). A classic event-driven engine: market events stream through a FIFO queue, producing signal, order, and fill events in turn. The executor models commissions and basis-point slippage, the portfolio marks equity to market on every bar, and the performance module turns the equity curve and trade PnLs into Sharpe, Sortino, drawdown, win rate, and profit factor. Robustness tools bootstrap returns, shuffle trade order to stress the equity path, and sweep parameter grids.

**Execution** (`src/execution/`). `OrderManager` owns the order lifecycle (submitted, modified, filled, canceled, rejected) and `PositionManager` tracks weighted-average entries and mark-to-market P&L. `PaperTradingExecutor` fills orders instantly with simulated slippage; `LiveTradingExecutor` wraps any brokerage client that implements a minimal submit/cancel protocol, with rejection handling around the API boundary.

## Quickstart

```bash
git clone https://github.com/s-k-28/updatedquant.git
cd updatedquant
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# configure environment (DB settings, log level, API key)
cp .env.example .env

# run the test suite (26 files, 53 cases)
pytest

# initialize the PostgreSQL schema (optional, for the storage layer)
psql -d updatedquant -f scripts/init_schema.sql

# train a directional alpha model from a feature CSV
python scripts/train_model.py \
  --data data/features.csv \
  --model ensemble_rf \
  --features atr,rsi,vwap_deviation,macd \
  --target target_up \
  --artifact models/alpha_model.pkl

# boot the service (loads settings, configures structured JSON logging)
python -m src.main

# render the local HTML trade execution panel
python scripts/render_trade_panel.py
```

Sample intraday CSVs for QQQ, NQ futures, and AAPL live in `data/samples/` so the ingestion and feature layers work out of the box.

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Data wrangling | pandas |
| ML models | scikit-learn (logistic regression, random forest, gradient boosting) |
| Storage | PostgreSQL via SQLAlchemy 2.0 + psycopg2 |
| Testing | pytest, pytest-cov |
| Logging | stdlib logging with a custom JSON formatter and rotating files |
| UI | dependency-free generated HTML trade panel |

## Project structure

```
updatedquant/
├── src/
│   ├── config/         # env-driven settings with .env loader
│   ├── data/           # ingestion, preprocessing, realtime feed, ORM, storage
│   ├── features/       # intraday + market context feature engineering
│   ├── regimes/        # volatility and trend regime classifiers
│   ├── strategies/     # base contract, ORB, vol regime, orchestrator
│   ├── models/         # alpha model interfaces and classifiers
│   ├── ml/             # retraining pipeline, deployment manager, monitor
│   ├── risk/           # position sizing, exit management, portfolio monitor
│   ├── execution/      # OMS, PMS, paper and live executors
│   ├── backtesting/    # event engine, performance metrics, robustness
│   ├── ui/             # HTML trade panel generator
│   └── utils/          # structured JSON logging
├── scripts/            # train_model.py, init_schema.sql, render_trade_panel.py
├── tests/              # 26 test files covering every module
├── data/samples/       # QQQ, NQ, AAPL intraday sample CSVs
└── docs/               # architecture notes
```

## Lineage

This is the second generation of the project. The first, [s-k-28/quant](https://github.com/s-k-28/quant), was a QQQ 0DTE pipeline skeleton that sketched the shape of the system. updatedquant is the fuller rebuild: the same thesis, but with regime classification, strategy orchestration, the ML retrain/deploy/monitor loop, a real risk layer, an execution stack, and a test suite behind every module.

## Disclaimer

This is an educational research project. Nothing here is investment advice, and none of the strategies have been validated on live capital. Trading 0DTE options carries substantial risk of loss. Do your own research.
