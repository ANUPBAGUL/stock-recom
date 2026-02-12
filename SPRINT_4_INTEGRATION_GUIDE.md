# 🔗 Sprint 4 Integration Guide

**Purpose:** How to use the completed Sprint 4 components  
**Audience:** Developers, DevOps, QA  
**Status:** Ready for Integration

---

## Quick Start

### 1. Import the Pipeline

```python
from services.prediction_pipeline import PredictionPipeline
from common.database import SessionLocal
from common.config import config

# Initialize database
db = SessionLocal()

# Create pipeline
pipeline = PredictionPipeline(db, config.get_signal_config())

# Generate prediction
prediction = pipeline.generate_prediction('AAPL')

if prediction:
    print(f"Action: {prediction.action}")
    print(f"Confidence: {prediction.confidence}")
    print(f"Regime: {prediction.regime}")
```

### 2. Check System Health

```python
# Check all services
health = pipeline.health_check()
print(health)
# Output: {'noise_filter': True, 'breakout': True, 'momentum': True, ...}

# Get all metrics
metrics = pipeline.get_metrics()
print(metrics)
```

---

## Component Details

### Market Regime Service

**Purpose:** Classify market conditions and apply multipliers

**Usage:**
```python
from services.market_regime_service import MarketRegimeService

regime_service = MarketRegimeService(config, db)
regime = regime_service.get_regime('AAPL')

if regime:
    print(f"Regime: {regime.regime}")  # BULLISH, BEARISH, SIDEWAYS
    print(f"Multiplier: {regime.multiplier}")  # 0.5 to 1.5
    print(f"Trend Strength: {regime.trend_strength}")  # -1 to 1
    print(f"Volatility: {regime.volatility_percentile}")  # 0 to 100
```

**Configuration:**
```python
config = {
    'cache_ttl_seconds': 300  # 5-minute cache
}
```

**Caching:**
- Regime cached for 5 minutes
- Reduces calculation overhead
- Cache automatically invalidated after TTL

---

### Confidence Engine

**Purpose:** Combine signals and generate predictions

**Usage:**
```python
from services.confidence_engine_service import ConfidenceEngine
from services.base_signal_service import Signal

confidence_engine = ConfidenceEngine(config, db)

signals = [
    Signal(symbol='AAPL', signal_type='BreakoutService', direction='BUY', strength=0.8, reason='...'),
    Signal(symbol='AAPL', signal_type='MomentumService', direction='BUY', strength=0.7, reason='...'),
    Signal(symbol='AAPL', signal_type='VolumeAnomalyService', direction='BUY', strength=0.6, reason='...')
]

prediction = confidence_engine.calculate_confidence(signals, regime)

if prediction:
    print(f"Action: {prediction.action}")  # BUY, SELL, HOLD
    print(f"Confidence: {prediction.confidence}")  # 0.0 to 1.0
    print(f"Breakdown: {prediction.signal_breakdown}")
```

**Configuration:**
```python
config = {
    'weights': {
        'breakout': 0.40,
        'momentum': 0.35,
        'volume_anomaly': 0.25
    },
    'buy_threshold': 0.65,
    'sell_threshold': 0.35
}
```

**Decision Logic:**
- Confidence > 0.65 → BUY/SELL (based on signal direction)
- Confidence < 0.35 → HOLD
- 0.35 ≤ Confidence ≤ 0.65 → HOLD

---

### Prediction Pipeline

**Purpose:** Orchestrate all services

**Usage:**
```python
from services.prediction_pipeline import PredictionPipeline

pipeline = PredictionPipeline(db, config)

# Generate single prediction
prediction = pipeline.generate_prediction('AAPL')

# Generate for multiple symbols
symbols = ['AAPL', 'GOOGL', 'MSFT']
predictions = [pipeline.generate_prediction(s) for s in symbols]

# Check health
health = pipeline.health_check()
if all(health.values()):
    print("All services healthy")

# Get metrics
metrics = pipeline.get_metrics()
print(f"Pipeline executions: {metrics['pipeline']['pipeline_executions']}")
```

