# 🎯 Critical Action Plan - Indian Stock Market System

## Priority 1: IST Timezone Implementation (CRITICAL)

### Issue
All datetime operations use UTC instead of IST (Indian Standard Time, UTC+5:30). This breaks market hours checking and prediction timestamps.

### Current Code (WRONG)
```python
from datetime import datetime
now = datetime.utcnow()  # ❌ UTC, not IST
```

### Required Fix

**Step 1: Update common/timezone.py**

```python
from datetime import datetime, timezone, timedelta
import pytz

IST = pytz.timezone('Asia/Kolkata')
MARKET_HOURS_START = "09:15"
MARKET_HOURS_END = "15:30"

def get_ist_now() -> datetime:
    """Get current time in IST."""
    return datetime.now(IST)

def is_market_hours(dt: datetime | None = None) -> bool:
    """Check if time is within market hours (09:15-15:30 IST, Mon-Fri)."""
    if dt is None:
        dt = get_ist_now()
    
    # Convert to IST if needed
    if dt.tzinfo is None:
        dt = IST.localize(dt)
    else:
        dt = dt.astimezone(IST)
    
    # Check weekday (0=Monday, 4=Friday)
    if dt.weekday() > 4:
        return False
    
    start_time = datetime.strptime(MARKET_HOURS_START, "%H:%M").time()
    end_time = datetime.strptime(MARKET_HOURS_END, "%H:%M").time()
    
    return start_time <= dt.time() <= end_time

def format_ist(dt: datetime) -> str:
    """Format datetime as IST string."""
    if dt.tzinfo is None:
        dt = IST.localize(dt)
    else:
        dt = dt.astimezone(IST)
    return dt.strftime("%Y-%m-%d %H:%M:%S %Z")

def to_ist(dt: datetime) -> datetime:
    """Convert any datetime to IST."""
    if dt.tzinfo is None:
        return IST.localize(dt)
    return dt.astimezone(IST)
```

**Step 2: Update all services to use IST**

Replace all occurrences:
```python
# ❌ OLD
from datetime import datetime
now = datetime.utcnow()
detected_at = datetime.utcnow()

# ✅ NEW
from common.timezone import get_ist_now, format_ist
now = get_ist_now()
detected_at = get_ist_now()
```

**Step 3: Update scheduler to check market hours**

```python
# orchestrator/scheduler.py
from common.timezone import is_market_hours, get_ist_now

def schedule_prediction_pipeline():
    """Schedule prediction pipeline every 5 minutes during market hours."""
    
    def job():
        if not is_market_hours():
            logger.info("Outside market hours, skipping")
            return
        
        logger.info("Running prediction pipeline", extra={
            "time": format_ist(get_ist_now())
        })
        pipeline.generate_predictions_batch(symbols)
    
    scheduler.add_job(
        job,
        'interval',
        minutes=5,
        id='prediction_pipeline'
    )
```

**Step 4: Update database schema**

All timestamp columns should store IST:
```sql
ALTER TABLE predictions ADD COLUMN predicted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE signals ADD COLUMN detected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
ALTER TABLE signal_performance ADD COLUMN tracked_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP;
```

### Verification
```python
# Test IST implementation
from common.timezone import get_ist_now, is_market_hours, format_ist

now = get_ist_now()
print(f"Current time: {format_ist(now)}")
print(f"Market hours: {is_market_hours(now)}")

# Should print something like:
# Current time: 2024-01-15 14:30:00 IST
# Market hours: True (if between 09:15-15:30 on weekday)
```

---

## Priority 2: Test Coverage (CRITICAL)

### Current State
- Test coverage: <30%
- Required: 80%+
- Missing: Unit tests, integration tests, E2E tests

### Action: Create Test Structure

**Step 1: Create test files for each service**

```
services/
├── breakout/
│   └── tests/
│       ├── __init__.py
│       ├── test_service.py
│       └── test_integration.py
├── momentum/
│   └── tests/
│       ├── __init__.py
│       ├── test_service.py
│       └── test_integration.py
├── volume_anomaly/
│   └── tests/
│       ├── __init__.py
│       ├── test_service.py
│       └── test_integration.py
└── [other services...]
```

**Step 2: Create test template**

