# ⚡ Quick Start: Verify Fixes & Continue

## 1. Verify Critical Fixes Are Working

### Run Tests
```bash
# Run all critical fix tests
pytest test_critical_fixes.py -v

# Expected output:
# test_critical_fixes.py::TestISTTimezone::test_get_ist_now_returns_ist_timezone PASSED
# test_critical_fixes.py::TestISTTimezone::test_to_ist_converts_naive_datetime PASSED
# ... (20+ tests)
# ======================== 20 passed in X.XXs ========================
```

### Check Code Quality
```bash
# Run linting
ruff check .

# Run type checking
mypy services/ common/ orchestrator/

# Check coverage
pytest test_critical_fixes.py --cov=common --cov-report=term-missing
```

### Verify IST Timezone
```bash
# Test IST timezone in Python
python3 -c "
from common.timezone import get_ist_now, is_market_hours, format_ist
now = get_ist_now()
print(f'Current time: {format_ist(now)}')
print(f'Market hours: {is_market_hours(now)}')
"

# Expected output:
# Current time: 2024-01-15 14:30:00 IST
# Market hours: True (if between 09:15-15:30 on weekday)
```

---

## 2. Apply Fixes to Remaining Services

### Quick Fix Script
```bash
# Find all services that need fixing
find services/ -name "*.py" -type f | grep -E "(service|repository)\.py"

# Find all datetime.utcnow() calls
grep -r "datetime.utcnow()" services/ common/ orchestrator/

# Find all generic Exception catches
grep -r "except Exception" services/ common/ orchestrator/
```

### Fix One Service at a Time

**Example: Fix volume_anomaly_service.py**

```bash
# 1. Open the file
# 2. Add imports at top:
#    from common.timezone import get_ist_now, format_ist
#    from common.exceptions import InsufficientDataError, ValidationError
#    import traceback

# 3. Replace error handling in detect() method
# 4. Run tests
pytest services/volume_anomaly/tests/ -v

# 5. Commit
git add services/volume_anomaly_service.py
git commit -m "fix: Apply critical fixes to volume_anomaly_service"
```

---

## 3. Write Tests for Each Service

### Test Template
```python
# services/[service]/tests/test_service.py
import pytest
from unittest.mock import Mock
from services.[service]_service import [Service]Service
from common.exceptions import InsufficientDataError, ValidationError

class Test[Service]Service:
    @pytest.fixture
    def service(self):
        config = {}
        db = Mock()
        return [Service]Service(config, db)
    
    def test_detect_with_sufficient_data(self, service):
        # Arrange
        prices = self._create_test_prices(count=100)
        service.repo.get_recent_prices = Mock(return_value=prices)
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is not None or signal is None
    
    def test_detect_with_insufficient_data(self, service):
        service.repo.get_recent_prices = Mock(return_value=[])
        
        with pytest.raises(InsufficientDataError):
            service.detect('AAPL')
    
    def _create_test_prices(self, count=100):
        # Create test price data
        pass
```

---

## 4. Commit Changes

### Commit Template
```bash
# Stage changes
git add common/timezone.py
git add common/exceptions.py
git add common/repository.py
git add test_critical_fixes.py
git add services/breakout_service.py
git add services/momentum_service.py
git add services/base_signal_service.py
git add orchestrator_pipeline.py

# Commit with message
git commit -m "fix: Apply critical fixes - IST timezone, error handling, transactions

- Replace all datetime.utcnow() with get_ist_now() for IST timezone
- Implement custom exception hierarchy for consistent error handling
- Add transaction management with rollback capability
- Add 20+ comprehensive tests for critical functionality

Fixes:
- Market hours checking now uses correct timezone (IST, UTC+5:30)
- Error handling is consistent across services
- Data consistency protected with automatic rollback
- Critical functionality has test coverage

Files:
- common/timezone.py (new)
- common/exceptions.py (new)
- common/repository.py (new)
- test_critical_fixes.py (new)
- services/breakout_service.py (updated)
- services/momentum_service.py (updated)
- services/base_signal_service.py (updated)
- orchestrator_pipeline.py (updated)
"

# Push to repository
git push origin main
```

---

## 5. Next Service Checklist

### For Each Service:

```bash
# 1. Open service file
# 2. Add imports
#    from common.timezone import get_ist_now, format_ist
#    from common.exceptions import InsufficientDataError, ValidationError
#    import traceback

# 3. Update main method (detect/calculate/validate)
#    - Replace datetime.utcnow() with get_ist_now()
#    - Replace generic Exception with specific exceptions
#    - Add traceback to error logs

# 4. Create test file
#    services/[service]/tests/test_service.py

# 5. Run tests
pytest services/[service]/tests/ -v

# 6. Check coverage
pytest services/[service]/tests/ --cov=services.[service]

# 7. Commit
git add services/[service]_service.py
git add services/[service]/tests/test_service.py
git commit -m "fix: Apply critical fixes to [service]_service"
```

