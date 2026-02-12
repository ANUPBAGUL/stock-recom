# 🚀 Noise Filter Service - Quick Start Guide

## Installation

The service is already integrated into the project. No additional installation needed.

---

## Basic Usage

### 1. Initialize Service

```python
from sqlalchemy.orm import Session
from services.noise_filter.config import NoiseFilterConfig
from services.noise_filter.service import NoiseFilterService

# Create config
config = NoiseFilterConfig()

# Initialize service (db is SQLAlchemy session)
service = NoiseFilterService(config, db)
```

### 2. Filter Single Symbol

```python
from datetime import datetime, timedelta

symbol = "AAPL"
end = datetime.now()
start = end - timedelta(days=1)

# Filter moves
filtered_moves = service.filter_moves(symbol, start, end)

# Access results
for move in filtered_moves:
    print(f"{move.symbol}: {move.confidence:.2f}")
```

### 3. Filter Multiple Symbols

```python
symbols = ["AAPL", "GOOGL", "MSFT"]
results = service.filter_batch(symbols, start, end)

for symbol, moves in results.items():
    print(f"{symbol}: {len(moves)} filtered moves")
```

### 4. Check Health

```python
if service.health_check():
    print("Service is healthy")
else:
    print("Service has issues")
```

### 5. Get Metrics

```python
metrics = service.get_metrics()
print(f"Total requests: {metrics['filter_requests']}")
print(f"Total errors: {metrics['filter_errors']}")
```

---

## Configuration

### Default Configuration

```python
config = NoiseFilterConfig()
```

### Custom Configuration

```python
config = NoiseFilterConfig(
    default_pct=0.7,              # Higher threshold
    min_volume_ratio=1.5,         # More volume required
    z_score_threshold=3.0,        # Stricter outlier detection
    sma_short=10,                 # Different MA periods
    sma_long=30,
)
```

### All Configuration Options

```python
config = NoiseFilterConfig(
    # Percentage thresholds
    default_pct=0.5,              # Base % threshold
    penny_stock_pct=1.0,          # For stocks < $5
    large_cap_pct=0.3,            # For stocks > $50
    min_threshold=0.3,            # Absolute minimum
    max_threshold=2.0,            # Absolute maximum
    
    # Volume settings
    min_volume_ratio=1.2,         # 1.2x average volume
    spike_threshold=2.0,          # 2x average = spike
    volume_lookback_period=20,    # Days for volume average
    
    # Trend settings
    sma_short=5,                  # Short MA period
    sma_long=20,                  # Long MA period
    sma_very_long=50,             # Very long MA
    min_trend_strength=0.02,      # Minimum trend strength
    
    # Outlier detection
    z_score_threshold=2.5,        # Z-score cutoff
    iqr_multiplier=1.5,           # IQR multiplier
    outlier_method="z_score",     # "z_score" or "iqr"
    
    # Time windows
    opening_minutes=30,           # Opening volatility window
    closing_minutes=30,           # Closing volatility window
    ignore_opening=True,          # Ignore first 30 min
    ignore_closing=False,         # Don't ignore last 30 min
    
    # Processing
    batch_size=100,               # Records per batch
    lookback_candles=100,         # Historical candles needed
    parallel_workers=4,           # Parallel processing workers
    cache_ttl=3600,               # Cache TTL in seconds
    
    # Confidence weights
    magnitude_weight=0.30,        # Weight for price change
    volume_weight=0.25,           # Weight for volume
    trend_weight=0.25,            # Weight for trend
    outlier_weight=0.20,          # Weight for outlier status
)
```

---

## Understanding Results

### FilteredMove Object

```python
move = filtered_moves[0]

# Basic info
move.symbol              # "AAPL"
move.timestamp           # datetime object (IST)
move.open, high, low, close  # OHLC prices
move.volume              # Trading volume

# Calculated values
move.pct_change          # % change (0-100)
move.volume_ratio        # Volume vs 20-day avg
move.trend               # "bullish", "bearish", or "sideways"
move.trend_strength      # 0-1 (strength of trend)

# Flags
move.is_outlier          # True if statistical outlier
move.volume_confirmed    # True if volume supports move
move.trend_confirmed     # True if move aligns with trend

# Score
move.confidence          # 0-1 (overall confidence)
```

