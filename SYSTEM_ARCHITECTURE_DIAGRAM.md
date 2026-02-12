# 🏗️ System Architecture Diagram

## Complete System Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    AUTONOMOUS STOCK PREDICTION SYSTEM                       │
│                         (Modular Monolith)                                  │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                          EXTERNAL DATA SOURCES                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │ Alpha Vantage    │  │ Yahoo Finance    │  │ Polygon.io       │         │
│  │ (Primary)        │  │ (Backup)         │  │ (Tertiary)       │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                             │
│  ┌──────────────────┐  ┌──────────────────┐                               │
│  │ NewsAPI          │  │ Finnhub          │                               │
│  │ (News)           │  │ (News + Sentiment)                               │
│  └──────────────────┘  └──────────────────┘                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    [1] INGESTION SERVICE                                    │
│                  (Multi-source with Fallback)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • Fetch from multiple sources                                       │  │
│  │ • Circuit breaker pattern (prevent cascading failures)              │  │
│  │ • Rate limiting (respect API limits)                                │  │
│  │ • Idempotency (no duplicate data)                                   │  │
│  │ • Data validation                                                   │  │
│  │ • Parallel processing (4 workers)                                   │  │
│  │ • Retry logic with exponential backoff                              │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Output: prices_raw table (raw price data)                                │
│          news_raw table (news data)                                       │
│          failed_jobs table (error tracking)                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    [2] NOISE FILTER SERVICE                                 │
│                  (Statistical Filtering)                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • Statistical filter (% threshold)                                  │  │
│  │ • Outlier detection (z-score + IQR)                                 │  │
│  │ • Volume confirmation                                               │  │
│  │ • Trend confirmation                                                │  │
│  │ • Adaptive thresholds (per stock)                                   │  │
│  │ • Confidence scoring (0-1)                                          │  │
│  │ • Caching layer (Redis)                                             │  │
│  │ • Batch processing (1000+ symbols)                                  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Input: prices_raw table                                                  │
│  Output: filtered_moves table (60-80% of raw moves)                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│              [3] SIGNAL SERVICES (Parallel Execution)                       │
│                                                                             │
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────┐ │
│  │ BREAKOUT SERVICE     │  │ MOMENTUM SERVICE     │  │ VOLUME ANOMALY   │ │
│  ├──────────────────────┤  ├──────────────────────┤  ├──────────────────┤ │
│  │ • Resistance/Support │  │ • RSI (14)           │  │ • Volume spikes  │ │
│  │ • Adaptive clustering│  │ • MACD               │  │ • Accumulation   │ │
│  │ • Break magnitude    │  │ • ADX (14)           │  │ • Distribution   │ │
│  │ • Strength scoring   │  │ • Multi-indicator    │  │ • Price corr.    │ │
│  │                      │  │ • Safe calculation   │  │ • Strength score │ │
│  └──────────────────────┘  └──────────────────────┘  └──────────────────┘ │
│                                                                             │
│  Input: filtered_moves table                                              │
│  Output: signals table (3 signal types)                                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                [4] MARKET REGIME SERVICE (Daily)                            │
│                  (Market Context Analysis)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • Trend detection (SMA 20/50)                                       │  │
│  │ • Volatility calculation (ATR 14)                                   │  │
│  │ • Trend strength (ADX 14)                                           │  │
│  │ • Support/Resistance levels                                         │  │
│  │ • Regime classification (bullish/bearish/sideways)                  │  │
│  │ • Confidence scoring                                                │  │
│  │ • Regime multiplier (0.5-1.5)                                       │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Input: prices_raw table                                                  │
│  Output: market_regime table (cached daily)                               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                [5] CONFIDENCE ENGINE & ORCHESTRATOR                         │
│                  (Decision Making)                                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • Combine signals (Breakout 40%, Momentum 35%, Volume 25%)          │  │
│  │ • Apply regime multiplier                                           │  │
│  │ • Calculate confidence (0-1)                                        │  │
│  │ • Make BUY/SELL/HOLD decision                                       │  │
│  │ • Handle service failures gracefully                                │  │
│  │ • Batch processing                                                  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Input: signals table + market_regime table                               │
│  Output: predictions table (BUY/SELL/HOLD with confidence)                │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                [6] RISK MANAGEMENT SERVICE                                  │
│                  (Risk Filtering)                                          │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • No-trade zones (opening/closing 30 min)                           │  │
│  │ • Stop loss calculation (ATR-based)                                 │  │
│  │ • Reward/risk ratio validation (min 1.5:1)                          │  │
│  │ • Position sizing (1% risk per trade)                               │  │
│  │ • Daily loss limits (2% stop, 3% hard stop)                         │  │
│  │ • High volatility detection                                         │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Input: predictions table                                                 │
│  Output: validated predictions (approved or rejected)                     │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│              [7] EXPLAINABILITY SERVICE (Real-time)                         │
│                  (Transparency & Audit Trail)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │ • Signal contribution breakdown                                     │  │
│  │ • Weight values used                                                │  │
│  │ • Decision reasoning                                                │  │
│  │ • Audit trail logging                                               │  │
│  │ • Complete JSON explanation                                         │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Input: All intermediate data                                             │
│  Output: explainability_audit_trail table                                 │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    [8] API LAYER                                            │
│                  (External Consumers)                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  GET /api/predictions/{symbol}                                            │
│  GET /api/explanations/{prediction_id}                                    │
│  GET /api/health/ingestion                                                │
│  GET /api/analysis/dashboard                                              │
│  POST /api/backtest/run                                                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    DAILY BATCH JOBS (After Market Close)                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  5:00 PM IST: [8] PERFORMANCE TRACKING SERVICE                             │
│               • Match predictions to actual outcomes                       │
│               • Calculate metrics per signal                               │
│               → signal_performance table                                   │
│                                                                             │
│  5:30 PM IST: [9] LEARNING ENGINE                                          │
│               • Bayesian weight updates                                    │
│               • L2 regularization                                          │
│               • Drift detection                                            │
│               → signal_weights table (versioned)                           │
│                                                                             │
│  6:00 PM IST: [10] AI ANALYZER                                             │
│               • Trend analysis                                             │
│               • Anomaly detection                                          │
│               • Recommendations                                            │
│               → analyzer_reports table                                     │
│                                                                             │
│  6:30 PM IST: [4] MARKET REGIME UPDATE                                     │
│               • Update regime for next day                                 │
│               → market_regime table                                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    ON-DEMAND SERVICES                                       │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  [11] NEWS SENTIMENT SERVICE (Every 15 minutes)                            │
│       • Sentiment extraction                                               │
│       • Impact scoring                                                     │
│       → signals table (news type)                                          │
│                                                                             │
│  [12] BACKTESTING SERVICE (On-demand)                                      │
│       • Historical replay                                                  │
│       • Performance metrics                                                │
│       • Signal validation                                                  │
│       → backtest_runs table                                                │
│                                                                             │
│  [13] MONITORING & DASHBOARDS (Continuous)                                 │
│       • Prometheus metrics                                                 │
│       • Grafana dashboards                                                 │
│       • Health checks                                                      │
│       • Alert rules                                                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE                                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │ PostgreSQL 15    │  │ Redis 7          │  │ Prometheus       │         │
│  │ (Database)       │  │ (Caching)        │  │ (Metrics)        │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                             │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│  │ Grafana          │  │ Docker           │  │ APScheduler      │         │
│  │ (Dashboards)     │  │ (Containerization)  (Job Scheduling)  │         │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘         │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
REAL-TIME PIPELINE (Every 5 Minutes)
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  Ingestion → Noise Filter → Signal Services (parallel)                     │
│                                ↓                                            │
│                          Market Regime (cached)                             │
│                                ↓                                            │
│                        Confidence Engine                                    │
│                                ↓                                            │
│                        Risk Management                                      │
│                                ↓                                            │
│                        Explainability (parallel)                            │
│                                ↓                                            │
│                            Predictions                                      │
│                                ↓                                            │
│                            API Layer                                        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

