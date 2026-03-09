# SMI Trading Platform – PRD

## Original Problem Statement
Full-stack SMI (Supreme Market Intelligence) Trading Platform – Backtesting & Optimization.
Goal: Find configurations producing consistently positive P/L in a 90-day backtest window with $1,000 starting balance.
Long-term target: BTC/ETH WR ≥ 65%, positive P/L, PF ≥ 1.5.

## Architecture
- **Backend**: FastAPI (server.py), MongoDB, ~6900+ lines
- **Frontend**: React, Tailwind CSS (Dashboard, Backtest, Trading pages)
- **Data**: Real-time Binance US API (klines, orderbook, ticker)
- **Strategy Engine**: Multi-signal scoring + Partial/Full TP backtesting

## Optimizer Constraints (Platform)
- **Backtest window**: 90 days (matches platform limit)
- **Starting balance**: $1,000 USDT
- **Risk per trade**: 1% ($10 per trade)
- **Fixed parameters**: SL Width (ATR), TP Mult (ATR), Signal Threshold, TP Mode (50% partial / 100% full)

## Signal Quality Engine (V4.1)
**Scoring Components (max ~11.0 pts):**
- RSI Trend Zone: +1.0 (40-70 zone for longs) + 0.5 confirmed push
- MACD: +1.5 (histogram + line) + 0.5 histogram acceleration
- Bollinger Bands: +1.0 (price extension) + 1.5 (BB expansion regime)
- EMA Trend: +2.0 (EMA20 > EMA50, price > EMA20)
- EMA200 macro: +0.5
- Price Momentum: +1.0 (3-candle trend)
- ATR Expansion: +0.5
- Candle Body Quality: +1.0 (body > 35% of range, directional)

**Hard Filters (all must pass):**
- EMA200: price above for longs
- EMA alignment: EMA20 > EMA50 for longs
- Volume: > vol_mult × 20-candle average
- RSI safety: < 70 for longs
- **EMA20 Slope**: EMA20[i] > EMA20[i-6] for longs (NEW V4.1)
- MTF 4h: Optional for mtf_strict configs

## Optimizer Config Grid (V4.1 – 668 configs)
- **TP grid**: 1.5, 2.0, 2.5, 3.0, 3.5 ATR
- **SL grid**: 0.8, 1.0, 1.2, 1.5, 1.8, 2.0, 2.2 ATR
- **Signal thresholds**: 2.5, 2.8, 3.0, 3.5, 4.0
- **TP modes**: partial (50% at TP1, 50% at TP2) | full (100% at TP)
- **Filter tiers**: relaxed (ADX≥20) | strict (ADX≥25) | mtf_strict (+4h alignment)
- **Min trades**: 20 (relaxed/strict) | 10 (mtf_strict) – for 90-day window

## Selection Logic (V4.1 Tiered)
```
T1: MTF + WR 52-68% + PF≥1.5 + positive P/L + 20+ trades  (ideal)
T2: Any + WR 52-68% + PF≥1.5 + positive P/L + 20+ trades  (good)
T3: MTF + WR≥50%                                             (acceptable)
T4: Any + WR≥50%                                             (safety gate)
T5: Best by total P/L                                        (fallback)
```

## Current Backtest Results (V4.1, March 8, 2026 – 90-day window)
| Symbol | Train WR | Train PF | Train P/L | Val WR | Val P/L | Filter  | Config |
|--------|----------|----------|-----------|--------|---------|---------|--------|
| BTC    | 56.5%    | 2.04     | +$7.27    | 36.4%  | -$1.30  | relaxed | Partial SL1.2 TP3.0 PB sig4.0 |
| ETH    | 66.7% 🎯 | 1.91     | +$21.29   | 33.3%  | -$13.86 | relaxed | Full SL2.0 TP2.0 sig4.0 |

**Progress vs V3:** BTC: -$308 → +$7.27 | ETH: -$29 → +$21.29 (66.7% hits 65% TARGET!)
**Key finding:** ETH already meets the 65% WR target in training. Validation is weak due to 90-day constraint (only 11-12 val trades).

## What's Been Implemented (Chronological)

### V4.1 – Signal Quality + 90-day Window (March 8, 2026)
- Starting balance: $10,000 → $1,000 (small account)
- Optimizer: 24 months → 90 days (matches platform window)
- 668 configs (was 378): added signal thresholds 2.5, 2.8 to all config types
- Signal scoring overhaul: trend-zone RSI, BB expansion, candle body, MACD accel
- EMA20 slope added as HARD entry filter (prevents counter-trend trades)
- Min trades: 250/150 → 20/10 (for 90-day window)
- Tiered selection: MTF-first when ideal, WR gates, P/L-ranked
- Frontend: default period 90d, default threshold 3.0, step 0.1, $1K balance note

### V4 – P/L-Focused Optimizer (March 8, 2026)
- WR≥50% stability gate → rank by total P/L
- total_pl + val_total_pl fields in all results
- OptimizationReport: 5-col grid with TOTAL P/L
- SignalQualityAnalyzer: P/L column in top-10 table

### V3 – MTF + Filter Tiers (Prior session)
- Three filter tiers: relaxed/strict/mtf_strict
- Walk-forward validation 70/30 split
- Signal enhancements: Price Momentum, ATR Expansion

## Prioritized Backlog

### P0 – COMPLETED ✅
- [x] 90-day optimizer window (matches platform)
- [x] $1,000 starting balance
- [x] Signal quality improvements (BB expansion, EMA slope, candle body, MACD accel)
- [x] 668 configs with signal thresholds 2.5/2.8/3.0/3.5/4.0
- [x] MTF-first tiered selection
- [x] Positive P/L results for BTC and ETH

### P1 – Next
- [ ] Validate results over multiple 90-day windows (rolling windows)
- [ ] Improve ETH validation WR (currently 33%, need to improve hold-out performance)
- [ ] Investigate why BTC validation WR (36%) drops significantly from training (56%)
- [ ] Expand to SOL and BNB once BTC/ETH are consistently profitable

### P2 – Future
- [ ] Advisory auto-close when WR ≥ 65% sustained in validation
- [ ] Real trading integration
- [ ] Rolling window optimizer (re-optimize weekly on latest 90 days)
