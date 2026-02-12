# 📝 Coding Standards & Best Practices

## Overview

All code must follow these standards. No exceptions. This ensures consistency, maintainability, and quality across all 13 services.

---

## 1. Type Hints (MANDATORY)

**Every function must have type hints.**

```python
# ✅ CORRECT
def calculate_confidence(
    signals: Dict[str, float],
    regime: str
) -> float:
    """Calculate prediction confidence."""
    pass

# ❌ WRONG
def calculate_confidence(signals, regime):
    pass
```

**Rules:**
- All parameters must have type hints
- All return values must have type hints
- Use `Optional[T]` for nullable values
- Use `Union[T1, T2]` for multiple types
- Use `List[T]`, `Dict[K, V]`, `Tuple[T, ...]` for collections
- Use `|` syntax for unions (Python 3.10+): `str | None`

---

## 2. Docstrings (Google Style)

**Every public function/class must have a docstring.**

```python
# ✅ CORRECT
def filter_moves(
    self,
    symbol: str,
    start: datetime,
    end: datetime
) -> list[FilteredMove]:
    """Filter price moves to remove noise.
    
    Applies multi-layer filtering: statistical, volume, trend.
    
    Args:
        symbol: Stock symbol (e.g., 'AAPL')
        start: Start date for filtering
        end: End date for filtering
    
    Returns:
        List of filtered moves with confidence scores (0-1)
    
    Raises:
        InsufficientDataError: If less than 100 candles available
        ValidationError: If data quality is poor
    
    Example:
        >>> service = NoiseFilterService(config, db)
        >>> moves = service.filter_moves('AAPL', start, end)
        >>> len(moves)
        42
    """
    pass

# ❌ WRONG
def filter_moves(symbol, start, end):
    # Filter moves
    pass
```

**Rules:**
- One-line summary (ends with period)
- Blank line
- Detailed description (if needed)
- Args section (all parameters)
- Returns section (what it returns)
- Raises section (exceptions it can raise)
- Example section (optional but recommended)

---

## 3. Code Organization

### File Structure

```python
# 1. Imports (organized)
from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
from pydantic import BaseModel, Field

from common.database import Database
from common.logging import get_logger
from common.exceptions import ValidationError

# 2. Constants
DEFAULT_THRESHOLD = 0.5
MAX_RETRIES = 3

# 3. Pydantic Models
class FilteredMove(BaseModel):
    symbol: str
    confidence: float = Field(ge=0.0, le=1.0)

# 4. Main Class
class NoiseFilterService:
    def __init__(self, config: dict, db: Database):
        pass
    
    def public_method(self) -> str:
        pass
    
    def _private_method(self) -> str:
        pass

# 5. Helper Functions (if any)
def _helper_function() -> None:
    pass
```

**Rules:**
- Imports at top (stdlib, third-party, local)
- Constants in UPPER_CASE
- Pydantic models before classes
- Public methods before private methods
- Private methods start with `_`
- Helper functions at bottom

---

## 4. Naming Conventions

```python
# Classes: PascalCase
class NoiseFilterService:
    pass

# Functions/Methods: snake_case
def filter_moves(self) -> None:
    pass

# Constants: UPPER_CASE
MAX_RETRIES = 3
DEFAULT_THRESHOLD = 0.5

# Private: _leading_underscore
def _private_method(self) -> None:
    pass

# Variables: snake_case
filtered_moves = []
confidence_score = 0.75

# Boolean: is_/has_/can_
is_valid = True
has_data = False
can_trade = True
```

---

## 5. Pydantic Validation

**All inputs must be validated with Pydantic.**

```python
# ✅ CORRECT
from pydantic import BaseModel, Field, validator

class Signal(BaseModel):
    symbol: str
    strength: float = Field(ge=0.0, le=1.0)
    direction: str
    
    @validator('symbol')
    def symbol_uppercase(cls, v: str) -> str:
        return v.upper()
    
    @validator('direction')
    def direction_valid(cls, v: str) -> str:
        if v not in ['BUY', 'SELL']:
            raise ValueError('Must be BUY or SELL')
        return v

# ❌ WRONG
def create_signal(symbol, strength, direction):
    if strength < 0 or strength > 1:
        raise ValueError('Invalid strength')
    # ... manual validation
```

**Rules:**
- Use Pydantic for all data models
- Use `Field()` for constraints
- Use `@validator` for custom validation
- Never accept raw dictionaries
- Always validate at service boundaries

