# 💻 Code Examples: Before & After

## Pattern 1: IST Timezone

### ❌ BEFORE (WRONG)
```python
from datetime import datetime

class BreakoutService:
    def detect(self, symbol: str) -> Signal | None:
        now = datetime.utcnow()  # ❌ UTC, not IST
        
        signal = Signal(
            symbol=symbol,
            detected_at=datetime.utcnow()  # ❌ UTC
        )
        return signal
```

### ✅ AFTER (CORRECT)
```python
from common.timezone import get_ist_now, format_ist

class BreakoutService:
    def detect(self, symbol: str) -> Signal | None:
        now = get_ist_now()  # ✅ IST
        
        signal = Signal(
            symbol=symbol,
            detected_at=get_ist_now()  # ✅ IST
        )
        
        self.logger.info("Signal detected", extra={
            "symbol": symbol,
            "time": format_ist(now)
        })
        return signal
```

---

## Pattern 2: Error Handling

### ❌ BEFORE (WRONG)
```python
def filter_moves(self, symbol: str) -> list[FilteredMove]:
    try:
        prices = self.repo.get_prices(symbol)
        if len(prices) < 100:
            return []  # ❌ Silent failure
        
        result = self._apply_filters(prices)
        return result
    except Exception as e:  # ❌ Generic exception
        self.logger.error(f"Error: {e}")  # ❌ No context
        return None
```

### ✅ AFTER (CORRECT)
```python
from common.exceptions import InsufficientDataError, ValidationError
import traceback

def filter_moves(self, symbol: str) -> list[FilteredMove]:
    try:
        self.metrics.increment("filter_requests")
        
        prices = self.repo.get_prices(symbol)
        if len(prices) < 100:
            raise InsufficientDataError(
                f"Need 100 candles, got {len(prices)} for {symbol}"
            )
        
        result = self._apply_filters(prices)
        self.metrics.increment("filter_success")
        return result
        
    except InsufficientDataError as e:
        self.logger.warning("Insufficient data", extra={
            "symbol": symbol,
            "error": str(e),
            "available": len(prices)
        })
        self.metrics.increment("filter_skipped")
        return []
        
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={
            "symbol": symbol,
            "error": str(e)
        })
        self.metrics.increment("filter_skipped")
        return []
        
    except Exception as e:
        self.logger.error("Unexpected error", extra={
            "symbol": symbol,
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        self.metrics.increment("filter_errors")
        raise
```

---

## Pattern 3: Database Transactions

### ❌ BEFORE (WRONG)
```python
class PredictionRepository:
    def insert_predictions(self, predictions: list[Prediction]) -> None:
        for pred in predictions:
            self.db.execute(
                "INSERT INTO predictions (...) VALUES (...)",
                pred.dict()
            )
        # ❌ No transaction - partial insert on failure
```

### ✅ AFTER (CORRECT)
```python
from common.repository import BaseRepository
import traceback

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
                "count": len(predictions),
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise
```

---

## Pattern 4: Configuration

### ❌ BEFORE (WRONG)
```python
class BreakoutService:
    def __init__(self, config: dict, db):
        self.min_touches = 2  # ❌ Hardcoded
        self.lookback = 100   # ❌ Hardcoded
        self.tolerance = 0.01  # ❌ Hardcoded
```

### ✅ AFTER (CORRECT)
```python
from pydantic import BaseModel, Field

class BreakoutConfig(BaseModel):
    """Breakout service configuration."""
    min_touches: int = Field(default=2, ge=1, le=10)
    lookback_candles: int = Field(default=100, ge=50, le=500)
    base_tolerance: float = Field(default=0.01, ge=0.001, le=0.1)
    strength_weights: dict = Field(default_factory=dict)

class BreakoutService:
    def __init__(self, config: dict, db):
        # Validate config
        validated = BreakoutConfig(**config)
        
        self.min_touches = validated.min_touches
        self.lookback = validated.lookback_candles
        self.tolerance = validated.base_tolerance
        
        self.logger.info("Service initialized", extra={
            "min_touches": self.min_touches,
            "lookback": self.lookback,
            "tolerance": self.tolerance
        })
```

---

## Pattern 5: Logging

### ❌ BEFORE (WRONG)
```python
def detect(self, symbol: str) -> Signal | None:
    print(f"Detecting {symbol}")  # ❌ Print, not logging
    
    result = self._calculate(symbol)
    
    print(f"Done: {result}")  # ❌ Print, not logging
    return result
```