### Confidence Score Interpretation

```
0.0-0.3: Low confidence (weak signal)
0.3-0.7: Medium confidence (moderate signal)
0.7-1.0: High confidence (strong signal)
```

### Trend Values

```
"bullish"   # Price above both SMAs, moving up
"bearish"   # Price below both SMAs, moving down
"sideways"  # No clear trend
```

---

## Common Patterns

### Filter and Get High Confidence Moves

```python
filtered_moves = service.filter_moves(symbol, start, end)
high_confidence = [m for m in filtered_moves if m.confidence > 0.7]

for move in high_confidence:
    print(f"High confidence move: {move.symbol} {move.trend}")
```

### Filter by Trend

```python
filtered_moves = service.filter_moves(symbol, start, end)
bullish_moves = [m for m in filtered_moves if m.trend == "bullish"]
bearish_moves = [m for m in filtered_moves if m.trend == "bearish"]

print(f"Bullish: {len(bullish_moves)}, Bearish: {len(bearish_moves)}")
```

### Filter by Volume Confirmation

```python
filtered_moves = service.filter_moves(symbol, start, end)
volume_confirmed = [m for m in filtered_moves if m.volume_confirmed]

print(f"Volume confirmed: {len(volume_confirmed)}/{len(filtered_moves)}")
```

### Get Statistics

```python
filtered_moves = service.filter_moves(symbol, start, end)

avg_confidence = sum(m.confidence for m in filtered_moves) / len(filtered_moves)
max_confidence = max(m.confidence for m in filtered_moves)
min_confidence = min(m.confidence for m in filtered_moves)

print(f"Avg: {avg_confidence:.2f}, Max: {max_confidence:.2f}, Min: {min_confidence:.2f}")
```

---

## Integration with Other Services

### With Breakout Service

```python
# Get filtered moves
filtered_moves = service.filter_moves(symbol, start, end)

# Pass to breakout service
for move in filtered_moves:
    if move.confidence > 0.6:
        breakout_service.detect(symbol, move)
```

### With Momentum Service

```python
# Get filtered moves
filtered_moves = service.filter_moves(symbol, start, end)

# Pass to momentum service
for move in filtered_moves:
    if move.trend_confirmed:
        momentum_service.detect(symbol, move)
```

### With Volume Anomaly Service

```python
# Get filtered moves
filtered_moves = service.filter_moves(symbol, start, end)

# Pass to volume service
for move in filtered_moves:
    if move.volume_confirmed:
        volume_service.detect(symbol, move)
```

---

## Troubleshooting

### No Filtered Moves Returned

**Possible causes:**
1. Threshold too high - lower `default_pct`
2. Insufficient data - need at least `lookback_candles` (default 100)
3. No significant moves - market is quiet
4. Data quality issues - check validation errors

**Solution:**
```python
# Lower threshold
config = NoiseFilterConfig(default_pct=0.3)
service = NoiseFilterService(config, db)

# Check logs for validation errors
# Verify data in prices_raw table
```

### All Confidence Scores are 0

**Possible causes:**
1. Volume data missing or zero
2. Trend data not calculated
3. NaN values in data

**Solution:**
```python
# Check raw data
raw_data = db.query(PriceRaw).filter(...).all()
for r in raw_data:
    assert r.volume > 0
    assert r.high >= r.low

# Verify data quality
validation = service._validate_data(raw_data)
print(validation.issues)
```

### Service is Slow

**Possible causes:**
1. Too much data (> 10000 candles)
2. Database queries slow
3. Vectorized operations not working

**Solution:**
```python
# Reduce lookback period
config = NoiseFilterConfig(lookback_candles=50)

# Use batch processing
results = service.filter_batch(symbols, start, end)

# Profile code
import cProfile
cProfile.run('service.filter_moves(symbol, start, end)')
```

