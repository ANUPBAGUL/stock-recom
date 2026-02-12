# 🚀 Implementation Guide: Apply Fixes to All Services

## Quick Reference

All services need these 3 fixes applied:

1. **IST Timezone** - Replace `datetime.utcnow()` with `get_ist_now()`
2. **Custom Exceptions** - Use specific exception types
3. **Transactions** - Use `with self.transaction():`

---

## Service Update Checklist

### ✅ Already Fixed
- [x] breakout_service.py
- [x] momentum_service.py
- [x] base_signal_service.py
- [x] orchestrator_pipeline.py

### 🔄 Need Fixing

#### 1. volume_anomaly_service.py
```python
# Add imports
from common.timezone import get_ist_now, format_ist
from common.exceptions import InsufficientDataError, ValidationError
import traceback

# Update detect method
def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
    try:
        self.metrics.increment("detect_attempts")
        
        prices = self.repo.get_recent_prices(symbol, lookback=self.lookback)
        if len(prices) < 20:
            raise InsufficientDataError(f"Need 20 candles, got {len(prices)}")
        
        # ... rest of logic
        
        return signal
        
    except InsufficientDataError as e:
        self.logger.warning("Insufficient data", extra={"error": str(e)})
        self.metrics.increment("detection_skipped")
        return None
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={"error": str(e)})
        self.metrics.increment("detection_skipped")
        return None
    except Exception as e:
        self.logger.error("Detection failed", extra={
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        self.metrics.increment("detection_errors")
        raise
```

#### 2. confidence_engine_service.py
```python
# Add imports
from common.timezone import get_ist_now, format_ist
from common.exceptions import ValidationError
import traceback

# Update calculate_confidence method
def calculate_confidence(self, symbol: str) -> Prediction | None:
    try:
        self.metrics.increment("calculate_attempts")
        
        signals = self._fetch_latest_signals(symbol)
        if not signals:
            raise ValidationError(f"No signals found for {symbol}")
        
        # ... rest of logic
        
        return prediction
        
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={"error": str(e)})
        return None
    except Exception as e:
        self.logger.error("Calculation failed", extra={
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        self.metrics.increment("calculation_errors")
        raise
```

#### 3. risk_management_service.py
```python
# Add imports
from common.timezone import get_ist_now, format_ist
from common.exceptions import ValidationError
import traceback

# Update validate_prediction method
def validate_prediction(self, prediction: Prediction) -> dict:
    try:
        self.metrics.increment("validation_attempts")
        
        # ... validation logic
        
        return {"is_valid": True, "reason": "Passed all checks"}
        
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={"error": str(e)})
        return {"is_valid": False, "reason": str(e)}
    except Exception as e:
        self.logger.error("Validation error", extra={
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        raise
```

#### 4. market_regime_service.py
```python
# Add imports
from common.timezone import get_ist_now, format_ist
from common.exceptions import InsufficientDataError, ValidationError
import traceback

# Update get_current_regime method
def get_current_regime(self, symbol: str) -> dict | None:
    try:
        self.metrics.increment("regime_requests")
        
        prices = self.repo.get_recent_prices(symbol, lookback=100)
        if len(prices) < 50:
            raise InsufficientDataError(f"Need 50 candles, got {len(prices)}")
        
        # ... rest of logic
        
        return regime
        
    except InsufficientDataError as e:
        self.logger.warning("Insufficient data", extra={"error": str(e)})
        return None
    except ValidationError as e:
        self.logger.warning("Validation failed", extra={"error": str(e)})
        return None
    except Exception as e:
        self.logger.error("Regime detection failed", extra={
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        raise
```

#### 5. All Repository Classes
```python
# Update all repositories to inherit from BaseRepository
from common.repository import BaseRepository

class YourRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db)
    
    def insert_data(self, data: list) -> None:
        """Insert data with transaction."""
        try:
            with self.transaction() as db:
                for item in data:
                    db.add(item)
            
            self.logger.info("Data inserted", extra={"count": len(data)})
        except Exception as e:
            self.logger.error("Insert failed", extra={
                "count": len(data),
                "error": str(e)
            })
            raise
```

---

## Automated Fix Script

Run this to find all places that need fixing:

```bash
# Find all datetime.utcnow() calls
grep -r "datetime.utcnow()" services/ common/ orchestrator/

# Find all generic Exception catches
grep -r "except Exception" services/ common/ orchestrator/

# Find all print statements (should use logging)
grep -r "print(" services/ common/ orchestrator/
```

