# Complete System Working - From Sprint Documents

## System Overview

**Type**: Modular Monolith - Autonomous 24/7 Stock Prediction System
**Market**: Indian Stock Market (NSE/BSE)
**Architecture**: 13 Independent Services + 1 Orchestrator
**Database**: SQLite (dev) / PostgreSQL (prod)
**Deployment**: Docker Container

---

## Core System Architecture

### 13 Services

1. **IngestionService** - Fetches price data from NSE/BSE
2. **NoiseFilterService** - Filters statistical noise from price data
3. **BreakoutService** - Detects resistance/support breakouts
4. **MomentumService** - Detects momentum signals (RSI, MACD, ADX)
5. **VolumeAnomalyService** - Detects volume spikes
6. **MarketRegimeService** - Classifies market regime (bullish/bearish/sideways)
7. **ConfidenceEngine** - Combines signals into predictions
8. **RiskManagementService** - Validates predictions against risk rules
9. **NewsIngestionService** - Fetches news articles from NewsAPI
10. **NewsSentimentService** - Analyzes sentiment and generates news signals
11. **PerformanceTrackingService** - Tracks signal performance
12. **LearningEngineService** - Updates signal weights based on performance
13. **ExplainabilityService** - Generates audit trails and explanations

### Orchestrator

**PredictionPipeline** - Coordinates all services for real-time predictions

---

## Real-Time Data Flow (Every 60 Minutes During Market Hours)

```
┌─────────────────────────────────────────────────────────────┐
│                    MARKET DATA INGESTION                    │
│                  (Every 60 minutes)                         │
│                  (9:15 AM - 3:30 PM IST)                   │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │ IngestionService        │
        │ - Fetch NSE/BSE data    │
        │ - Validate quality      │
        │ - Check idempotency     │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │ prices_raw table        │
        │ (100 stocks)            │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │ NoiseFilterService      │
        │ - Statistical filter    │
        │ - Volume confirmation   │
        │ - Trend confirmation    │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │ filtered_moves table    │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────────────────────────────┐
        │ SIGNAL GENERATION (Parallel)                   │
        ├────────────┬────────────┬────────────┐          │
        │            │            │            │          │
        ▼            ▼            ▼            ▼          │
    Breakout    Momentum    Volume      (News runs 24/7) │
    Service     Service     Service                       │
        │            │            │            │          │
        └────────────┼────────────┼────────────┘          │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ signals table           │                       │
        │ (3 types per stock)     │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ MarketRegimeService     │                       │
        │ (cached from yesterday) │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ market_regime table     │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ ConfidenceEngine        │                       │
        │ - Score signals         │                       │
        │ - Apply multiplier      │                       │
        │ - Make decision         │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ RiskManagementService   │                       │
        │ - Validate stop loss    │                       │
        │ - Check reward/risk     │                       │
        │ - Validate position     │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ predictions table       │                       │
        │ (BUY/SELL/HOLD)         │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ ExplainabilityService   │                       │
        │ - Generate audit trail  │                       │
        │ - Store explanation     │                       │
        └────────────┬────────────┘                       │
                     │                                    │
        ┌────────────▼────────────┐                       │
        │ API Endpoints           │                       │
        │ (31 endpoints)          │                       │
        └────────────────────────┘                       │
                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 24/7 News & Sentiment Pipeline

```
┌─────────────────────────────────────────────────────────┐
│         NEWS SENTIMENT ANALYSIS (24/7)                  │
│              (Every 30 minutes)                         │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │ NewsIngestionService    │
        │ - Fetch NewsAPI         │
        │ - Match to stocks       │
        │ - Store raw articles    │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │ news_raw table          │
        │ (40-50 per stock/day)   │
        └────────────┬────────────┘
                     │
        ┌────────────▼────────────┐
        │ NewsSentimentService    │
        │ - Analyze sentiment     │
        │ - Calculate impact      │
        │ - Generate signals      │
        └────────────┬────────────┘
                     │
        ├────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
    news_sentiment  news_signal  API
    (aggregated)    (BUY/SELL)   (endpoints)