```python
# services/breakout/tests/test_service.py
import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from services.breakout_service import BreakoutService
from services.base_signal_service import Signal, SignalDirection

class TestBreakoutService:
    @pytest.fixture
    def config(self):
        return {
            'base_tolerance': 0.01,
            'min_touches': 2,
            'lookback_candles': 100,
            'strength_weights': {
                'magnitude': 0.30,
                'touches': 0.40,
                'age': 0.30
            }
        }
    
    @pytest.fixture
    def mock_db(self):
        return Mock()
    
    @pytest.fixture
    def service(self, config, mock_db):
        return BreakoutService(config, mock_db)
    
    def test_detect_resistance_breakout(self, service):
        """Test detection of resistance breakout."""
        # Arrange
        prices = self._create_test_prices(
            highs=[100, 101, 100, 102, 103],  # Breakout above 102
            lows=[98, 99, 98, 100, 101],
            closes=[100, 101, 100, 102, 103]
        )
        service.repo.get_recent_prices = Mock(return_value=prices)
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is not None
        assert signal.direction == SignalDirection.BUY
        assert signal.strength > 0.5
        assert 'resistance_level' in signal.metadata
    
    def test_detect_insufficient_data(self, service):
        """Test handling of insufficient data."""
        # Arrange
        service.repo.get_recent_prices = Mock(return_value=[])
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is None
    
    def test_metrics_tracking(self, service):
        """Test metrics are tracked."""
        # Arrange
        prices = self._create_test_prices()
        service.repo.get_recent_prices = Mock(return_value=prices)
        
        # Act
        service.detect('AAPL')
        
        # Assert
        metrics = service.get_metrics()
        assert metrics['detect_attempts'] > 0
    
    def _create_test_prices(self, highs=None, lows=None, closes=None):
        """Helper to create test price data."""
        from services.ingestion.models import PriceData
        
        if highs is None:
            highs = [100 + i for i in range(100)]
        if lows is None:
            lows = [99 + i for i in range(100)]
        if closes is None:
            closes = [100 + i for i in range(100)]
        
        prices = []
        for i, (h, l, c) in enumerate(zip(highs, lows, closes)):
            prices.append(PriceData(
                symbol='AAPL',
                timestamp=datetime.utcnow(),
                open=c - 0.5,
                high=h,
                low=l,
                close=c,
                volume=1000000
            ))
        return prices
```

**Step 3: Run tests and measure coverage**

```bash
# Run tests with coverage
pytest --cov=services --cov-report=html --cov-report=term-missing

# Target: 80%+ coverage
# Current: <30%
# Gap: ~50 percentage points
```

---

## Priority 3: Error Handling (CRITICAL)

### Issue
Inconsistent error handling with generic `Exception` catching.

### Current Code (WRONG)
```python
try:
    result = self.repo.get_prices(symbol)
except Exception as e:
    self.logger.error("Failed", extra={"error": str(e)})
    return None
```

### Required Fix

**Step 1: Define custom exceptions**

```python
# common/exceptions.py
class StockPredictionError(Exception):
    """Base exception for all stock prediction errors."""
    pass

class InsufficientDataError(StockPredictionError):
    """Raised when insufficient data available."""
    pass

class ValidationError(StockPredictionError):
    """Raised when validation fails."""
    pass

class APIError(StockPredictionError):
    """Raised when external API fails."""
    pass

class DatabaseError(StockPredictionError):
    """Raised when database operation fails."""
    pass

class ConfigurationError(StockPredictionError):
    """Raised when configuration is invalid."""
    pass
```

**Step 2: Update all services to use custom exceptions**

```python
# services/breakout_service.py
from common.exceptions import InsufficientDataError, ValidationError
import traceback

def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
    """Detect breakout signals."""
    try:
        self.metrics.increment("detect_attempts")
        
        prices = self.repo.get_recent_prices(symbol, lookback=self.lookback)
        if len(prices) < 50:
            raise InsufficientDataError(
                f"Need 50 candles, got {len(prices)} for {symbol}"
            )
        
        data = self._prices_to_dataframe(prices)
        
        # ... rest of logic
        
        return signal
        
    except InsufficientDataError as e:
        self.logger.warning("Insufficient data", extra={
            "symbol": symbol,
            "error": str(e)
        })
        self.metrics.increment("detection_skipped")
        return None
        
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={
            "symbol": symbol,
            "error": str(e)
        })
        self.metrics.increment("detection_skipped")
        return None
        
    except Exception as e:
        self.logger.error("Unexpected error", extra={
            "symbol": symbol,
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        self.metrics.increment("detection_errors")
        raise
```

