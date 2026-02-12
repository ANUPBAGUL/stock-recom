"""Market Regime Service - Integration Guide

This document explains how the Market Regime Service integrates with the Confidence Engine
to provide regime-aware signal confidence adjustments.

## Overview

The Market Regime Service detects market conditions (bullish/bearish/sideways) and provides
a multiplier that adjusts signal confidence based on regime alignment:

- Bullish regime + BUY signal = Boost confidence (1.0-1.5x)
- Bullish regime + SELL signal = Reduce confidence (0.5-0.8x)
- Bearish regime + SELL signal = Boost confidence (1.0-1.5x)
- Bearish regime + BUY signal = Reduce confidence (0.5-0.8x)
- Sideways regime = Neutral (0.8x)

## Architecture

### Service Hierarchy
```
ConfidenceEngine
├── MarketRegimeService (NEW)
│   ├── ADXCalculator (from common.indicators)
│   ├── ATRCalculator (from common.indicators)
│   └── MarketRegimeRepository (database)
├── SignalScorer
├── EnsembleScorer
└── DecisionMaker
```

### Data Flow
```
1. Confidence Engine receives signals from:
   - BreakoutService
   - MomentumService
   - VolumeAnomalyService

2. Confidence Engine calls MarketRegimeService.detect_regime()
   - Fetches 100 candles of price data
   - Calculates SMA (20/50), ADX, ATR
   - Classifies regime (bullish/bearish/sideways)
   - Saves to database

3. Confidence Engine calls get_regime_multiplier()
   - Gets multiplier based on regime + signal direction
   - Adjusts combined signal confidence

4. Final prediction = base_confidence * regime_multiplier
```

## Usage

### Basic Usage

```python
from services.market_regime_service import MarketRegimeService
from common.database import SessionLocal

# Initialize
db = SessionLocal()
config = {
    'adx_period': 14,
    'atr_period': 14,
    'lookback_candles': 100
}
regime_service = MarketRegimeService(config, db)

# Detect regime
regime = regime_service.detect_regime("AAPL")
print(f"Regime: {regime['regime']}")
print(f"Trend Strength: {regime['trend_strength']:.2f}")
print(f"Confidence: {regime['confidence']:.2f}")

# Get multiplier for signal
multiplier = regime_service.get_regime_multiplier(regime, "BUY")
adjusted_confidence = 0.75 * multiplier
print(f"Adjusted Confidence: {adjusted_confidence:.2f}")
```

### Integration with Confidence Engine

The Confidence Engine now automatically uses the Market Regime Service:

```python
from services.confidence_engine_service import ConfidenceEngine

# Initialize (Market Regime Service is created internally)
db = SessionLocal()
config = {
    'market_regime': {
        'adx_period': 14,
        'atr_period': 14,
        'lookback_candles': 100
    }
}
engine = ConfidenceEngine(config, db)

# Calculate confidence (regime is automatically fetched and applied)
prediction = engine.calculate_confidence("AAPL")
print(f"Action: {prediction.action}")
print(f"Confidence: {prediction.confidence:.2f}")
print(f"Regime: {prediction.regime}")
print(f"Regime Multiplier: {prediction.regime_multiplier:.2f}")
```

## Regime Classification

### Bullish Regime
- SMA(20) > SMA(50)
- ADX > 25 (strong trend)
- Trend Strength > 0.5

**Signals:**
- BUY signals are boosted (1.0-1.5x)
- SELL signals are reduced (0.5-0.8x)

### Bearish Regime
- SMA(20) < SMA(50)
- ADX > 25 (strong trend)
- Trend Strength > 0.5

**Signals:**
- SELL signals are boosted (1.0-1.5x)
- BUY signals are reduced (0.5-0.8x)

### Sideways Regime
- ADX < 25 (weak trend)
- OR SMA(20) ≈ SMA(50)

**Signals:**
- All signals are reduced (0.8x)
- Confidence is capped at 0.5

## Multiplier Calculation

The multiplier is calculated as:

```
If regime == sideways:
    multiplier = 0.8

Else if signal_direction aligns with regime:
    multiplier = 1.0 + (trend_strength * 0.5)
    # Range: 1.0 to 1.5

Else (signal_direction opposes regime):
    multiplier = 0.5 + (trend_strength * 0.3)
    # Range: 0.5 to 0.8
```

Where trend_strength is calculated as:
```
trend_strength = min(|SMA(20) - SMA(50)| / SMA(50) * 10, 1.0)
```

## Database Schema

The Market Regime Service uses the `market_regime` table:

```sql
CREATE TABLE market_regime (
    id INTEGER PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    regime VARCHAR(20) NOT NULL,           -- 'bullish', 'bearish', 'sideways'
    trend_strength FLOAT NOT NULL,         -- 0.0-1.0
    trend_direction FLOAT NOT NULL,        -- -1.0 to 1.0
    volatility FLOAT NOT NULL,             -- percentage
    volatility_percentile FLOAT NOT NULL,  -- 0-100
    support_level FLOAT NOT NULL,
    resistance_level FLOAT NOT NULL,
    confidence FLOAT NOT NULL,             -- 0.0-1.0
    sma_short FLOAT NOT NULL,              -- 20-period SMA
    sma_long FLOAT NOT NULL,               -- 50-period SMA
    atr FLOAT NOT NULL,                    -- Average True Range
    adx FLOAT NOT NULL,                    -- ADX value
    detected_at DATETIME NOT NULL,
    created_at DATETIME NOT NULL
);
```

## Performance Characteristics

- **Detection Time:** ~50-100ms per symbol
- **Data Requirements:** 100 candles (5 hours at 5-min intervals)
- **Database Queries:** 1 query to fetch prices, 1 insert to save regime
- **Memory Usage:** ~1MB per symbol (100 candles)

## Error Handling

The service handles these error cases gracefully:

1. **Insufficient Data:** Returns None if < 50 candles available
2. **Indicator Calculation Failure:** Returns None if indicators can't be calculated
3. **Database Error:** Logs error and returns None
4. **Invalid Regime:** Defaults to 'sideways' with 0.8 multiplier

## Testing

Run the test suite:

```bash
pytest services/test_market_regime_service.py -v
```

Key test cases:
- Bullish regime detection
- Bearish regime detection
- Sideways regime detection
- Multiplier calculation for all combinations
- Insufficient data handling
- Health check

## Configuration

Default configuration in `services/market_regime_config.py`:

```python
{
    'adx_period': 14,
    'atr_period': 14,
    'sma_short_period': 20,
    'sma_long_period': 50,
    'lookback_candles': 100,
    'adx_strong_trend_threshold': 25,
    'volatility_high': 5.0,
    'volatility_medium': 2.0,
    'volatility_low': 1.0
}
```

## Monitoring

Key metrics to monitor:

```python
metrics = regime_service.get_metrics()
print(f"Detection Attempts: {metrics['detect_attempts']}")
print(f"Regimes Detected: {metrics['regime_detected']}")
print(f"Detection Errors: {metrics['detection_errors']}")
```

## Next Steps

1. **Scheduler Integration:** Add daily regime detection job
2. **Performance Tracking:** Track how regime multiplier affects win rate
3. **Learning Engine:** Adjust multiplier values based on performance
4. **Monitoring:** Add Prometheus metrics for regime distribution

## Files

- `services/market_regime_service.py` - Main service implementation
- `services/market_regime_config.py` - Configuration
- `services/test_market_regime_service.py` - Unit tests
- `services/confidence_engine_service.py` - Updated to use regime service
"""