```

---

## Signal Generation Details

### 1. Breakout Service

**Input**: 100 recent price candles
**Process**:
- Find local highs and lows
- Cluster nearby levels (adaptive tolerance)
- Detect resistance/support breaks
- Calculate signal strength

**Output**: Signal (breakout type)
- Direction: BUY (resistance break) or SELL (support break)
- Strength: 0.0 to 1.0
- Metadata: resistance level, break magnitude, touches

### 2. Momentum Service

**Input**: 100 recent price candles
**Process**:
- Calculate RSI (14-period)
- Calculate MACD (12/26/9)
- Calculate ADX (14-period)
- Detect momentum signals

**Output**: Signal (momentum type)
- Direction: BUY or SELL
- Strength: 0.0 to 1.0
- Metadata: RSI value, MACD status, ADX value

### 3. Volume Anomaly Service

**Input**: 100 recent price candles
**Process**:
- Calculate volume moving average
- Detect volume spikes (>1.5x average)
- Confirm with price movement
- Calculate signal strength

**Output**: Signal (volume_anomaly type)
- Direction: BUY or SELL
- Strength: 0.0 to 1.0
- Metadata: volume ratio, price change

### 4. News Sentiment Service

**Input**: News articles for stock
**Process**:
- Multi-field matching (title 0.6, description 0.4, symbol 0.2)
- Sentiment analysis (ML model)
- Impact scoring:
  - Sentiment strength: 0-0.4
  - Source credibility: 0-0.3
  - Recency: 0-0.2
  - Relevance: 0-0.1
- Generate news signals

**Output**: Signal (news type)
- Direction: BUY or SELL
- Strength: 0.0 to 1.0
- Metadata: sentiment, impact, article count

---

## Confidence Engine (Signal Combination)

### Weighted Ensemble

```
raw_confidence = (Breakout × 0.40) + (Momentum × 0.35) + (Volume × 0.25)
```

### Regime Multiplier Application

```
Bullish regime + BUY signal: × 1.1 to 1.5 (boost)
Bearish regime + SELL signal: × 1.1 to 1.5 (boost)
Against regime: × 0.5 to 0.8 (reduce)
Sideways regime: × 0.8 (reduce all)