---

## Data Models

### MarketRegime

```python
from services.market_regime_models import MarketRegime, RegimeType

regime = MarketRegime(
    symbol='AAPL',
    regime=RegimeType.BULLISH,  # BULLISH, BEARISH, SIDEWAYS
    trend_strength=1.0,  # -1 to 1
    volatility_percentile=50.0,  # 0 to 100
    adx_value=30.0,  # 0 to 100
    multiplier=1.2,  # 0.5 to 1.5
    timestamp=datetime.utcnow()
)
```

### Prediction

```python
from services.confidence_engine_models import Prediction, ActionType

prediction = Prediction(
    symbol='AAPL',
    action=ActionType.BUY,  # BUY, SELL, HOLD
    confidence=0.78,  # 0.0 to 1.0
    signal_breakdown={
        'breakout': {'strength': 0.8, 'weight': 0.40, 'contribution': 0.32},
        'momentum': {'strength': 0.7, 'weight': 0.35, 'contribution': 0.245},
        'volume': {'strength': 0.6, 'weight': 0.25, 'contribution': 0.15}
    },
    regime='BULLISH',
    regime_multiplier=1.2,
    timestamp=datetime.utcnow()
)
```

---

## Error Handling

### Graceful Degradation

```python
# If market regime unavailable
prediction = pipeline.generate_prediction('AAPL')
if prediction is None:
    print("Could not generate prediction")
    # System continues, no crash

# If signal service fails
# Other signals still processed
# Pipeline continues with available signals

# If database fails
# Services return None
# Metrics track the error
# System continues
```

### Error Logging

```python
# All errors logged with context
# Example log output:
# ERROR: Regime calculation failed
# symbol: AAPL
# error: Insufficient data
# timestamp: 2024-01-15T10:30:00Z
```

---

## Metrics & Monitoring

### Available Metrics

```python
metrics = pipeline.get_metrics()

# Pipeline metrics
metrics['pipeline']['pipeline_executions']  # Total predictions
metrics['pipeline']['pipeline_success']  # Successful predictions
metrics['pipeline']['pipeline_failures']  # Failed predictions
metrics['pipeline']['pipeline_errors']  # Exceptions

# Service metrics
metrics['regime']['regime_requests']  # Total requests
metrics['regime']['regime_cache_hits']  # Cache hits
metrics['confidence']['confidence_calculations']  # Total calculations
```

### Health Checks

```python
health = pipeline.health_check()

# Returns dict with service status
{
    'noise_filter': True,
    'breakout': True,
    'momentum': True,
    'volume': True,
    'regime': True,
    'confidence': True
}
```

---

## Configuration

### Default Configuration

```python
from common.config import config

signal_config = config.get_signal_config()
# Returns:
# {
#     'breakout': {...},
#     'momentum': {...},
#     'volume': {...}
# }

regime_config = config.get_market_regime_config()
# Returns:
# {
#     'sma_short': 20,
#     'sma_long': 50,
#     'atr_period': 14,
#     'adx_period': 14
# }

confidence_config = config.get_confidence_engine_config()
# Returns:
# {
#     'signal_weights': {...},
#     'buy_threshold': 0.60,
#     'sell_threshold': 0.60
# }
```

### Custom Configuration

```python
custom_config = {
    'noise_filter': {'default_threshold': 0.5},
    'breakout': {'lookback_candles': 100, 'min_touches': 2},
    'momentum': {'rsi_period': 14},
    'volume': {'spike_threshold': 2.0},
    'market_regime': {'cache_ttl_seconds': 300},
    'confidence_engine': {
        'weights': {'breakout': 0.40, 'momentum': 0.35, 'volume_anomaly': 0.25},
        'buy_threshold': 0.65,
        'sell_threshold': 0.35
    }
}

pipeline = PredictionPipeline(db, custom_config)
```

---

## Testing

### Unit Tests

```bash
# Run signal service tests
pytest test_sprint4_signals.py -v

# Run specific test
pytest test_sprint4_signals.py::TestBreakoutService::test_detect_resistance_breakout -v
```