### Database Errors

**Possible causes:**
1. Connection lost
2. IST timezone not set
3. Table doesn't exist

**Solution:**
```python
# Check connection
if not service.health_check():
    print("Database connection failed")

# Verify timezone
# ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';

# Check table exists
# SELECT * FROM filtered_moves LIMIT 1;
```

---

## Performance Tips

### 1. Use Batch Processing

```python
# Slow
for symbol in symbols:
    service.filter_moves(symbol, start, end)

# Fast
service.filter_batch(symbols, start, end)
```

### 2. Adjust Lookback Period

```python
# Faster but less accurate
config = NoiseFilterConfig(lookback_candles=50)

# Slower but more accurate
config = NoiseFilterConfig(lookback_candles=200)
```

### 3. Cache Results

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_filtered_moves(symbol, date):
    return service.filter_moves(symbol, date, date)
```

### 4. Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor

symbols = ["AAPL", "GOOGL", "MSFT", ...]

with ThreadPoolExecutor(max_workers=4) as executor:
    results = list(executor.map(
        lambda s: service.filter_moves(s, start, end),
        symbols
    ))
```

---

## Testing

### Run Tests

```bash
# All tests
pytest services/noise_filter/tests/ -v

# Specific test class
pytest services/noise_filter/tests/test_service.py::TestStatisticalFilter -v

# With coverage
pytest services/noise_filter/tests/ --cov=services.noise_filter
```

### Write Custom Tests

```python
import pytest
from services.noise_filter.config import NoiseFilterConfig
from services.noise_filter.service import NoiseFilterService

def test_my_scenario(mocker):
    # Mock database
    mock_db = mocker.MagicMock()
    
    # Create service
    config = NoiseFilterConfig()
    service = NoiseFilterService(config, mock_db)
    
    # Test
    result = service.health_check()
    assert result is True
```

---

## API Reference

### NoiseFilterService

```python
class NoiseFilterService(BaseService):
    def __init__(config: NoiseFilterConfig, db: Session)
    def filter_moves(symbol: str, start: datetime, end: datetime) -> list[FilteredMove]
    def filter_batch(symbols: list[str], start: datetime, end: datetime) -> dict[str, list[FilteredMove]]
    def health_check() -> bool
    def get_metrics() -> dict
```

### FilteredMoveRepository

```python
class FilteredMoveRepository(BaseRepository):
    def save(move: FilteredMove) -> FilteredMove
    def save_batch(moves: list[FilteredMove]) -> list[FilteredMove]
    def get_by_symbol_and_date(symbol: str, start: datetime, end: datetime) -> list[FilteredMove]
    def get_latest(symbol: str, limit: int = 100) -> list[FilteredMove]
    def count_by_symbol(symbol: str) -> int
```

### Filters

```python
class StatisticalFilter:
    def apply_percentage_filter(data: pd.DataFrame, threshold: float) -> pd.DataFrame
    def detect_outliers_zscore(data: pd.DataFrame, threshold: float) -> pd.DataFrame
    def detect_outliers_iqr(data: pd.DataFrame) -> pd.DataFrame
    def detect_outliers(data: pd.DataFrame) -> pd.DataFrame

class VolumeFilter:
    def apply_volume_filter(data: pd.DataFrame, min_ratio: float) -> pd.DataFrame
    def detect_volume_spikes(data: pd.DataFrame, spike_threshold: float) -> pd.DataFrame

class TrendFilter:
    def apply_trend_filter(data: pd.DataFrame) -> pd.DataFrame
    def calculate_price_position(data: pd.DataFrame) -> pd.DataFrame

class AdaptiveThresholdCalculator:
    def calculate(data: pd.DataFrame) -> float
```

---

## Next Steps

1. **Test with real data** - Run against actual market data
2. **Tune thresholds** - Adjust based on results
3. **Monitor metrics** - Track performance
4. **Integrate with signals** - Connect to signal services
5. **Optimize performance** - Profile and improve

---

**Happy filtering! 🎯**