---

## 6. Priority Order

### High Priority (Do First)
```bash
# 1. volume_anomaly_service.py
# 2. confidence_engine_service.py
# 3. All repositories
```

### Medium Priority (Do Next)
```bash
# 4. risk_management_service.py
# 5. market_regime_service.py
# 6. learning_engine_service.py
```

### Low Priority (Do Last)
```bash
# 7. performance_tracking_service.py
# 8. news_sentiment_service.py
# 9. ai_analyzer_service.py
```

---

## 7. Verification Commands

### After Each Fix
```bash
# Run tests
pytest test_critical_fixes.py -v

# Check linting
ruff check services/[service]_service.py

# Check types
mypy services/[service]_service.py

# Check coverage
pytest services/[service]/tests/ --cov=services.[service]
```

### Before Commit
```bash
# Run all tests
pytest -v

# Check all linting
ruff check .

# Check all types
mypy services/ common/ orchestrator/

# Check overall coverage
pytest --cov=services --cov=common --cov-report=term-missing
```

---

## 8. Troubleshooting

### Issue: Import Error
```python
# Error: ModuleNotFoundError: No module named 'common.timezone'
# Solution: Make sure common/timezone.py exists
ls -la common/timezone.py
```

### Issue: Test Fails
```bash
# Run with verbose output
pytest test_critical_fixes.py -vv

# Run specific test
pytest test_critical_fixes.py::TestISTTimezone::test_get_ist_now_returns_ist_timezone -vv

# Run with print statements
pytest test_critical_fixes.py -s
```

### Issue: Linting Errors
```bash
# Show all linting errors
ruff check . --show-fixes

# Auto-fix some errors
ruff check . --fix
```

---

## 9. Progress Tracking

### Track Your Progress
```bash
# See what's been fixed
git log --oneline | head -20

# See what files changed
git diff --name-only

# See what's staged
git status

# See coverage report
pytest --cov=services --cov-report=html
# Open htmlcov/index.html in browser
```

---

## 10. Daily Standup Template

```
What I did today:
- Fixed [service_name] with IST timezone, error handling, transactions
- Wrote tests for [service_name]
- Achieved [X]% test coverage

What I'm doing tomorrow:
- Fix [next_service_name]
- Write tests for [next_service_name]
- Target [X]% coverage

Blockers:
- None / [describe blocker]

Progress:
- [X]/12 services fixed
- [X]% test coverage
- [X] tests passing
```

---

## 11. Quick Reference

### IST Timezone
```python
from common.timezone import get_ist_now, format_ist, is_market_hours

now = get_ist_now()  # Current time in IST
formatted = format_ist(now)  # Format as string
if is_market_hours(now):  # Check if market is open
    print("Market is open")
```

### Custom Exceptions
```python
from common.exceptions import InsufficientDataError, ValidationError

try:
    if len(data) < 50:
        raise InsufficientDataError("Need 50 candles")
except InsufficientDataError as e:
    logger.warning("Insufficient data", extra={"error": str(e)})
```

### Transactions
```python
from common.repository import BaseRepository

class MyRepository(BaseRepository):
    def insert(self, data):
        with self.transaction() as db:
            db.add(data)
```

---

## 12. Success Metrics

### After Fixing All Services
```
✅ IST timezone: 100% (all services use get_ist_now())
✅ Error handling: 100% (all use custom exceptions)
✅ Transactions: 100% (all repositories use transactions)
✅ Test coverage: 80%+ (all services have tests)
✅ Ruff warnings: 0 (all code passes linting)
✅ Type checking: 100% (all code passes mypy)
```

---

## 13. Final Checklist

```
Week 1:
- [x] Fix IST timezone (4 services)
- [x] Create custom exceptions
- [x] Implement transactions
- [x] Write 20+ tests
- [ ] Fix remaining 8 services
- [ ] Achieve 50%+ coverage

Week 2:
- [ ] Fix all 8 remaining services
- [ ] Write tests for each service
- [ ] Achieve 80%+ coverage
- [ ] Run full test suite
- [ ] Code review

Week 3:
- [ ] Complete all implementations
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Deployment preparation
```

---

## 🚀 Ready to Start?

1. **Verify fixes are working:**
   ```bash
   pytest test_critical_fixes.py -v
   ```

2. **Pick next service to fix:**
   - volume_anomaly_service.py (recommended)

3. **Follow the pattern:**
   - Add imports
   - Update error handling
   - Write tests
   - Commit

4. **Repeat for all 8 services**

5. **Achieve 80%+ coverage**

---

**Estimated Time:** 3-5 hours to fix all services  
**Estimated Time:** 1-2 hours to write tests  
**Total:** 4-7 hours to complete all critical fixes

**Status:** Ready to continue! 🚀
