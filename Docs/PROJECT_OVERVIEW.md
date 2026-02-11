# 🎯 Stock Prediction System - Project Overview

## What We're Building

An **autonomous 24/7 stock prediction system** that:
- Fetches real-time market data from multiple sources
- Analyzes price patterns using 3 independent signals
- Generates BUY/SELL/HOLD predictions every 5 minutes
- Learns and improves automatically based on performance
- Protects capital with multi-layer risk management
- Explains every decision with complete audit trail

---

## Why This Matters

**Problem:** Manual trading is slow, emotional, and error-prone.

**Solution:** Autonomous system that:
- Never sleeps (24/7 operation)
- Never panics (risk management)
- Never forgets (learns from every trade)
- Always explains (full transparency)

---

## How It Works (Simple Version)

```
Every 5 minutes during market hours:

1. FETCH DATA
   ├─ Get latest prices from Alpha Vantage
   ├─ Fallback to Yahoo Finance if needed
   └─ Store in database

2. CLEAN DATA
   ├─ Remove noise (false signals)
   ├─ Validate quality
   └─ Keep only meaningful moves

3. DETECT SIGNALS (3 independent analyses)
   ├─ Breakout: Did price break resistance/support?
   ├─ Momentum: Is trend accelerating? (RSI/MACD/ADX)
   └─ Volume: Is volume unusual?

4. CHECK MARKET CONTEXT
   ├─ Is market bullish/bearish/sideways?
   ├─ Boost signals aligned with trend
   └─ Reduce signals against trend

5. COMBINE SIGNALS
   ├─ Weight them: Breakout 40%, Momentum 35%, Volume 25%
   ├─ Calculate confidence (0-1)
   └─ Make decision: BUY/SELL/HOLD

6. APPLY RISK FILTERS
   ├─ Check stop loss (2 × ATR)
   ├─ Check reward/risk ratio (min 1.5:1)
   ├─ Check position size (1% risk per trade)
   └─ Reject if any filter fails

7. EXPLAIN & RECORD
   ├─ Show why we made this decision
   ├─ Log all data for audit trail
   └─ Store prediction in database

8. SEND TO API
   └─ External systems can consume predictions
```

---

## Daily Learning (After Market Close)

```
5:00 PM - PERFORMANCE TRACKING
├─ Compare predictions to actual outcomes
├─ Calculate: win rate, profit factor, Sharpe ratio
└─ Store metrics per signal type

5:30 PM - LEARNING ENGINE
├─ Analyze which signals performed best
├─ Update weights using Bayesian algorithm
├─ Apply regularization (prevent overfitting)
└─ Rollback if performance drops >20%

6:00 PM - AI ANALYZER
├─ Detect anomalies (win rate <30% or >80%)
├─ Suggest weight adjustments
├─ Generate daily report with alerts
└─ Store recommendations

6:30 PM - UPDATE MARKET REGIME
├─ Recalculate trend, volatility, strength
└─ Cache for tomorrow's 5-min cycles
```

---

## Architecture: Modular Monolith

**Why not microservices?**
- Single codebase = easier to maintain
- Direct function calls = faster than HTTP
- Shared database = ACID transactions
- Single Docker container = simple deployment
- Can evolve to microservices later if needed

**13 Independent Services:**

| # | Service | Purpose | Runs |
|---|---------|---------|------|
| 1 | Ingestion | Fetch data from APIs | Every 5 min |
| 2 | Noise Filter | Remove false signals | Every 5 min |
| 3 | Breakout | Detect resistance/support breaks | Every 5 min |
| 4 | Momentum | Detect trend acceleration | Every 5 min |
| 5 | Volume | Detect unusual volume | Every 5 min |
| 6 | Market Regime | Classify market condition | Daily (cached) |
| 7 | Confidence Engine | Combine signals → decision | Every 5 min |
| 8 | Risk Management | Validate trade safety | Every 5 min |
| 9 | Performance Tracking | Track prediction outcomes | Daily |
| 10 | Learning Engine | Update weights | Daily |
| 11 | News Sentiment | Extract sentiment from news | Every 15 min |
| 12 | AI Analyzer | Analyze trends & suggest improvements | Daily |
| 13 | Explainability | Generate explanations & audit trail | Real-time |
| 14 | Backtesting | Validate signals on historical data | On-demand |

---

## Risk Management (5 Layers)

```
Layer 1: NO-TRADE ZONES
├─ First 30 min of market open (too volatile)
├─ Last 30 min before close (too volatile)
├─ High volatility periods (ATR > 95th percentile)
└─ Major news events (earnings, Fed announcements)

Layer 2: STOP LOSS
├─ 2 × ATR below entry price
└─ Limits maximum loss per trade

Layer 3: REWARD/RISK RATIO
├─ Minimum 1.5:1 required
└─ Ensures profit potential > loss potential

Layer 4: POSITION SIZING
├─ 1% risk per trade (of total portfolio)
├─ Max 5% per symbol
└─ Max 20% total exposure

Layer 5: DAILY LOSS LIMITS
├─ Stop trading after 2% daily loss
├─ Alert at 1% loss
└─ Hard stop at 3% loss
```