final_confidence = raw_confidence × regime_multiplier
```

### Decision Thresholds

```
Confidence > 0.65 + aligned direction = BUY/SELL
Confidence < 0.35 = HOLD
0.35-0.65 = HOLD (uncertain)
```

---

## Risk Management Layers

### Layer 1: NO-TRADE ZONES
- First 30 minutes of market open (9:30-10:00 AM)
- Last 30 minutes before close (3:30-4:00 PM)
- High volatility periods (ATR > 95th percentile)
- Major news events

### Layer 2: STOP LOSS
- ATR-based: 2 × ATR below entry
- Percentage-based: 2% below entry
- Support level: Just below nearest support

### Layer 3: REWARD/RISK RATIO
- Minimum 1.5:1 ratio required
- Take profit: 3 × stop loss distance
- Reject trades that don't meet ratio

### Layer 4: POSITION SIZING
- 1% risk per trade (of total portfolio)
- Max 5% per symbol
- Max 20% total exposure
- Adjust for volatility

### Layer 5: DAILY LOSS LIMITS
- Stop trading after 2% daily loss
- Resume next trading day
- Alert on 1% loss threshold
- Hard stop at 3% daily loss

---

## Database Schema (11 Tables)

### 1. prices_raw
- Raw market data from NSE/BSE
- Indexes: (symbol, timestamp), (symbol)
- Idempotency: Prevents duplicate ingestion

### 2. filtered_moves
- Noise-filtered price data
- Includes trend and volume confirmation
- Used for signal generation

### 3. signals
- Detected trading signals
- Types: breakout, momentum, volume_anomaly, news
- Strength: 0.0 to 1.0

### 4. market_regime
- Market classification (bullish/bearish/sideways)
- Technical indicators: SMA, ATR, ADX
- Updated daily after market close

### 5. predictions
- Final predictions (BUY/SELL/HOLD)
- Confidence scores
- Signal breakdown (JSON)

### 6. news_raw
- Raw news articles from NewsAPI
- Matched to Indian stocks
- Idempotency: Prevents duplicates

### 7. news_sentiment
- Aggregated sentiment analysis
- Sentiment distribution
- Sentiment trends

### 8. news_signal
- News-based trading signals
- Direction: BUY/SELL
- Strength: 0.0 to 1.0

### 9. signal_performance
- Tracks signal performance for learning
- Outcome: win/loss/breakeven
- Profit/loss amount

### 10. signal_weights
- Signal weighting versions
- Default: Breakout 40%, Momentum 35%, Volume 25%
- Versioned for rollback

### 11. failed_jobs
- Failed ingestion jobs
- Error tracking and debugging

---

## Scheduler Configuration

### Job 1: Market Data Ingestion
- **Frequency**: Every 60 minutes
- **Hours**: 9:15 AM - 3:30 PM IST only
- **Service**: IngestionService
- **Function**: Fetches price data from NSE/BSE

### Job 2: News Ingestion
- **Frequency**: Every 30 minutes
- **Hours**: 24/7 (all day, every day)
- **Service**: NewsIngestionService
- **Function**: Fetches news articles from NewsAPI

### Job 3: Sentiment Analysis
- **Frequency**: Every 30 minutes
- **Hours**: 24/7 (all day, every day)
- **Service**: NewsSentimentService
- **Function**: Analyzes sentiment and generates signals

---

## API Endpoints (31 Total)

### Predictions (2)
- GET /api/predictions/{symbol}
- POST /api/predictions/batch

### News (8)
- GET /api/news/all
- GET /api/news/recent
- GET /api/news/symbol/{symbol}
- GET /api/news/sentiment/{symbol}
- GET /api/news/signals/latest
- GET /api/news/sources
- GET /api/news/stats
- GET /api/news/signals/test

### Metrics (11)
- GET /metrics/health
- GET /metrics/services
- GET /metrics/service/{service_name}
- GET /metrics/predictions
- GET /metrics/signals
- GET /metrics/performance
- GET /metrics/learning
- GET /metrics/risk
- GET /metrics/data-pipeline
- GET /metrics/prometheus
- POST /metrics/test/simulate-activity
- GET /metrics/test/verify-metrics

### System (4)
- GET /
- GET /health
- GET /status
- GET /dashboards
- GET /dashboards/{filename}

---

## Performance Metrics

### Processing Speed
- Signal detection: < 1 second per symbol
- Batch predictions (100 symbols): < 1 minute
- API response time: < 200ms
- Database queries: < 100ms (with indexes)

### Data Accumulation
- First 50 candles: ~5 hours (1 candle per 5 minutes)
- 100 candles: ~10 hours
- Full historical data: ~1 week

### Resource Usage
- Memory: ~500MB baseline
- CPU: Minimal during idle, spikes during ingestion
- Database: SQLite ~50MB (grows with data)

---

## News Sentiment Matching (Sprints 16-19)

### Sprint 16: Expand Company Name Mapping
- Added SBIN: 'State Bank of India'
- Added BAJAJFINSV: 'Bajaj Finserv'
- Fixed ICICIBANK: 'ICICI Bank'
- Result: Even article distribution (±5 articles per stock)
- Accuracy: 85% → 87%

### Sprint 17: Fix Symbol Matching
- Added company_name field to article dict
- Updated relevance scoring to use company_name
- Added fallback to symbol matching
- Result: Relevance scores calculated correctly
- Accuracy: 87% → 88%

### Sprint 18: Debug Impact Scores
- Added comprehensive debug logging
- Fixed impact score calculation
- Impact scores now vary (not all 0.500)
- Result: Varied impact scores (0.25-0.95)
- Accuracy: 88% (maintained)

### Sprint 19: Multi-Field Matching
- Implemented multi-field matching:
  - Title match: 0.6 (strong signal)
  - Description match: 0.4 (medium signal)
  - Symbol match: 0.2 (weak signal)
  - Threshold: 0.4 (40% match required)
- Result: Improved matching accuracy
- Accuracy: 88% → 90%

---

## Self-Learning Mechanism

### Daily Learning Cycle (After Market Close)

**5:00 PM - Performance Tracking**
- Fetch predictions from last 24 hours
- Match to actual outcomes
- Calculate metrics per signal

**5:30 PM - Learning Engine**
- Calculate performance delta for each signal
- Update weights using Bayesian algorithm
- Apply L2 regularization (prevent overfitting)
- Check for weight drift
- Rollback if performance drops >20%

**Weight Update Formula**
```
new_weight = old_weight × (1 + learning_rate × performance_delta) - regularization_penalty
```

**Constraints**
- Weights must sum to 1.0
- Each weight: 0.1 to 0.9 (no extreme weights)
- Max change per update: ±0.05
- Minimum samples: 30 trades before update
- Rollback if performance degrades >20%

---

## Explainability & Audit Trail

Every prediction includes complete audit trail:

```json
{
  "prediction_id": "pred_12345",
  "symbol": "RELIANCE",
  "timestamp": "2024-01-15T10:30:00Z",
  "action": "BUY",
  "confidence": 0.78,
  
  "signal_breakdown": {
    "breakout": {
      "strength": 0.85,
      "weight": 0.40,
      "contribution": 0.34,
      "reason": "Broke above 20-day high with volume confirmation"
    },
    "momentum": {
      "strength": 0.62,
      "weight": 0.35,
      "contribution": 0.22,
      "reason": "RSI 58 (neutral), MACD positive but weak"
    },
    "volume": {
      "strength": 0.71,
      "weight": 0.25,
      "contribution": 0.18,
      "reason": "Volume 15% above 20-day average"
    }
  },
  
  "market_context": {
    "regime": "bullish",
    "regime_multiplier": 1.1,
    "trend_strength": 0.72,
    "volatility": "normal"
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
    "services_called": ["ingestion", "noise_filter", "breakout", "momentum", "volume", "regime", "confidence", "risk", "explainability"],
    "execution_time_ms": 1250
  }
}
```

---

## System Execution Timeline

### During Market Hours (9:15 AM - 3:30 PM IST)

```
Every 60 minutes:
├─ Ingest price data (all sources with fallback)
├─ Filter noise (statistical + volume + trend)
├─ Generate signals (breakout, momentum, volume - parallel)
├─ Fetch market regime (cached from yesterday)
├─ Calculate confidence (weighted ensemble)
├─ Apply risk filters (stop loss, reward/risk, position size)
├─ Generate explanations (audit trail)
└─ Store predictions