DAILY BATCH (After Market Close)
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  Performance Tracking → Learning Engine → AI Analyzer                      │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

PARALLEL SERVICES
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  News Sentiment (every 15 min)                                             │
│  Backtesting (on-demand)                                                   │
│  Monitoring (continuous)                                                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Service Dependency Graph

```
                    External APIs
                    (Alpha Vantage, Yahoo, etc.)
                           ↓
                    Ingestion Service
                           ↓
                    Noise Filter Service
                           ↓
        ┌───────────────────┼───────────────────┐
        ↓                   ↓                   ↓
    Breakout Service   Momentum Service   Volume Service
        ↓                   ↓                   ↓
        └───────────────────┼───────────────────┘
                           ↓
                    Market Regime Service
                           ↓
                    Confidence Engine
                           ↓
                    Risk Management Service
                           ↓
                    Explainability Service
                           ↓
                        API Layer
```

---

## Database Schema Relationships

```
prices_raw (Ingestion)
    ↓ (filtered by)
filtered_moves (Noise Filter)
    ↓ (analyzed by)
signals (Signal Services)
    ↓ (combined by)
predictions (Confidence Engine)
    ↓ (validated by)
risk_validated_predictions (Risk Management)
    ↓ (explained by)
explainability_audit_trail (Explainability)
    ↓ (tracked by)
signal_performance (Performance Tracking)
    ↓ (learned from)
signal_weights (Learning Engine)
    ↓ (analyzed by)
analyzer_reports (AI Analyzer)

market_regime (Market Regime Service)
    ↓ (used by)
predictions (Confidence Engine)

news_raw (Ingestion)
    ↓ (analyzed by)
signals (News Sentiment Service)

failed_jobs (Ingestion)
    ↓ (tracked by)
monitoring_dashboard (Monitoring)
```