---

## Self-Learning System

**How it improves:**

1. **Track Performance**
   - Win rate: % of profitable trades
   - Profit factor: gross profit / gross loss
   - Sharpe ratio: return / volatility

2. **Detect Problems**
   - Win rate drops below 30%?
   - Profit factor drops below 1.0?
   - Max drawdown exceeds 30%?

3. **Update Weights**
   - Increase weight of best-performing signals
   - Decrease weight of worst-performing signals
   - Apply regularization to prevent overfitting

4. **Validate Changes**
   - If performance improves → keep new weights
   - If performance degrades >20% → rollback to previous weights
   - Track all versions for audit trail

---

## Transparency & Audit Trail

Every prediction includes:

```json
{
  "prediction_id": "pred_12345",
  "symbol": "AAPL",
  "timestamp": "2024-01-15T10:30:00Z",
  "action": "BUY",
  "confidence": 0.78,
  
  "signal_breakdown": {
    "breakout": {"strength": 0.85, "weight": 0.40, "contribution": 0.34},
    "momentum": {"strength": 0.62, "weight": 0.35, "contribution": 0.22},
    "volume": {"strength": 0.71, "weight": 0.25, "contribution": 0.18}
  },
  
  "market_context": {
    "regime": "bullish",
    "regime_multiplier": 1.1,
    "trend_strength": 0.72
  },
  
  "risk_assessment": {
    "stop_loss": 98.50,
    "take_profit": 105.00,
    "reward_risk_ratio": 2.1,
    "position_size": "1% of portfolio",
    "status": "approved"
  },
  
  "audit_trail": {
    "weights_version": 42,
    "data_sources": ["alpha_vantage", "yahoo_finance"],
    "services_called": ["ingestion", "noise_filter", "breakout", "momentum", "volume", "regime", "confidence", "risk"],
    "execution_time_ms": 1250
  }
}
```

---

## Implementation Timeline

| Sprint | Duration | What | Status |
|--------|----------|------|--------|
| 0 | Week 1 | Database & Infrastructure | 📋 Planned |
| 1 | Week 2 | Project Skeleton | 📋 Planned |
| 2 | Week 3 | Noise Filter | 📋 Planned |
| 3 | Weeks 4-5 | Data Ingestion | 📋 Planned |
| 4 | Weeks 6-7 | Signal Services | 📋 Planned |
| 5 | Week 8 | Market Regime | 📋 Planned |
| 6 | Weeks 9-10 | Confidence Engine | 📋 Planned |
| 7 | Week 11 | Risk Management | 📋 Planned |
| 8 | Week 12 | Performance Tracking | 📋 Planned |
| 9 | Weeks 13-14 | Learning Engine | 📋 Planned |
| 10 | Weeks 15-16 | News Sentiment | 📋 Planned |
| 11 | Weeks 17-18 | AI Analyzer | 📋 Planned |
| 12 | Weeks 19-20 | Explainability | 📋 Planned |
| 13 | Weeks 21-22 | Backtesting | 📋 Planned |

**Total: 22 weeks (5.5 months)**

---

## Success Metrics

**Functionality:**
- ✓ All 13 services implemented
- ✓ 24/7 autonomous operation
- ✓ Predictions every 5 minutes
- ✓ Daily learning & improvement

**Quality:**
- ✓ 80%+ test coverage
- ✓ Zero linting warnings
- ✓ All tests passing

**Performance:**
- ✓ Prediction latency < 5 seconds
- ✓ API response time < 200ms
- ✓ Database queries < 100ms

**Reliability:**
- ✓ 99.9% uptime during market hours
- ✓ Graceful API failure handling
- ✓ Automatic error recovery

**Accuracy:**
- ✓ Win rate > 50%
- ✓ Profit factor > 1.5
- ✓ Sharpe ratio > 1.0
- ✓ Max drawdown < 20%

---

## Key Files to Follow

1. **SPRINT_PLAN.md** - Detailed sprint breakdown (what to build each week)
2. **IDEAL_SYSTEM_ARCHITECTURE_CORRECTED.md** - Technical architecture (how services connect)
3. **[13 Service Specs]** - Detailed specifications for each service

---

## Quick Start

1. **Understand the flow:** Read this document
2. **Understand the architecture:** Read IDEAL_SYSTEM_ARCHITECTURE_CORRECTED.md
3. **Understand the timeline:** Read SPRINT_PLAN.md
4. **Understand each service:** Read the specific service spec files
5. **Start building:** Begin with Sprint 0 (Database & Infrastructure)

---

## Questions?

- **What does the system do?** → Generates stock predictions every 5 minutes
- **How does it decide?** → Combines 3 signals with market context + risk filters
- **How does it improve?** → Learns from performance, updates weights daily
- **How is it safe?** → 5 layers of risk management + position sizing
- **How is it transparent?** → Complete audit trail for every decision
- **When is it ready?** → 22 weeks from start

---

**This is an enterprise-grade autonomous trading system designed for 24/7 operation with self-learning capabilities and complete transparency.**