---

## 6. Error Handling

**Use custom exceptions, never bare `except`.**

```python
# ✅ CORRECT
from common.exceptions import ValidationError, InsufficientDataError

try:
    data = self.repo.get_prices(symbol)
    if len(data) < 100:
        raise InsufficientDataError(f"Need 100 candles, got {len(data)}")
except InsufficientDataError as e:
    self.logger.warning("Insufficient data", extra={"error": str(e)})
    return None
except Exception as e:
    self.logger.error("Unexpected error", extra={"error": str(e)})
    raise

# ❌ WRONG
try:
    data = self.repo.get_prices(symbol)
except:
    pass
```

**Rules:**
- Define custom exceptions in `common/exceptions.py`
- Catch specific exceptions, not generic `Exception`
- Never use bare `except:`
- Log all exceptions with context
- Re-raise if you can't handle it

---

## 7. Logging

**Use structured JSON logging.**

```python
# ✅ CORRECT
from common.logging import get_logger

logger = get_logger(__name__)

logger.info("Filtering complete", extra={
    "symbol": "AAPL",
    "filtered_count": 42,
    "duration_ms": 1250
})

logger.warning("Stale data detected", extra={
    "symbol": "AAPL",
    "age_minutes": 35
})

logger.error("API failed", extra={
    "symbol": "AAPL",
    "error": str(e),
    "traceback": traceback.format_exc()
})

# ❌ WRONG
print(f"Filtering {symbol}")
logger.info(f"Filtering {symbol}")
```

**Rules:**
- Use `get_logger(__name__)` in each module
- Use `extra={}` for structured data
- Never use f-strings in log messages
- Include context: symbol, duration, counts, etc.
- Use appropriate levels: DEBUG, INFO, WARNING, ERROR

---

## 8. Testing

**Minimum 80% code coverage required.**

```python
# ✅ CORRECT
import pytest
from unittest.mock import Mock, patch

class TestNoiseFilterService:
    @pytest.fixture
    def service(self):
        config = {"threshold": 0.5}
        db = Mock()
        return NoiseFilterService(config, db)
    
    def test_filter_moves_basic(self, service):
        # Arrange
        data = create_test_data()
        service.repo.get_prices = Mock(return_value=data)
        
        # Act
        result = service.filter_moves("AAPL")
        
        # Assert
        assert len(result) > 0
        assert all(m.confidence > 0 for m in result)
    
    def test_filter_moves_insufficient_data(self, service):
        # Arrange
        service.repo.get_prices = Mock(return_value=[])
        
        # Act & Assert
        with pytest.raises(InsufficientDataError):
            service.filter_moves("AAPL")
    
    def test_filter_moves_integration(self, test_db):
        # Use real database
        service = NoiseFilterService(config, test_db)
        test_db.insert_prices(test_data)
        
        result = service.filter_moves("AAPL")
        
        assert len(result) > 0
```

**Rules:**
- Use pytest for all tests
- Use fixtures for setup
- Use mocks for dependencies
- Test happy path + error cases
- Use descriptive test names: `test_<function>_<scenario>`
- Arrange-Act-Assert pattern
- Minimum 80% coverage (check with `pytest --cov`)

---

## 9. Database Transactions

**Always use transactions for data modifications.**

```python
# ✅ CORRECT
def insert_predictions(self, predictions: list[Prediction]) -> None:
    """Insert predictions with transaction."""
    try:
        with self.db.transaction():
            for pred in predictions:
                self.db.execute(
                    "INSERT INTO predictions (...) VALUES (...)",
                    pred.dict()
                )
        self.logger.info("Predictions inserted", extra={
            "count": len(predictions)
        })
    except Exception as e:
        self.logger.error("Insert failed", extra={"error": str(e)})
        raise

# ❌ WRONG
for pred in predictions:
    self.db.execute("INSERT INTO predictions (...) VALUES (...)", pred.dict())
```

**Rules:**
- Use `with self.db.transaction():` for all writes
- Automatic rollback on exception
- Log success and failures
- Never commit manually

---

## 10. Configuration Management

**No hardcoded values. Everything in config.**