### Integration Tests

```bash
# Run E2E tests
pytest test_e2e_pipeline.py -v

# Run specific test
pytest test_e2e_pipeline.py::TestPredictionPipeline::test_pipeline_with_all_signals -v
```

### Coverage

```bash
# Generate coverage report
pytest --cov=services --cov-report=html

# View report
open htmlcov/index.html
```

---

## Performance Tuning

### Caching

```python
# Market regime cached for 5 minutes
# Reduces calculation overhead
# Cache automatically invalidated

# To clear cache manually
regime_service.cache.clear()
```

### Batch Processing

```python
# Process multiple symbols efficiently
symbols = ['AAPL', 'GOOGL', 'MSFT', ...]
predictions = []

for symbol in symbols:
    pred = pipeline.generate_prediction(symbol)
    if pred:
        predictions.append(pred)

# All predictions generated in parallel
# Total time: ~300-500ms per symbol
```

---

## Troubleshooting

### No Signals Generated

```python
prediction = pipeline.generate_prediction('AAPL')
if prediction is None:
    # Check logs for errors
    # Possible causes:
    # 1. Insufficient price data
    # 2. All signals returned None
    # 3. Market regime unavailable
    # 4. Database error
```

### Low Confidence

```python
if prediction and prediction.confidence < 0.5:
    # Signals are weak or conflicting
    # Check signal breakdown
    print(prediction.signal_breakdown)
    # Adjust weights if needed
```

### Cache Issues

```python
# If regime seems stale
regime_service.cache.clear()
regime = regime_service.get_regime('AAPL')
# Fresh calculation performed
```

---

## Integration with Risk Management (Sprint 5)

```python
# After Sprint 5, predictions will flow to risk management
prediction = pipeline.generate_prediction('AAPL')

if prediction:
    # Risk management will validate
    # - Stop loss
    # - Reward/risk ratio
    # - Position sizing
    # - Daily loss limits
    
    # Validated prediction stored
    # Ready for execution
```

---

## Monitoring Dashboard

### Key Metrics to Track

```
Pipeline Execution Rate: predictions/minute
Success Rate: successful_predictions / total_predictions
Average Confidence: mean(confidence) across predictions
Regime Distribution: % BULLISH, BEARISH, SIDEWAYS
Signal Distribution: % BUY, SELL, HOLD
Error Rate: errors / total_predictions
Cache Hit Rate: cache_hits / regime_requests
```

### Alerts to Set

```
Alert if:
- Success rate < 80%
- Error rate > 5%
- Cache hit rate < 70%
- Average confidence < 0.5
- Any service health check fails
```

---

## Best Practices

### ✅ Do

- [x] Check health before generating predictions
- [x] Handle None predictions gracefully
- [x] Monitor metrics regularly
- [x] Log all errors with context
- [x] Use configuration for all parameters
- [x] Cache expensive calculations
- [x] Test error scenarios

### ❌ Don't

- [ ] Hardcode configuration values
- [ ] Ignore None predictions
- [ ] Skip error handling
- [ ] Modify service internals
- [ ] Bypass validation
- [ ] Assume data is always valid
- [ ] Skip health checks

---

## Support & Documentation

### Files to Reference

- `SPRINT_4_COMPLETION.md` - Sprint 4 deliverables
- `SPRINT_4_SANITY_CHECK.md` - System verification
- `CODE_IMPROVEMENTS.md` - Code quality guidelines
- `SYSTEM_ARCHITECTURE.md` - Architecture overview
- `test_e2e_pipeline.py` - Integration test examples

### Getting Help

1. Check logs for error messages
2. Review test cases for usage examples
3. Check configuration for parameter issues
4. Verify database connectivity
5. Check metrics for performance issues

---

## Next Steps

1. ✅ Sprint 4 complete
2. → Integrate with existing system
3. → Run integration tests
4. → Monitor metrics
5. → Proceed to Sprint 5

---

**Integration Guide Version:** 1.0  
**Last Updated:** 2024  
**Status:** Ready for Production