**Step 3: Add error handling tests**

```python
def test_insufficient_data_error(self, service):
    """Test InsufficientDataError is raised."""
    service.repo.get_recent_prices = Mock(return_value=[])
    
    with pytest.raises(InsufficientDataError):
        service.detect('AAPL')

def test_validation_error_handling(self, service):
    """Test ValidationError is caught and logged."""
    service.repo.get_recent_prices = Mock(
        side_effect=ValidationError("Invalid data")
    )
    
    signal = service.detect('AAPL')
    
    assert signal is None
```

---

## Priority 4: Database Transactions (HIGH)

### Issue
No explicit transaction management in repositories.

### Current Code (WRONG)
```python
def insert_predictions(self, predictions: list[Prediction]) -> None:
    for pred in predictions:
        self.db.execute(
            "INSERT INTO predictions (...) VALUES (...)",
            pred.dict()
        )
```

### Required Fix

**Step 1: Update repository base class**

```python
# common/repository.py
from sqlalchemy.orm import Session
from contextlib import contextmanager

class BaseRepository:
    def __init__(self, db: Session):
        self.db = db
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        try:
            yield self.db
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise
```

**Step 2: Update all repositories to use transactions**

```python
# services/confidence_engine_repository.py
from common.repository import BaseRepository

class PredictionRepository(BaseRepository):
    def insert_predictions(self, predictions: list[Prediction]) -> None:
        """Insert predictions with transaction."""
        try:
            with self.transaction() as db:
                for pred in predictions:
                    db.add(pred)
            
            self.logger.info("Predictions inserted", extra={
                "count": len(predictions)
            })
        except Exception as e:
            self.logger.error("Insert failed", extra={
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise
```

**Step 3: Add transaction tests**

```python
def test_transaction_rollback(self, test_db):
    """Test transaction rollback on error."""
    repo = PredictionRepository(test_db)
    
    predictions = [
        Prediction(symbol='AAPL', action='BUY', confidence=0.8),
        Prediction(symbol='INVALID', action='BUY', confidence=0.8)  # Will fail
    ]
    
    with pytest.raises(Exception):
        repo.insert_predictions(predictions)
    
    # Verify no predictions were inserted
    count = test_db.query(Prediction).count()
    assert count == 0
```

---

## Priority 5: Configuration Externalization (HIGH)

### Issue
Some hardcoded values in services instead of YAML config.

### Current Code (WRONG)
```python
class BreakoutService:
    def __init__(self, config: dict, db):
        self.min_touches = 2  # ❌ Hardcoded
        self.lookback = 100   # ❌ Hardcoded
```

### Required Fix

**Step 1: Create complete YAML configs**

```yaml
# config/signal_services.yaml
breakout:
  base_tolerance: 0.01
  min_touches: 2
  lookback_candles: 100
  strength_weights:
    magnitude: 0.30
    touches: 0.40
    age: 0.30

momentum:
  rsi_period: 14
  macd_fast: 12
  macd_slow: 26
  macd_signal: 9
  adx_period: 14
  strength_weights:
    rsi: 0.33
    macd: 0.33
    adx: 0.34

volume_anomaly:
  lookback_candles: 20
  spike_threshold: 2.0
  strength_weights:
    spike: 0.50
    accumulation: 0.50
```

**Step 2: Load config in services**

```python
# services/breakout_service.py
from pydantic import BaseModel, Field

class BreakoutConfig(BaseModel):
    base_tolerance: float = Field(default=0.01, ge=0.001, le=0.1)
    min_touches: int = Field(default=2, ge=1, le=10)
    lookback_candles: int = Field(default=100, ge=50, le=500)
    strength_weights: dict = Field(default_factory=dict)

class BreakoutService(BaseSignalService):
    def __init__(self, config: dict, db):
        # Validate config
        validated_config = BreakoutConfig(**config)
        super().__init__(validated_config.dict(), db)
        
        self.min_touches = validated_config.min_touches
        self.lookback = validated_config.lookback_candles
```

