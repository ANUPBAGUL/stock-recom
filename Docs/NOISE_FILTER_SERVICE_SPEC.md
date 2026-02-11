# 🔍 Noise Filter Service - Technical Specification

## 📋 Overview

The Noise Filter Service is the first line of defense against false signals. It separates meaningful price movements from random market noise, directly impacting prediction quality.

**Service Type:** Independent module in modular monolith  
**Database Tables Owned:** `filtered_moves`  
**Database Tables Read:** `prices_raw`

---

## 🎯 Purpose & Responsibilities

### **Primary Responsibilities**
1. Filter out insignificant price movements
2. Validate data quality
3. Detect outliers and anomalies
4. Confirm moves with volume and trend
5. Assign confidence scores to filtered moves
6. Persist clean data for downstream services

### **What This Service Does NOT Do**
- Generate trading signals (that's signal services)
- Make predictions (that's confidence engine)
- Fetch data (that's ingestion service)

---

## 🏗️ Service Architecture

### **File Structure**

```
services/noise_filter/
├── __init__.py
├── service.py              # NoiseFilterService class
├── repository.py           # FilteredMoveRepository
├── models.py               # Pydantic models
├── config.py               # Service configuration
├── filters/                # Filter implementations
│   ├── __init__.py
│   ├── statistical.py      # Statistical filters
│   ├── volume.py           # Volume filters
│   ├── trend.py            # Trend filters
│   └── adaptive.py         # Adaptive threshold calculator
└── tests/
    ├── __init__.py
    ├── test_service.py     # Unit tests
    ├── test_filters.py     # Filter tests
    └── test_integration.py # Integration tests
```

---

## 🔧 Core Components

### **1. NoiseFilterService (Main Class)**

```python
class NoiseFilterService(BaseService):
    """
    Independent service for filtering market noise.
    
    Public Interface:
        - filter_moves(symbol, start, end) -> list[FilteredMove]
        - filter_batch(symbols, start, end) -> dict[str, list[FilteredMove]]
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: NoiseFilterConfig, db: Database):
        super().__init__(config, db)
        self.repo = FilteredMoveRepository(db)
        self.statistical_filter = StatisticalFilter(config)
        self.volume_filter = VolumeFilter(config)
        self.trend_filter = TrendFilter(config)
        self.adaptive_calculator = AdaptiveThresholdCalculator(config)
```

### **2. Multi-Layer Filtering Pipeline**

```
Raw Price Data
    ↓
[1] Data Validation
    ↓
[2] Statistical Filter (% threshold + z-score)
    ↓
[3] Volume Confirmation
    ↓
[4] Trend Confirmation
    ↓
[5] Confidence Scoring
    ↓
Filtered Moves (persisted)
```

---

## 📊 Filtering Layers

### **Layer 1: Data Validation**

**Purpose:** Ensure data quality before processing

**Checks:**
- No missing OHLCV values
- High >= Low
- Close within [Low, High]
- Volume >= 0
- No duplicate timestamps
- No impossible price jumps (>50% without news)

**Implementation:**
```python
def _validate_data(self, data: pd.DataFrame) -> ValidationResult:
    """
    Validates raw price data quality.
    Returns: ValidationResult with issues list
    """
    issues = []
    
    # Check for missing values
    if data.isnull().any().any():
        issues.append("Missing OHLCV values")
    
    # Check OHLC consistency
    invalid_ohlc = data[data['high'] < data['low']]
    if not invalid_ohlc.empty:
        issues.append(f"Invalid OHLC: {len(invalid_ohlc)} rows")
    
    # Check for duplicates
    duplicates = data[data.duplicated(subset=['timestamp'])]
    if not duplicates.empty:
        issues.append(f"Duplicate timestamps: {len(duplicates)}")
    
    # Check for suspicious jumps
    data['pct_change'] = data['close'].pct_change()
    suspicious = data[abs(data['pct_change']) > 0.5]
    if not suspicious.empty:
        issues.append(f"Suspicious jumps: {len(suspicious)}")
    
    return ValidationResult(
        is_valid=len(issues) == 0,
        issues=issues
    )
```

---

### **Layer 2: Statistical Filter**

**Purpose:** Remove insignificant price movements

**Methods:**

**A. Percentage Threshold Filter**
```python
def _apply_percentage_filter(
    self, 
    data: pd.DataFrame,
    threshold: float = 0.5
) -> pd.DataFrame:
    """
    Filter moves below percentage threshold.
    
    Args:
        data: Price data with 'pct_change' column
        threshold: Minimum % change (default 0.5%)
    
    Returns:
        Filtered data with significant moves only
    """
    # Calculate percentage change
    data['pct_change'] = abs(data['close'].pct_change() * 100)
    
    # Apply adaptive threshold based on stock volatility
    adaptive_threshold = self.adaptive_calculator.calculate(data)
    
    # Filter
    significant = data[data['pct_change'] >= adaptive_threshold]
    
    self.logger.info("Percentage filter applied", extra={
        "total_moves": len(data),
        "filtered_moves": len(significant),
        "filter_rate": 1 - (len(significant) / len(data))
    })
    
    return significant
```

**B. Z-Score Outlier Detection**
```python
def _detect_outliers(
    self, 
    data: pd.DataFrame,
    threshold: float = 2.5
) -> pd.DataFrame:
    """
    Detect statistical outliers using z-score.
    
    Args:
        data: Price data
        threshold: Z-score threshold (default 2.5)
    
    Returns:
        Data with 'is_outlier' flag
    """
    # Calculate z-score for price changes
    data['z_score'] = (
        (data['pct_change'] - data['pct_change'].mean()) 
        / data['pct_change'].std()
    )
    
    # Flag outliers
    data['is_outlier'] = abs(data['z_score']) > threshold
    
    outlier_count = data['is_outlier'].sum()
    self.logger.info("Outlier detection complete", extra={
        "outliers_found": outlier_count,
        "outlier_rate": outlier_count / len(data)
    })
    
    return data
```

**C. IQR Method (Alternative)**
```python
def _detect_outliers_iqr(self, data: pd.DataFrame) -> pd.DataFrame:
    """
    Detect outliers using Interquartile Range method.
    More robust to extreme values than z-score.
    """
    Q1 = data['pct_change'].quantile(0.25)
    Q3 = data['pct_change'].quantile(0.75)
    IQR = Q3 - Q1
    
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    data['is_outlier'] = (
        (data['pct_change'] < lower_bound) | 
        (data['pct_change'] > upper_bound)
    )
    
    return data
```

---

### **Layer 3: Volume Confirmation**

**Purpose:** Confirm price moves with volume

**Logic:**
- Significant moves should have above-average volume
- Volume spikes without price movement = accumulation/distribution
- Low volume moves are likely noise

**Implementation:**
```python
def _apply_volume_filter(
    self, 
    data: pd.DataFrame,
    min_volume_ratio: float = 1.2
) -> pd.DataFrame:
    """
    Confirm price moves with volume.
    
    Args:
        data: Price data with volume
        min_volume_ratio: Minimum volume vs 20-day avg (default 1.2x)
    
    Returns:
        Data with 'volume_confirmed' flag
    """
    # Calculate 20-day average volume
    data['volume_ma20'] = data['volume'].rolling(window=20).mean()
    
    # Calculate volume ratio
    data['volume_ratio'] = data['volume'] / data['volume_ma20']
    
    # Confirm moves with sufficient volume
    data['volume_confirmed'] = data['volume_ratio'] >= min_volume_ratio
    
    confirmed_count = data['volume_confirmed'].sum()
    self.logger.info("Volume filter applied", extra={
        "total_moves": len(data),
        "volume_confirmed": confirmed_count,
        "confirmation_rate": confirmed_count / len(data)
    })
    
    return data
```

**Volume Spike Detection:**
```python
def _detect_volume_spikes(
    self, 
    data: pd.DataFrame,
    spike_threshold: float = 2.0
) -> pd.DataFrame:
    """
    Detect unusual volume spikes.
    
    Args:
        spike_threshold: Volume ratio threshold (default 2.0x)
    """
    data['is_volume_spike'] = data['volume_ratio'] >= spike_threshold
    
    # Volume spike without price movement = potential accumulation
    data['accumulation_signal'] = (
        data['is_volume_spike'] & 
        (data['pct_change'] < 0.5)
    )
    
    return data
```

---

### **Layer 4: Trend Confirmation**

**Purpose:** Confirm moves align with trend

**Methods:**

**A. SMA-Based Trend Detection**
```python
def _apply_trend_filter(
    self, 
    data: pd.DataFrame,
    short_window: int = 5,
    long_window: int = 20
) -> pd.DataFrame:
    """
    Confirm moves with trend direction.
    
    Args:
        short_window: Short SMA period (default 5)
        long_window: Long SMA period (default 20)
    """
    # Calculate SMAs
    data['sma_short'] = data['close'].rolling(window=short_window).mean()
    data['sma_long'] = data['close'].rolling(window=long_window).mean()
    
    # Determine trend
    data['trend'] = 'sideways'
    data.loc[data['sma_short'] > data['sma_long'], 'trend'] = 'bullish'
    data.loc[data['sma_short'] < data['sma_long'], 'trend'] = 'bearish'
    
    # Calculate trend strength
    data['trend_strength'] = abs(
        (data['sma_short'] - data['sma_long']) / data['sma_long']
    )
    
    # Confirm moves aligned with trend
    data['trend_confirmed'] = (
        ((data['pct_change'] > 0) & (data['trend'] == 'bullish')) |
        ((data['pct_change'] < 0) & (data['trend'] == 'bearish'))
    )
    
    return data
```

**B. Price Position Relative to MAs**
```python
def _calculate_price_position(self, data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate price position relative to moving averages.
    """
    data['price_above_sma20'] = data['close'] > data['sma_long']
    data['price_above_sma50'] = data['close'] > data['close'].rolling(50).mean()
    
    # Strong position = above both MAs
    data['strong_position'] = (
        data['price_above_sma20'] & 
        data['price_above_sma50']
    )
    
    return data
```

---

### **Layer 5: Adaptive Thresholds**

**Purpose:** Adjust thresholds based on stock characteristics

**Implementation:**
```python
class AdaptiveThresholdCalculator:
    """
    Calculates adaptive thresholds based on:
    - Stock volatility (ATR)
    - Price range (penny stock vs large cap)
    - Recent market regime
    """
    
    def calculate(self, data: pd.DataFrame) -> float:
        """
        Calculate adaptive percentage threshold.
        
        Returns:
            Adjusted threshold (0.3% - 2.0%)
        """
        # Base threshold
        base_threshold = self.config.default_threshold  # 0.5%
        
        # Adjust for volatility
        atr = self._calculate_atr(data)
        avg_price = data['close'].mean()
        volatility_pct = (atr / avg_price) * 100
        
        # Adjust for price range
        if avg_price < 5:  # Penny stock
            price_multiplier = 2.0
        elif avg_price < 50:  # Mid-cap
            price_multiplier = 1.0
        else:  # Large-cap
            price_multiplier = 0.7
        
        # Adjust for volatility
        if volatility_pct > 5:  # High volatility
            volatility_multiplier = 1.5
        elif volatility_pct > 2:  # Medium volatility
            volatility_multiplier = 1.0
        else:  # Low volatility
            volatility_multiplier = 0.8
        
        # Calculate final threshold
        adaptive_threshold = (
            base_threshold * 
            price_multiplier * 
            volatility_multiplier
        )
        
        # Clamp to reasonable range
        return max(0.3, min(2.0, adaptive_threshold))
    
    def _calculate_atr(
        self, 
        data: pd.DataFrame, 
        period: int = 14
    ) -> float:
        """Calculate Average True Range"""
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean().iloc[-1]
        
        return atr
```

---

## 🎯 Confidence Scoring

**Purpose:** Assign confidence to each filtered move

**Formula:**
```python
def _calculate_confidence(self, row: pd.Series) -> float:
    """
    Calculate confidence score (0.0 - 1.0) for filtered move.
    
    Factors:
    - Percentage change magnitude (30%)
    - Volume confirmation (25%)
    - Trend alignment (25%)
    - Outlier status (20%)
    """
    score = 0.0
    
    # 1. Magnitude score (0-0.3)
    pct_normalized = min(row['pct_change'] / 5.0, 1.0)  # Cap at 5%
    score += pct_normalized * 0.3
    
    # 2. Volume score (0-0.25)
    if row['volume_confirmed']:
        volume_score = min(row['volume_ratio'] / 3.0, 1.0)  # Cap at 3x
        score += volume_score * 0.25
    
    # 3. Trend score (0-0.25)
    if row['trend_confirmed']:
        trend_score = min(row['trend_strength'] * 10, 1.0)
        score += trend_score * 0.25
    
    # 4. Outlier bonus (0-0.2)
    if row['is_outlier']:
        score += 0.2
    
    return min(score, 1.0)
```

---

## ⚙️ Configuration

```yaml
# config/noise_filter.yaml

thresholds:
  default_pct: 0.5              # Base percentage threshold
  penny_stock_pct: 1.0          # For stocks < $5
  large_cap_pct: 0.3            # For stocks > $50
  min_threshold: 0.3            # Absolute minimum
  max_threshold: 2.0            # Absolute maximum

volume:
  min_ratio: 1.2                # Minimum volume vs 20-day avg
  spike_threshold: 2.0          # Volume spike threshold
  lookback_period: 20           # Days for volume average

trend:
  sma_short: 5                  # Short SMA period
  sma_long: 20                  # Long SMA period
  sma_very_long: 50             # Very long SMA
  min_trend_strength: 0.02      # Minimum trend strength (2%)

outlier:
  z_score_threshold: 2.5        # Z-score for outlier detection
  iqr_multiplier: 1.5           # IQR multiplier
  method: "z_score"             # "z_score" or "iqr"

time_windows:
  opening_minutes: 30           # Opening volatility window
  closing_minutes: 30           # Closing volatility window
  ignore_opening: true          # Ignore first 30 min
  ignore_closing: false         # Don't ignore last 30 min

processing:
  batch_size: 100               # Records per batch
  lookback_candles: 100         # Historical candles needed
  parallel_workers: 4           # Parallel processing workers
  cache_ttl: 3600               # Cache TTL in seconds

confidence:
  magnitude_weight: 0.30        # Weight for price change
  volume_weight: 0.25           # Weight for volume
  trend_weight: 0.25            # Weight for trend
  outlier_weight: 0.20          # Weight for outlier status
```

---

## 📊 Data Models

```python
# models.py

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class TrendType(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"

class FilteredMove(BaseModel):
    """Represents a filtered price move"""
    id: int | None = None
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    pct_change: float
    volume_ratio: float
    trend: TrendType
    trend_strength: float
    is_outlier: bool
    confidence: float = Field(ge=0.0, le=1.0)
    volume_confirmed: bool
    trend_confirmed: bool
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ValidationResult(BaseModel):
    """Data validation result"""
    is_valid: bool
    issues: list[str] = []
    rows_validated: int = 0
    rows_failed: int = 0

class FilteringResult(BaseModel):
    """Result of filtering operation"""
    symbol: str
    total_moves: int
    filtered_moves: int
    filter_rate: float
    avg_confidence: float
    outliers_detected: int
    volume_confirmed: int
    trend_confirmed: int
    processing_time_ms: float
```

---

## 🔍 Error Handling

```python
class NoiseFilterError(Exception):
    """Base exception for noise filter service"""
    pass

class InsufficientDataError(NoiseFilterError):
    """Raised when not enough data for filtering"""
    pass

class DataValidationError(NoiseFilterError):
    """Raised when data validation fails"""
    pass

# Usage in service
def filter_moves(self, symbol: str, start: datetime, end: datetime):
    try:
        data = self.repo.get_raw_prices(symbol, start, end)
        
        if len(data) < self.config.lookback_candles:
            raise InsufficientDataError(
                f"Need {self.config.lookback_candles} candles, got {len(data)}"
            )
        
        validation = self._validate_data(data)
        if not validation.is_valid:
            raise DataValidationError(
                f"Validation failed: {validation.issues}"
            )
        
        # Continue processing...
        
    except InsufficientDataError as e:
        self.logger.warning("Insufficient data", extra={"error": str(e)})
        return []  # Return empty list, not critical
    
    except DataValidationError as e:
        self.logger.error("Data validation failed", extra={"error": str(e)})
        self.metrics.increment("validation_errors")
        raise  # Re-raise, this is critical
    
    except Exception as e:
        self.logger.error("Unexpected error", extra={"error": str(e)})
        self.metrics.increment("unexpected_errors")
        raise
```

---

## 📈 Performance Optimization

### **1. Batch Processing**
```python
def filter_batch(
    self, 
    symbols: list[str], 
    start: datetime, 
    end: datetime
) -> dict[str, list[FilteredMove]]:
    """
    Process multiple symbols in parallel.
    """
    from concurrent.futures import ThreadPoolExecutor
    
    results = {}
    with ThreadPoolExecutor(max_workers=self.config.parallel_workers) as executor:
        futures = {
            executor.submit(self.filter_moves, symbol, start, end): symbol
            for symbol in symbols
        }
        
        for future in futures:
            symbol = futures[future]
            try:
                results[symbol] = future.result()
            except Exception as e:
                self.logger.error(f"Failed to filter {symbol}", extra={"error": str(e)})
                results[symbol] = []
    
    return results
```

### **2. Caching**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def _get_cached_sma(self, symbol: str, period: int, date: datetime) -> float:
    """Cache SMA calculations"""
    pass
```

### **3. Vectorized Operations**
```python
# Use pandas/numpy for vectorized operations
data['pct_change'] = data['close'].pct_change() * 100  # Vectorized
# Instead of: data.apply(lambda row: calculate_pct_change(row))  # Slow
```

---

## 🧪 Testing Strategy

### **Unit Tests**
```python
def test_percentage_filter():
    config = NoiseFilterConfig(default_threshold=0.5)
    service = NoiseFilterService(config, mock_db)
    
    data = create_test_data(pct_changes=[0.3, 0.6, 1.2, 0.4])
    result = service._apply_percentage_filter(data, threshold=0.5)
    
    assert len(result) == 2  # Only 0.6% and 1.2% pass

def test_volume_confirmation():
    service = NoiseFilterService(config, mock_db)
    
    data = create_test_data(
        volumes=[1000, 2000, 1500],  # 20-day avg = 1500
        volume_ratios=[0.67, 1.33, 1.0]
    )
    result = service._apply_volume_filter(data, min_volume_ratio=1.2)
    
    assert result['volume_confirmed'].sum() == 1  # Only 1.33x passes

def test_confidence_scoring():
    service = NoiseFilterService(config, mock_db)
    
    row = pd.Series({
        'pct_change': 2.0,
        'volume_confirmed': True,
        'volume_ratio': 2.5,
        'trend_confirmed': True,
        'trend_strength': 0.05,
        'is_outlier': True
    })
    
    confidence = service._calculate_confidence(row)
    assert 0.7 <= confidence <= 1.0  # High confidence expected
```

### **Integration Tests**
```python
def test_end_to_end_filtering(test_db):
    # Insert test data
    test_db.insert_raw_prices(create_realistic_price_data())
    
    # Run service
    service = NoiseFilterService(config, test_db)
    result = service.filter_moves("AAPL", start_date, end_date)
    
    # Verify
    assert len(result) > 0
    assert all(m.confidence > 0 for m in result)
    assert test_db.count_filtered_moves() == len(result)
```

---

## 📊 Metrics & Monitoring

```python
# Metrics to track
metrics = {
    "filter_requests_total": Counter,
    "filter_success_total": Counter,
    "filter_errors_total": Counter,
    "filter_duration_seconds": Histogram,
    "moves_filtered_total": Counter,
    "filter_rate": Gauge,
    "avg_confidence": Gauge,
    "outliers_detected_total": Counter,
    "validation_errors_total": Counter,
}

# Expose via endpoint
@app.get("/metrics/noise-filter")
def get_noise_filter_metrics():
    return noise_filter_service.get_metrics()
```

---

## ✅ Success Criteria

- [ ] Filters 60-80% of raw price moves
- [ ] Processes 1000+ stocks in < 5 minutes
- [ ] Zero data validation failures on clean data
- [ ] Confidence scores distributed across 0.0-1.0
- [ ] All edge cases handled gracefully
- [ ] 60%+ test coverage
- [ ] All tests passing
- [ ] No Ruff warnings
- [ ] Comprehensive logging
- [ ] Metrics exposed

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Data validation
- [ ] Percentage threshold filter
- [ ] Basic outlier detection
- [ ] Repository implementation
- [ ] Unit tests

**Phase 2: Advanced (Days 3-4)**
- [ ] Volume confirmation
- [ ] Trend confirmation
- [ ] Adaptive thresholds
- [ ] Confidence scoring
- [ ] Integration tests

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation

**Phase 4: Optimization (Days 6-7)**
- [ ] Batch processing
- [ ] Caching
- [ ] Performance tuning
- [ ] Load testing
- [ ] Final testing

---

## 💡 Best Practices

1. **Start Simple** - Get basic filter working first
2. **Validate Early** - Check data quality before processing
3. **Log Everything** - Comprehensive logging for debugging
4. **Test Thoroughly** - Unit + integration tests
5. **Monitor Metrics** - Track filter rates and confidence
6. **Handle Errors** - Graceful degradation
7. **Optimize Later** - Correctness first, speed second
8. **Document Decisions** - Why certain thresholds chosen

---

## 🔗 Dependencies

**Internal:**
- `common.database` - Database connection
- `common.logging` - Structured logging
- `common.metrics` - Metrics collection
- `common.repository` - Base repository

**External:**
- `pandas` - Data manipulation
- `numpy` - Numerical operations
- `pydantic` - Data validation
- `sqlalchemy` - Database ORM

---

This specification provides everything needed to build a robust, production-ready noise filtering service.