---

## Execution Timeline (IST)

```
09:15 - Market Open
    ↓
09:15-15:30 - Every 5 minutes:
    • Ingestion Service fetches data
    • Noise Filter processes data
    • Signal Services generate signals
    • Market Regime provides context
    • Confidence Engine makes predictions
    • Risk Management validates
    • Explainability generates audit trail
    • API serves predictions
    ↓
15:30 - Market Close
    ↓
17:00 - Performance Tracking (5:00 PM)
    • Match predictions to outcomes
    • Calculate metrics
    ↓
17:30 - Learning Engine (5:30 PM)
    • Update weights
    • Detect drift
    ↓
18:00 - AI Analyzer (6:00 PM)
    • Generate reports
    • Recommendations
    ↓
18:30 - Market Regime Update (6:30 PM)
    • Update for next day
```

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Docker Container                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │   Python Application                                                │  │
│  │  (All 13 services + API)                                            │  │
│  │                                                                     │  │
│  │  Port 8000: FastAPI                                                │  │
│  │  Port 5432: PostgreSQL (external)                                  │  │
│  │  Port 6379: Redis (external)                                       │  │
│  │  Port 9090: Prometheus (external)                                  │  │
│  │  Port 3000: Grafana (external)                                     │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

EXTERNAL SERVICES
├─ PostgreSQL 15 (database)
├─ Redis 7 (caching)
├─ Prometheus (metrics)
└─ Grafana (dashboards)
```

---

## Summary

✅ **Linear Data Flow:** Ingestion → Filter → Signals → Confidence → Risk → Explainability  
✅ **No Circular Dependencies:** Clean hierarchy  
✅ **Parallel Processing:** Signal services run in parallel  
✅ **Daily Batch Jobs:** Performance tracking, learning, analysis  
✅ **Modular Services:** Each service independent and testable  
✅ **Clear Ownership:** Each service owns specific tables  
✅ **IST Timezone:** All operations in IST (UTC+5:30)  
✅ **Production Ready:** Docker, monitoring, health checks  

---

**Status:** ✅ ARCHITECTURE IS SOUND AND WELL-DESIGNED
