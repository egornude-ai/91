# SMI (Supreme Market Intelligence) — V4.2 Robustness Engine PRD

## Original Problem Statement
V4.2 Robustness Engine overhaul for the SMI trading application. V4.1 was functional but showed signs of overfitting (high Training WR, low Validation WR). V4.2 focuses on strict rolling-window validation, VPVR integration, liquidity pool filtering, ATR volatility gating, and comprehensive failure analysis.

## Architecture
- **Backend**: FastAPI (Python) — `/app/backend/server.py`
- **Frontend**: React — `/app/frontend/src/components/OptimizationReport.jsx`
- **Database**: MongoDB (for settings, trade history)
- **Data Source**: yfinance (primary), Binance US API (fallback for historical, primary for live dashboard)
- **Optimization**: 668 backtest configs × 3 rolling windows × 2 symbols

## User Personas
- Professional/private crypto trader
- Focus: BTC/USDT and ETH/USDT
- Needs: Signal accuracy, robustness validation, overfitting prevention

## Core Requirements (Static)
1. Rolling-Window Validator: 6-month data, 3 non-overlapping 60-day windows
2. Strict Pass Criteria: WR > 50% AND PF > 1.5 in ALL 3 windows
3. VPVR scoring: +1.0 HVN boost, -1.0 LVN penalty
4. Liquidity Pool hard filter: block entries within 1% of pools
5. ATR Volatility Filter: raise threshold to 3.5 in top/bottom 25%
6. Risk per trade: 1.5% of equity
7. Failure Analysis Log with trade-level reasons
8. Frontend: ROBUST badge, 3-window stats, non-robust candidates

## What's Been Implemented (2026-03-09)

### V4.2 Backend Changes
- **yfinance Data Source**: Added `fetch_yfinance_klines()` with symbol mapping (BTCUSDT→BTC-USD), 4h resampling, Binance fallback
- **Rolling-Window Validator**: 3 non-overlapping 60-day windows from 6-month data
- **Strict 3/3 Rule**: WR>50% AND PF>1.5 in ALL 3 windows
- **Non-Robust Diagnostic Cache**: Best non-robust config cached for display when 0/668 pass
- **Non-Robust Candidates**: Top 5 partial-pass configs with per-window breakdowns
- **VPVR**: HVN/LVN scoring (+1.0/-1.0)
- **Liquidity Pool Filter**: Blocks long entries within 1% of stop clusters
- **ATR Volatility Gate**: Raises threshold to 3.5 in extreme regimes
- **Failure Analysis Log**: Tags losing trades with reasons

### V4.2 Frontend Changes
- **ROBUST 3/3 Badge** / **X/3 Warning Badge**
- **Rolling Windows Table**: W1-W3 with PASS/FAIL
- **Non-Robust Candidates Section**: Top 5 partial-pass configs
- **Failure Log Display**: Tagged losing trades

### Testing: 100% pass (backend, frontend, integration)

## Backlog
### P1 — Walk-forward optimization, Monte Carlo simulation, CSV export
### P2 — Multi-timeframe expansion, cross-asset correlation, live tracking, alerts