```python
# ✅ CORRECT
# config/noise_filter.yaml
thresholds:
  default_pct: 0.5
  min_threshold: 0.3
  max_threshold: 2.0

# services/noise_filter/config.py
from pydantic import BaseModel

class NoiseFilterConfig(BaseModel):
    default_pct: float = 0.5
    min_threshold: float = 0.3
    max_threshold: float = 2.0

# services/noise_filter/service.py
def __init__(self, config: NoiseFilterConfig, db: Database):
    self.config = config
    self.threshold = config.default_pct

# ❌ WRONG
def filter_moves(self):
    threshold = 0.5  # Hardcoded!
```

**Rules:**
- All parameters in YAML config files
- Load config in `__init__`
- Use Pydantic for config validation
- Environment variables override config
- No magic numbers in code

---

## 11. Metrics Collection

**Every service must expose metrics.**

```python
# ✅ CORRECT
from common.metrics import MetricsCollector

class NoiseFilterService:
    def __init__(self, config, db):
        self.metrics = MetricsCollector("noise_filter")
    
    def filter_moves(self, symbol):
        self.metrics.increment("filter_requests")
        
        try:
            result = self._do_filter(symbol)
            self.metrics.increment("filter_success")
            return result
        except Exception as e:
            self.metrics.increment("filter_errors")
            raise
    
    def get_metrics(self) -> dict:
        return self.metrics.get_all()

# ❌ WRONG
def filter_moves(self, symbol):
    # No metrics
    pass
```

**Rules:**
- Create `MetricsCollector` in `__init__`
- Increment counters for requests/successes/errors
- Track duration with histograms
- Expose via `get_metrics()` method
- Metrics endpoint: `GET /metrics`

---

## 12. Retry Logic

**Use exponential backoff for I/O operations.**

```python
# ✅ CORRECT
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
def fetch_data(self, symbol: str) -> dict:
    """Fetch with automatic retry."""
    return self.api.get_prices(symbol)

# ❌ WRONG
def fetch_data(self, symbol):
    for i in range(3):
        try:
            return self.api.get_prices(symbol)
        except:
            pass
```

**Rules:**
- Use `@retry` decorator from tenacity
- Max 3 attempts for most operations
- Exponential backoff: 2s, 4s, 8s
- Log each retry attempt
- Raise after max attempts

---

## 13. Code Style

**Follow PEP 8 + Ruff linting.**

```python
# ✅ CORRECT
# Line length: max 100 characters
def calculate_confidence(
    signals: Dict[str, float],
    regime: str,
    multiplier: float
) -> float:
    """Calculate confidence with regime adjustment."""
    raw_score = sum(signals.values()) / len(signals)
    adjusted = raw_score * multiplier
    return min(adjusted, 1.0)

# Spacing
x = 1
y = 2
z = x + y

# ❌ WRONG
def calculate_confidence(signals,regime,multiplier):return sum(signals.values())/len(signals)*multiplier

x=1;y=2;z=x+y
```

**Rules:**
- Max 100 characters per line
- 4 spaces for indentation (never tabs)
- 2 blank lines between classes
- 1 blank line between methods
- No trailing whitespace
- Run `ruff check .` before commit

---

## 14. Timezone Standards (IST)

**All times must be in IST (Indian Standard Time, UTC+5:30).**

```python
# ✅ CORRECT - Use IST
from common.timezone import get_ist_now, is_market_hours, format_ist

now = get_ist_now()  # Current time in IST

if is_market_hours(now):
    logger.info("Processing", extra={"time": format_ist(now)})

# ❌ WRONG - UTC or naive datetime
from datetime import datetime

now = datetime.now()  # Naive, no timezone
now = datetime.utcnow()  # UTC, not IST
```

**Rules:**
- Always use `get_ist_now()` for current time
- Always check market hours with `is_market_hours()`
- Always format timestamps with `format_ist()`
- Never use `datetime.now()` or `datetime.utcnow()`
- Store all timestamps in IST
- Return all timestamps as IST in API responses
- Market hours: 09:15 - 15:30 IST, Monday-Friday

---

## 15. Minimal Code Philosophy

**Write only code that directly solves the problem.**

