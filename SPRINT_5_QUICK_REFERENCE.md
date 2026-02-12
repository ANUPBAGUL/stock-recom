# Sprint 5 Quick Reference

## Files Created

```
services/
├── market_regime_models.py          # RegimeType, MarketRegime
├── market_regime_repository.py      # RegimeRepository
├── market_regime_detectors.py       # Trend, Volatility, Strength, SupportResistance
├── market_regime_service.py         # MarketRegimeService
└── test_market_regime.py            # Unit tests

config/
└── market_regime.yaml               # Configuration
```

## Quick Start

```python
from services.market_regime_service import MarketRegimeService

# Initialize
service = MarketRegimeService(config, db)

# Detect regime
regime = service.detect_regime('AAPL')

# Get multiplier
multiplier = service.get_regime_multiplier(regime, 'BUY')
```

## Regime Types

- **BULLISH:** SMA short > SMA long AND ADX > 25
- **BEARISH:** SMA short < SMA long AND ADX > 25
- **SIDEWAYS:** ADX < 25

## Multiplier Values

- **Aligned (BUY in bullish):** 1.0 to 1.5
- **Misaligned (SELL in bullish):** 0.5 to 0.8
- **Sideways:** 0.8 (all signals)

## Integration Points

1. **Confidence Engine:** Use multiplier in confidence calculation
2. **Orchestrator:** Call detect_regime() daily after market close
3. **Scheduler:** Add daily batch job at 4:30 PM IST

## Test Command

```bash
pytest services/test_market_regime.py -v
```

## Metrics

```python
service.get_metrics()
# Returns: {
#     'detect_attempts': int,
#     'regime_detected': int,
#     'detection_errors': int
# }
```

## Health Check

```python
service.health_check()  # Returns: bool
```

## Configuration

Edit `config/market_regime.yaml` to adjust:
- SMA periods (20/50)
- ATR period (14)
- ADX period (14)
- Confidence weights (40/30/30)
- Multiplier values

## Database

**Table:** `market_regime`  
**Owned by:** MarketRegimeService  
**Read by:** Confidence Engine, Orchestrator

## Next Sprint

Sprint 6: Confidence Engine & Orchestrator
- Integrate MarketRegimeService
- Use regime multiplier in confidence calculation
- Orchestrate all services in prediction pipeline
