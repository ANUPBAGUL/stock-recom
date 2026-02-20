## Services Summary - Database Tables & Their Services

### 1. SIGNAL_PERFORMANCE
**Service**: `PerformanceTrackingService`
**File**: `services/performance_tracking_service.py`

**Purpose**: Tracks prediction outcomes and calculates performance metrics

**Key Methods**:
- `track_prediction_outcome()` - Track if prediction was win/loss/breakeven
- `calculate_signal_performance()` - Calculate metrics for signal types
- `get_overall_metrics()` - Get system-wide performance metrics

**What It Does**:
- Compares predicted price vs actual price
- Calculates P&L (profit/loss)
- Tracks win rate, loss rate, profit factor
- Calculates max drawdown, consecutive losses
- Analyzes confidence vs outcome correlation

**Database Table**: `signal_performance`
- Stores: prediction_id, symbol, action, confidence, entry_price, exit_price, outcome, pnl, pnl_pct

---

### 2. MARKET_REGIME
**Service**: `MarketRegimeService`
**File**: `services/market_regime_service.py`

**Purpose**: Detects market conditions (bullish/bearish/sideways)

**Key Methods**:
- `detect_regime()` - Detect current market regime for symbol
- `get_regime_multiplier()` - Get confidence multiplier based on regime alignment
- `get_latest_regime()` - Retrieve latest regime detection

**What It Does**:
- Calculates SMA (20/50) for trend detection
- Computes ADX (Average Directional Index) for trend strength
- Calculates ATR (Average True Range) for volatility
- Identifies support/resistance levels
- Classifies regime: UPTREND, DOWNTREND, SIDEWAYS

**Database Table**: `market_regime`
- Stores: symbol, regime, trend_strength, volatility, support_level, resistance_level, adx, confidence

---

### 3. FILTERED_MOVES
**Service**: `IngestionService` (in `services/ingestion/service.py`)
**File**: `services/ingestion/service.py`

**Purpose**: Ingests and filters price data from multiple sources

**Key Methods**:
- `fetch_price_data_with_fallback()` - Fetch prices with automatic source fallback
- `ingest_price_data()` - Store price data with deduplication
- `ingest_all_symbols()` - Batch ingest for multiple symbols

**What It Does**:
- Fetches price data from Zerodha Kite (primary) or Yahoo Finance (fallback)
- Applies circuit breaker pattern for fault tolerance
- Implements rate limiting per source
- Deduplicates using idempotency keys
- Batch inserts for performance (1000x improvement)

**Database Table**: `filtered_moves`
- Stores: symbol, timestamp, open, high, low, close, volume, pct_change, volume_ratio, trend, confidence

**Data Sources**:
- Zerodha Kite API (Indian stocks)
- Yahoo Finance (fallback)

---

### 4. SIGNAL_WEIGHTS
**Service**: `SignalWeightsService`
**File**: `services/signal_weights_service.py`

**Purpose**: Manages signal weights for ensemble prediction

**Key Methods**:
- `get_current_weights()` - Get current signal weights
- `health_check()` - Verify service health

**What It Does**:
- Stores weighted ensemble configuration
- Manages weights for: Breakout (40%), Momentum (35%), Volume (25%)
- Supports dynamic weight adjustment based on learning engine
- Tracks weight versions for A/B testing

**Database Table**: `signal_weights`
- Stores: version, breakout_weight, momentum_weight, volume_weight, performance_metrics

**Used By**:
- ConfidenceEngine (for weighted ensemble)
- LearningEngine (for weight optimization)

---

## Service Dependency Chain

```
IngestionService (FILTERED_MOVES)
    ↓
MarketRegimeService (MARKET_REGIME)
    ↓
ConfidenceEngine (uses regime multiplier)
    ↓
PredictionPipeline (generates predictions)
    ↓
PerformanceTrackingService (SIGNAL_PERFORMANCE)
    ↓
LearningEngine (optimizes SignalWeights)
```

---

## Data Flow

```
1. IngestionService
   - Fetches price data from Zerodha/Yahoo
   - Stores in FILTERED_MOVES
   - Deduplicates with idempotency keys

2. MarketRegimeService
   - Reads from FILTERED_MOVES
   - Calculates regime indicators
   - Stores in MARKET_REGIME

3. SignalServices (Breakout, Momentum, Volume)
   - Read from FILTERED_MOVES
   - Generate signals

4. ConfidenceEngine
   - Reads MARKET_REGIME
   - Reads SIGNAL_WEIGHTS
   - Applies regime multiplier
   - Generates predictions

5. PerformanceTrackingService
   - Tracks prediction outcomes
   - Stores in SIGNAL_PERFORMANCE
   - Calculates metrics

6. LearningEngine
   - Reads SIGNAL_PERFORMANCE
   - Optimizes SIGNAL_WEIGHTS
   - Updates weights based on performance
```

---

## Status

**Currently Active Services**:
- ✅ IngestionService (fetching price data)
- ✅ MarketRegimeService (detecting market conditions)
- ✅ SignalWeightsService (managing weights)
- ⚠️ PerformanceTrackingService (needs actual price data to track)

**Currently Inactive** (no data):
- FILTERED_MOVES (no market data ingested yet)
- MARKET_REGIME (no market data to analyze)
- SIGNAL_PERFORMANCE (no predictions to track)
- SIGNAL_WEIGHTS (default weights only)

**To Activate**:
1. Run market data ingestion during market hours
2. System will populate FILTERED_MOVES
3. MarketRegimeService will detect regimes
4. Predictions will be generated
5. PerformanceTrackingService will track outcomes