```python
# ✅ CORRECT - Minimal, focused
def calculate_rsi(prices: list[float], period: int = 14) -> float:
    """Calculate RSI indicator."""
    deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
    gains = sum(d for d in deltas if d > 0) / period
    losses = sum(-d for d in deltas if d < 0) / period
    rs = gains / losses if losses != 0 else 0
    return 100 - (100 / (1 + rs))

# ❌ WRONG - Verbose, over-engineered
class RSICalculator:
    def __init__(self, config):
        self.config = config
        self.logger = get_logger(__name__)
        self.cache = {}
    
    def calculate_rsi(self, prices, period=14):
        if prices in self.cache:
            return self.cache[prices]
        
        try:
            deltas = []
            for i in range(1, len(prices)):
                delta = prices[i] - prices[i-1]
                deltas.append(delta)
            
            gains = []
            losses = []
            for delta in deltas:
                if delta > 0:
                    gains.append(delta)
                else:
                    losses.append(-delta)
            
            avg_gain = sum(gains) / period
            avg_loss = sum(losses) / period
            
            if avg_loss == 0:
                rs = 0
            else:
                rs = avg_gain / avg_loss
            
            rsi = 100 - (100 / (1 + rs))
            self.cache[prices] = rsi
            return rsi
        except Exception as e:
            self.logger.error(f"RSI calculation failed: {e}")
            raise
```

**Rules:**
- Write only what's needed
- No premature optimization
- No unnecessary abstractions
- No over-engineering
- Delete unused code immediately

---

## 15. Service Interface Pattern

**Every service follows this pattern.**

```python
# ✅ CORRECT
from services.base_service import BaseService

class NoiseFilterService(BaseService):
    """Filter price moves to remove noise."""
    
    def __init__(self, config: NoiseFilterConfig, db: Database):
        super().__init__(config, db)
        self.repo = FilteredMoveRepository(db)
    
    # Public interface
    def filter_moves(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> list[FilteredMove]:
        """Main entry point."""
        try:
            self.metrics.increment("filter_requests")
            data = self.repo.get_prices(symbol, start, end)
            result = self._apply_filters(data)
            self.metrics.increment("filter_success")
            return result
        except Exception as e:
            self.logger.error("Filter failed", extra={"error": str(e)})
            self.metrics.increment("filter_errors")
            raise
    
    def get_metrics(self) -> dict:
        """Return service metrics."""
        return self.metrics.get_all()
    
    def health_check(self) -> bool:
        """Check if service is healthy."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    # Private methods
    def _apply_filters(self, data: pd.DataFrame) -> list[FilteredMove]:
        """Apply all filters."""
        pass
```

**Rules:**
- Inherit from `BaseService`
- Public methods first
- Private methods last (start with `_`)
- Always implement `get_metrics()`
- Always implement `health_check()`
- Log all errors with context

---

## 16. Checklist Before Commit

```
□ Type hints on all functions
□ Docstrings on all public functions
□ No hardcoded values (use config)
□ All inputs validated with Pydantic
□ Custom exceptions used (no bare except)
□ Structured logging with extra={}
□ Metrics collected (increment/histogram)
□ Tests written (80%+ coverage)
□ All tests passing
□ Ruff linting: ruff check .
□ No trailing whitespace
□ Max 100 characters per line
□ Minimal code (no over-engineering)
□ Database transactions for writes
□ Error handling with retries
□ Configuration in YAML (no hardcoding)
```

---

## 17. Code Review Criteria

**All code must pass these checks:**

1. **Correctness** - Does it solve the problem?
2. **Clarity** - Is it easy to understand?
3. **Consistency** - Does it follow standards?
4. **Coverage** - Are there tests? (80%+ required)
5. **Performance** - Is it efficient?
6. **Security** - Are inputs validated?
7. **Maintainability** - Can others modify it?
8. **Documentation** - Are docstrings complete?

---

## 18. Common Mistakes to Avoid

```python
# ❌ No type hints
def calculate(x, y):
    return x + y

# ❌ No docstring
def filter_data(data):
    pass

# ❌ Hardcoded values
threshold = 0.5

# ❌ No validation
def create_signal(data):
    return Signal(**data)

# ❌ Bare except
try:
    do_something()
except:
    pass

# ❌ No logging
result = process()

# ❌ No metrics
def important_function():
    pass

# ❌ No tests
def critical_logic():
    pass

# ❌ Over-engineering
class ComplexFactory:
    pass
```

---

## Summary

**Golden Rules:**

1. **Type hints everywhere** - No exceptions
2. **Docstrings for all public code** - Google style
3. **Pydantic validation** - All inputs
4. **Custom exceptions** - Never bare except
5. **Structured logging** - With context
6. **Metrics collection** - Every service
7. **80%+ test coverage** - Minimum
8. **Ruff linting** - Zero warnings
9. **No hardcoded values** - Use config
10. **Minimal code** - Only what's needed

**Follow these standards and the codebase will be maintainable, testable, and production-ready.**