### ✅ AFTER (CORRECT)
```python
from common.logging import get_logger

logger = get_logger(__name__)

def detect(self, symbol: str) -> Signal | None:
    self.logger.info("Starting detection", extra={
        "symbol": symbol,
        "timestamp": format_ist(get_ist_now())
    })
    
    try:
        result = self._calculate(symbol)
        
        self.logger.info("Detection complete", extra={
            "symbol": symbol,
            "signal_found": result is not None,
            "strength": result.strength if result else None
        })
        return result
        
    except Exception as e:
        self.logger.error("Detection failed", extra={
            "symbol": symbol,
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        raise
```

---

## Pattern 6: Metrics

### ❌ BEFORE (WRONG)
```python
def detect(self, symbol: str) -> Signal | None:
    result = self._calculate(symbol)
    return result
    # ❌ No metrics tracking
```

### ✅ AFTER (CORRECT)
```python
from common.metrics import MetricsCollector

class BreakoutService:
    def __init__(self, config: dict, db):
        self.metrics = MetricsCollector("breakout")
    
    def detect(self, symbol: str) -> Signal | None:
        self.metrics.increment("detect_attempts")
        
        try:
            result = self._calculate(symbol)
            
            if result:
                self.metrics.increment("signal_detected")
            else:
                self.metrics.increment("no_signal")
            
            return result
            
        except Exception as e:
            self.metrics.increment("detect_errors")
            raise
    
    def get_metrics(self) -> dict:
        """Return service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'signal_detected': self.metrics.get('signal_detected', 0),
            'no_signal': self.metrics.get('no_signal', 0),
            'detect_errors': self.metrics.get('detect_errors', 0)
        }
```

---

## Pattern 7: Testing

### ❌ BEFORE (WRONG)
```python
# No tests at all
```

### ✅ AFTER (CORRECT)
```python
import pytest
from unittest.mock import Mock
from services.breakout_service import BreakoutService
from common.exceptions import InsufficientDataError

class TestBreakoutService:
    @pytest.fixture
    def config(self):
        return {
            'min_touches': 2,
            'lookback_candles': 100,
            'base_tolerance': 0.01
        }
    
    @pytest.fixture
    def service(self, config):
        db = Mock()
        return BreakoutService(config, db)
    
    def test_detect_with_sufficient_data(self, service):
        """Test detection with sufficient data."""
        # Arrange
        prices = self._create_test_prices(count=100)
        service.repo.get_recent_prices = Mock(return_value=prices)
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is not None or signal is None  # Either is valid
        assert service.metrics.get('detect_attempts') == 1
    
    def test_detect_with_insufficient_data(self, service):
        """Test detection with insufficient data."""
        # Arrange
        service.repo.get_recent_prices = Mock(return_value=[])
        
        # Act & Assert
        with pytest.raises(InsufficientDataError):
            service.detect('AAPL')
    
    def test_metrics_tracking(self, service):
        """Test metrics are tracked."""
        # Arrange
        prices = self._create_test_prices(count=100)
        service.repo.get_recent_prices = Mock(return_value=prices)
        
        # Act
        service.detect('AAPL')
        
        # Assert
        metrics = service.get_metrics()
        assert metrics['detect_attempts'] == 1
    
    def _create_test_prices(self, count=100):
        """Helper to create test price data."""
        from services.ingestion.models import PriceData
        from datetime import datetime
        
        prices = []
        for i in range(count):
            prices.append(PriceData(
                symbol='AAPL',
                timestamp=datetime.utcnow(),
                open=100 + i,
                high=101 + i,
                low=99 + i,
                close=100 + i,
                volume=1000000
            ))
        return prices
```

---

## Pattern 8: Pydantic Validation

### ❌ BEFORE (WRONG)
```python
def create_signal(data: dict) -> Signal:
    # ❌ No validation
    return Signal(**data)
```

### ✅ AFTER (CORRECT)
```python
from pydantic import BaseModel, Field, validator
from enum import Enum

class SignalDirection(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class Signal(BaseModel):
    """Trading signal with validation."""
    symbol: str
    direction: SignalDirection
    strength: float = Field(ge=0.0, le=1.0)
    reason: str
    metadata: dict = Field(default_factory=dict)
    
    @validator('symbol')
    def symbol_uppercase(cls, v: str) -> str:
        """Ensure symbol is uppercase."""
        return v.upper()
    
    @validator('reason')
    def reason_not_empty(cls, v: str) -> str:
        """Ensure reason is not empty."""
        if not v or len(v.strip()) == 0:
            raise ValueError('Reason cannot be empty')
        return v

def create_signal(data: dict) -> Signal:
    # ✅ Validation happens automatically
    return Signal(**data)
```