**Step 3: Add config validation tests**

```python
def test_config_validation(self):
    """Test config validation."""
    # Valid config
    config = {
        'base_tolerance': 0.01,
        'min_touches': 2,
        'lookback_candles': 100
    }
    service = BreakoutService(config, Mock())
    assert service.min_touches == 2
    
    # Invalid config
    invalid_config = {
        'base_tolerance': 1.5,  # Too high
        'min_touches': 2,
        'lookback_candles': 100
    }
    with pytest.raises(ValidationError):
        BreakoutService(invalid_config, Mock())
```

---

## Priority 6: Alembic Migrations (HIGH)

### Issue
No database schema versioning or migration capability.

### Action: Set up Alembic

**Step 1: Initialize Alembic**

```bash
alembic init alembic
```

**Step 2: Configure alembic.ini**

```ini
sqlalchemy.url = postgresql://user:password@localhost/stock_predictions
```

**Step 3: Create initial migration**

```bash
alembic revision --autogenerate -m "Initial schema"
```

**Step 4: Create migration script**

```python
# alembic/versions/001_initial_schema.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'predictions',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('symbol', sa.String(10), nullable=False),
        sa.Column('action', sa.String(10), nullable=False),
        sa.Column('confidence', sa.Float, nullable=False),
        sa.Column('predicted_at', sa.DateTime(timezone=True), nullable=False),
        sa.Index('idx_predictions_symbol_time', 'symbol', 'predicted_at')
    )

def downgrade():
    op.drop_table('predictions')
```

**Step 5: Run migrations**

```bash
alembic upgrade head
```

---

## Implementation Timeline

### Week 1 (CRITICAL)
- [ ] Day 1-2: Fix IST timezone (all services)
- [ ] Day 2-3: Create test structure and write 20+ tests
- [ ] Day 3-4: Define custom exceptions and update error handling
- [ ] Day 4-5: Run ruff and fix all warnings

### Week 2 (HIGH)
- [ ] Day 1-2: Implement database transactions
- [ ] Day 2-3: Complete configuration externalization
- [ ] Day 3-4: Set up Alembic migrations
- [ ] Day 4-5: Write 30+ more tests (target 50% coverage)

### Week 3 (HIGH)
- [ ] Day 1-2: Write integration tests
- [ ] Day 2-3: Write E2E tests
- [ ] Day 3-4: Achieve 80%+ coverage
- [ ] Day 4-5: Performance optimization

---

## Verification Checklist

### IST Timezone
- [ ] All `datetime.utcnow()` replaced with `get_ist_now()`
- [ ] Market hours checking works correctly
- [ ] Timestamps stored in IST
- [ ] Tests pass for timezone functions

### Test Coverage
- [ ] 80%+ coverage achieved
- [ ] All services have unit tests
- [ ] Integration tests written
- [ ] E2E tests written

### Error Handling
- [ ] Custom exceptions defined
- [ ] All services use custom exceptions
- [ ] Error handling tests written
- [ ] Traceback included in error logs

### Database Transactions
- [ ] All repositories use transactions
- [ ] Rollback tests written
- [ ] Data consistency verified

### Configuration
- [ ] All hardcoded values moved to YAML
- [ ] Config validation implemented
- [ ] Config tests written

### Alembic
- [ ] Alembic initialized
- [ ] Initial migration created
- [ ] Migration/rollback tested

---

## Success Metrics

After completing this action plan:

| Metric | Target | Verification |
|--------|--------|--------------|
| IST Timezone | 100% | `pytest tests/test_timezone.py` |
| Test Coverage | 80%+ | `pytest --cov` |
| Custom Exceptions | 100% | Code review |
| Transactions | 100% | Code review |
| Configuration | 100% | Code review |
| Ruff Warnings | 0 | `ruff check .` |

---

## Conclusion

This action plan addresses the 5 critical issues preventing production deployment:

1. **IST Timezone** - Market hours checking depends on this
2. **Test Coverage** - 80%+ required for reliability
3. **Error Handling** - Consistent patterns needed
4. **Database Transactions** - Data consistency critical
5. **Configuration** - Externalization required

Estimated effort: 2-3 weeks with focused execution.

After completing these items, the system will be ready for production deployment.