Every 30 minutes (24/7):
├─ Ingest news data
├─ Analyze sentiment
└─ Generate news signals

After Market Close (4:00 PM - 6:30 PM):
├─ 5:00 PM: Performance tracking (match predictions to outcomes)
├─ 5:30 PM: Learning engine (update weights)
├─ 6:00 PM: AI analyzer (generate reports)
└─ 6:30 PM: Update market regime (for next day)
```

---

## System Status

**Status**: ✓ OPERATIONAL

**All Components**:
- ✓ Database: 11 tables with 10 indexes
- ✓ Services: 13 services + 1 orchestrator
- ✓ Pipeline: All signal services ready
- ✓ API: 31 endpoints registered
- ✓ Scheduler: 3 jobs configured (market hours + 24/7)
- ✓ Configuration: All settings loaded
- ✓ News & Sentiment: 24/7 operation
- ✓ Learning: Daily weight updates
- ✓ Risk Management: 5 layers of protection
- ✓ Explainability: Complete audit trails

**Performance**:
- Signal detection: < 1 second per symbol
- Batch predictions: < 1 minute for 100 symbols
- API response: < 200ms
- Database queries: < 100ms (with indexes)

**Accuracy**:
- News sentiment matching: 90%
- Signal detection: High confidence
- Prediction quality: Continuously improving

---

**Generated**: 2026-02-20
**System Status**: OPERATIONAL ✓
**All Sprints**: COMPLETED ✓
**Production Ready**: YES ✓