---

## Testing After Fixes

```bash
# Run all tests
pytest test_critical_fixes.py -v

# Run with coverage
pytest test_critical_fixes.py --cov=common --cov-report=term-missing

# Run linting
ruff check .

# Run type checking
mypy services/ common/ orchestrator/
```

---

## Commit Message Template

```
fix: Apply critical fixes to [service_name]

- Replace datetime.utcnow() with get_ist_now() for IST timezone
- Use custom exceptions (InsufficientDataError, ValidationError)
- Add transaction management with rollback
- Add error logging with traceback
- Update metrics tracking

Fixes:
- Market hours checking now uses correct timezone
- Error handling is consistent across services
- Data consistency protected with transactions
```

---

## Priority Order

1. **High Priority** (Do first)
   - [ ] volume_anomaly_service.py
   - [ ] confidence_engine_service.py
   - [ ] All repositories

2. **Medium Priority** (Do next)
   - [ ] risk_management_service.py
   - [ ] market_regime_service.py
   - [ ] learning_engine_service.py

3. **Low Priority** (Do last)
   - [ ] performance_tracking_service.py
   - [ ] news_sentiment_service.py
   - [ ] ai_analyzer_service.py

---

## Verification Steps

After fixing each service:

1. **Check imports**
   ```python
   from common.timezone import get_ist_now, format_ist
   from common.exceptions import InsufficientDataError, ValidationError
   import traceback
   ```

2. **Check error handling**
   - [ ] InsufficientDataError caught
   - [ ] ValidationError caught
   - [ ] Generic Exception re-raised
   - [ ] Traceback logged

3. **Check timezone**
   - [ ] No `datetime.utcnow()` calls
   - [ ] All use `get_ist_now()`
   - [ ] Timestamps formatted with `format_ist()`

4. **Check transactions**
   - [ ] Repositories inherit from BaseRepository
   - [ ] Data operations use `with self.transaction():`
   - [ ] Rollback on error

5. **Run tests**
   ```bash
   pytest test_critical_fixes.py -v
   ```

---

## Common Mistakes to Avoid

❌ **WRONG:**
```python
from datetime import datetime
now = datetime.utcnow()  # UTC, not IST

try:
    do_something()
except Exception as e:  # Generic exception
    return None

db.insert(item)  # No transaction
```

✅ **CORRECT:**
```python
from common.timezone import get_ist_now
now = get_ist_now()  # IST

try:
    do_something()
except SpecificError as e:  # Specific exception
    raise

with self.transaction() as db:  # Transaction
    db.insert(item)
```

---

## Questions?

Refer to:
- **IST Timezone:** `common/timezone.py`
- **Custom Exceptions:** `common/exceptions.py`
- **Transactions:** `common/repository.py`
- **Examples:** `CODE_EXAMPLES_BEFORE_AFTER.md`
- **Tests:** `test_critical_fixes.py`

---

## Progress Tracking

```
Services Fixed:
- [x] breakout_service.py
- [x] momentum_service.py
- [x] base_signal_service.py
- [x] orchestrator_pipeline.py
- [ ] volume_anomaly_service.py
- [ ] confidence_engine_service.py
- [ ] risk_management_service.py
- [ ] market_regime_service.py
- [ ] learning_engine_service.py
- [ ] performance_tracking_service.py
- [ ] news_sentiment_service.py
- [ ] ai_analyzer_service.py

Repositories Fixed:
- [ ] signal_repository.py
- [ ] confidence_engine_repository.py
- [ ] risk_management_repository.py
- [ ] market_regime_repository.py
- [ ] learning_engine_repository.py
- [ ] performance_tracking_repository.py
- [ ] news_sentiment_repository.py
- [ ] ingestion_repository.py
- [ ] noise_filter_repository.py

Tests Written:
- [x] test_critical_fixes.py (20+ tests)
- [ ] test_volume_anomaly.py
- [ ] test_confidence_engine.py
- [ ] test_risk_management.py
- [ ] test_market_regime.py
- [ ] test_learning_engine.py
```

---

**Estimated Time:** 2-3 hours to fix all services  
**Estimated Time:** 1-2 hours to write tests  
**Total:** 3-5 hours to complete all critical fixes

**Status:** 4/12 services fixed (33%)