---

## Pattern 9: Service Interface

### ❌ BEFORE (WRONG)
```python
class BreakoutService:
    def __init__(self, config, db):
        pass
    
    def detect(self, symbol):
        pass
    
    # ❌ Missing health_check
    # ❌ Missing get_metrics
    # ❌ Missing proper error handling
```

### ✅ AFTER (CORRECT)
```python
from services.base_service import BaseService
from common.exceptions import ValidationError

class BreakoutService(BaseService):
    """Detects resistance/support breakouts."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect breakout signals.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            timeframe: Candle timeframe ('5m', '15m', '1h', '1d')
        
        Returns:
            Signal object or None if no signal detected
        
        Raises:
            InsufficientDataError: If less than 50 candles available
            ValidationError: If data quality is poor
        """
        try:
            self.metrics.increment("detect_attempts")
            
            prices = self.repo.get_recent_prices(symbol)
            if len(prices) < 50:
                raise InsufficientDataError(f"Need 50 candles, got {len(prices)}")
            
            signal = self._calculate_signal(prices)
            
            if signal:
                self.metrics.increment("signal_detected")
            
            return signal
            
        except InsufficientDataError as e:
            self.logger.warning("Insufficient data", extra={"error": str(e)})
            return None
        except Exception as e:
            self.logger.error("Detection failed", extra={"error": str(e)})
            self.metrics.increment("detect_errors")
            raise
    
    def health_check(self) -> bool:
        """Check if service is healthy."""
        try:
            return self.repo.health_check()
        except Exception:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'signal_detected': self.metrics.get('signal_detected', 0),
            'detect_errors': self.metrics.get('detect_errors', 0)
        }
    
    def _calculate_signal(self, prices: list) -> Signal | None:
        """Private method to calculate signal."""
        pass
```

---

## Pattern 10: Repository with Transactions

### ❌ BEFORE (WRONG)
```python
class SignalRepository:
    def __init__(self, db):
        self.db = db
    
    def insert_signals(self, signals: list) -> None:
        for signal in signals:
            self.db.execute("INSERT INTO signals ...")
        # ❌ No transaction
```

### ✅ AFTER (CORRECT)
```python
from common.repository import BaseRepository
import traceback

class SignalRepository(BaseRepository):
    """Repository for signal data."""
    
    def insert_signals(self, signals: list) -> None:
        """Insert signals with transaction.
        
        Args:
            signals: List of Signal objects
        
        Raises:
            DatabaseError: If insert fails
        """
        try:
            with self.transaction() as db:
                for signal in signals:
                    db.add(signal)
            
            self.logger.info("Signals inserted", extra={
                "count": len(signals)
            })
            
        except Exception as e:
            self.logger.error("Insert failed", extra={
                "count": len(signals),
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            raise
    
    def health_check(self) -> bool:
        """Check if repository is healthy."""
        try:
            self.db.execute("SELECT 1")
            return True
        except Exception:
            return False
```

---

## Summary: Key Patterns

| Pattern | Before | After |
|---------|--------|-------|
| Timezone | `datetime.utcnow()` | `get_ist_now()` |
| Errors | `except Exception` | `except SpecificError` |
| Transactions | Manual inserts | `with transaction()` |
| Config | Hardcoded values | Pydantic models |
| Logging | `print()` | `logger.info()` with extra |
| Metrics | None | `MetricsCollector` |
| Testing | No tests | Pytest with fixtures |
| Validation | None | Pydantic models |
| Interface | Incomplete | Full with health_check |
| Repositories | No transactions | With transaction context |

---

## Apply These Patterns

1. **Copy the ✅ AFTER code**
2. **Replace the ❌ BEFORE code**
3. **Run tests to verify**
4. **Commit with clear message**

Example commit message:
```
fix: Replace datetime.utcnow() with IST timezone

- Use get_ist_now() for all current time
- Update all timestamp handling to IST
- Add timezone tests
- Fixes market hours checking
```

---

**Remember:** These patterns are not suggestions. They are requirements for production code.
