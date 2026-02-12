# 🐛 Code Issues & Fixes Required

## Issue 1: Alpha Vantage Adapter Doesn't Support Indian Stocks

**File:** `services/ingestion/sources/alpha_vantage.py`
**Severity:** CRITICAL
**Impact:** System cannot fetch Indian stock data

### Problem
Alpha Vantage API only supports US stocks. Using it for Indian stocks will fail.

### Current Code
```python
# Assumes US stocks only
response = requests.get(
    f"https://www.alphavantage.co/query?symbol={symbol}&function=TIME_SERIES_INTRADAY"
)
```

### Fix Required
Add NSE/BSE adapters and update fallback logic:

```python
# In ingestion/service.py
self.price_sources = {
    'nse': NSEAdapter(config.nse),      # NEW
    'bse': BSEAdapter(config.bse),      # NEW
    'yahoo_finance': YahooFinanceAdapter(config.yahoo),
}

# Update fallback order
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    if self._is_indian_stock(symbol):
        source_order = ['nse', 'bse', 'yahoo_finance']
    else:
        source_order = ['alpha_vantage', 'yahoo_finance']
    
    for source_name in source_order:
        # Try each source
```

---

## Issue 2: No IST Timezone Enforcement

**File:** `services/ingestion/service.py`
**Severity:** HIGH
**Impact:** Timezone confusion, incorrect market hours

### Problem
Timestamps are not enforced to IST timezone. This causes issues with:
- Market hours validation
- Batch job scheduling
- Performance tracking

### Current Code
```python
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    if start is None:
        start = datetime.utcnow() - timedelta(days=1)  # UTC, not IST!
    if end is None:
        end = datetime.utcnow()  # UTC, not IST!
```

### Fix Required
```python
from common.market_hours import IST_TIMEZONE, get_ist_now

def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    if start is None:
        start = get_ist_now() - timedelta(days=1)  # IST
    if end is None:
        end = get_ist_now()  # IST
    
    # Ensure IST timezone
    start = start.astimezone(IST_TIMEZONE)
    end = end.astimezone(IST_TIMEZONE)
```

---

## Issue 3: No Market Hours Enforcement

**File:** `services/ingestion/service.py`
**Severity:** HIGH
**Impact:** System runs outside market hours

### Problem
No check for NSE/BSE market hours (09:15-15:30 IST). System can try to fetch data anytime.

### Current Code
```python
# No market hours check
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    # Just fetches data regardless of time
```

### Fix Required
```python
from common.market_hours import IndianMarketHours

def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    # Check market hours
    if not IndianMarketHours.is_market_hours(end):
        self.logger.warning(
            "Outside market hours",
            extra={
                "symbol": symbol,
                "current_time": end.isoformat(),
                "market_open": "09:15 IST",
                "market_close": "15:30 IST"
            }
        )
        # Can still fetch, but log warning
```

---

## Issue 4: Scheduler Not Configured

**File:** `orchestrator/scheduler.py`
**Severity:** CRITICAL
**Impact:** Batch jobs won't run

### Problem
APScheduler is mentioned in documentation but not actually configured. No jobs are scheduled.

### Current Code
```python
# File doesn't exist or is empty
# No scheduler configuration
# No job definitions
```

### Fix Required
Create `orchestrator/scheduler.py`:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.market_hours import IST_TIMEZONE

class MarketScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=IST_TIMEZONE)
    
    def add_market_hours_job(self, func, job_id, interval_minutes=5):
        trigger = CronTrigger(
            day_of_week='mon-fri',
            hour='9-15',
            minute=f'*/{interval_minutes}',
            second='0',
            timezone=IST_TIMEZONE
        )
        self.scheduler.add_job(func, trigger=trigger, id=job_id)
    
    def start(self):
        self.scheduler.start()
```

---

## Issue 5: No API Endpoints for Predictions

**File:** `main.py`
**Severity:** CRITICAL
**Impact:** No way to get predictions from system

### Problem
Only 3 basic endpoints exist. No prediction endpoints.

### Current Code
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics():
    return generate_latest()

@app.get("/")
async def root():
    return {"name": "Stock Prediction System"}
```

### Fix Required
Add prediction endpoints:

```python
from fastapi import HTTPException
from services.confidence_engine.service import ConfidenceEngine

confidence_engine = ConfidenceEngine(config.confidence, db)

@app.get("/api/predictions/{symbol}")
async def get_prediction(symbol: str):
    """Get prediction for a stock."""
    try:
        prediction = confidence_engine.calculate_confidence(symbol)
        return prediction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/predictions/batch")
async def get_predictions_batch(symbols: list[str]):
    """Get predictions for multiple stocks."""
    try:
        predictions = {}
        for symbol in symbols:
            predictions[symbol] = confidence_engine.calculate_confidence(symbol)
        return predictions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analysis/dashboard")
async def get_analysis_dashboard():
    """Get system analysis dashboard."""
    try:
        # Get data from all services
        return {
            "system_status": "running",
            "predictions_today": 0,
            "win_rate": 0.0,
            "performance": {}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## Issue 6: Database Migrations Not Applied

**File:** `alembic/versions/`
**Severity:** CRITICAL
**Impact:** Database schema doesn't exist

### Problem
Alembic is set up but no migrations have been created or applied.

### Current Code
```
alembic/
├── env.py
├── script.py.mako
└── versions/  # EMPTY!
```

### Fix Required
Create migration scripts:

```bash
# Generate initial migration
alembic revision --autogenerate -m "Initial schema"

# Apply migration
alembic upgrade head
```

---

## Issue 7: Hardcoded Signal Weights

**File:** `services/confidence_engine/service.py`
**Severity:** MEDIUM
**Impact:** Weights not configurable for learning engine

### Problem
Signal weights are hardcoded as 40/35/25. Learning engine can't update them.

### Current Code
```python
confidence = (
    breakout_signal * 0.40 +
    momentum_signal * 0.35 +
    volume_signal * 0.25
)
```

### Fix Required
Make weights configurable:

```python
class SignalWeights:
    def __init__(self, config: dict):
        self.breakout = config.get('breakout_weight', 0.40)
        self.momentum = config.get('momentum_weight', 0.35)
        self.volume = config.get('volume_weight', 0.25)
        
        # Validate
        total = self.breakout + self.momentum + self.volume
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Weights must sum to 1.0, got {total}")

# Use in confidence engine
weights = SignalWeights(config.get('signal_weights', {}))
confidence = (
    breakout_signal * weights.breakout +
    momentum_signal * weights.momentum +
    volume_signal * weights.volume
)
```

---

## Issue 8: No Circuit Breaker Rules

**File:** `services/risk_management/service.py`
**Severity:** HIGH
**Impact:** NSE circuit breaker rules not enforced

### Problem
NSE has circuit breaker rules (10%, 15%, 20%) but they're not implemented.

### Current Code
```python
# No circuit breaker logic
def should_trade(self, prediction):
    # Just checks stop loss and reward/risk
    # Doesn't check circuit breakers
```

### Fix Required
Add circuit breaker rules:

```python
class CircuitBreakerRules:
    LEVEL_1 = 0.10  # 10% - 45 min halt
    LEVEL_2 = 0.15  # 15% - 90 min halt
    LEVEL_3 = 0.20  # 20% - Market close
    
    @staticmethod
    def check_circuit_breaker(price_change: float) -> dict:
        abs_change = abs(price_change)
        
        if abs_change >= CircuitBreakerRules.LEVEL_3:
            return {'triggered': True, 'action': 'MARKET_CLOSED'}
        elif abs_change >= CircuitBreakerRules.LEVEL_2:
            return {'triggered': True, 'action': 'HALT_90_MIN'}
        elif abs_change >= CircuitBreakerRules.LEVEL_1:
            return {'triggered': True, 'action': 'HALT_45_MIN'}
        
        return {'triggered': False, 'action': 'TRADING'}

# Use in risk management
def should_trade(self, prediction):
    cb_status = CircuitBreakerRules.check_circuit_breaker(prediction.price_change)
    if cb_status['triggered']:
        return False
    # ... rest of validation
```

---

## Issue 9: No Indian Holiday Calendar

**File:** `common/market_hours.py`
**Severity:** MEDIUM
**Impact:** System runs on Indian holidays

### Problem
No holiday calendar. System tries to trade on holidays.

### Current Code
```python
# No holiday handling
def is_trading_day(date):
    return date.weekday() < 5  # Only checks weekday
```

### Fix Required
Add holiday calendar:

```python
class IndianMarketHours:
    HOLIDAYS = [
        datetime(2024, 1, 26),   # Republic Day
        datetime(2024, 3, 8),    # Maha Shivaratri
        datetime(2024, 3, 25),   # Holi
        # ... more holidays
    ]
    
    @staticmethod
    def is_trading_day(date):
        # Check weekday
        if date.weekday() >= 5:
            return False
        
        # Check holiday
        for holiday in IndianMarketHours.HOLIDAYS:
            if holiday.date() == date.date():
                return False
        
        return True
```

---

## Issue 10: No Tests

**File:** `tests/`
**Severity:** CRITICAL
**Impact:** No quality assurance

### Problem
No unit tests, integration tests, or end-to-end tests written.

### Current Code
```
tests/
├── __init__.py
└── (mostly empty)
```

### Fix Required
Create comprehensive tests:

```python
# tests/test_ingestion_service.py
import pytest
from services.ingestion.service import IngestionService

@pytest.fixture
def ingestion_service(test_db):
    config = IngestionConfig()
    return IngestionService(config, test_db)

def test_fetch_price_data_with_fallback(ingestion_service):
    """Test fetching price data with fallback."""
    data = ingestion_service.fetch_price_data_with_fallback("RELIANCE")
    assert data is not None
    assert len(data.candles) > 0

def test_ingest_price_data(ingestion_service):
    """Test ingesting price data."""
    # Create test data
    # Ingest it
    # Verify it's in database
    pass

def test_ingest_all_symbols(ingestion_service):
    """Test batch ingestion."""
    symbols = ["RELIANCE", "TCS", "INFY"]
    results = ingestion_service.ingest_all_symbols(symbols)
    assert results['success'] > 0
```

---

## Issue 11: No Error Handling for Edge Cases

**File:** `services/ingestion/service.py`
**Severity:** MEDIUM
**Impact:** System crashes on edge cases

### Problem
Limited error handling. System crashes on:
- Empty data
- Invalid symbols
- API timeouts
- Network errors

### Current Code
```python
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    # Minimal error handling
    try:
        data = source.fetch_prices(symbol, start, end)
        return data
    except Exception as e:
        # Just logs and continues
```

### Fix Required
Add comprehensive error handling:

```python
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    # Validate inputs
    if not symbol or not isinstance(symbol, str):
        raise ValueError(f"Invalid symbol: {symbol}")
    
    if start and end and start > end:
        raise ValueError("Start date must be before end date")
    
    last_error = None
    
    for source_name in source_order:
        try:
            # Check circuit breaker
            if self.circuit_breakers[source_name].is_open():
                continue
            
            # Check rate limit
            if not self.rate_limiters[source_name].allow():
                continue
            
            # Fetch with timeout
            data = source.fetch_prices(symbol, start, end)
            
            # Validate response
            if not data or len(data.candles) == 0:
                raise ValueError("Empty response from source")
            
            return data
            
        except requests.Timeout:
            last_error = f"Timeout from {source_name}"
            self.circuit_breakers[source_name].record_failure()
        except requests.ConnectionError:
            last_error = f"Connection error from {source_name}"
            self.circuit_breakers[source_name].record_failure()
        except Exception as e:
            last_error = str(e)
            self.circuit_breakers[source_name].record_failure()
    
    raise Exception(f"All sources failed. Last error: {last_error}")
```

---

## Issue 12: No Retry Logic with Exponential Backoff

**File:** `services/ingestion/service.py`
**Severity:** MEDIUM
**Impact:** Transient failures cause data loss

### Problem
No retry logic. Transient network errors cause data ingestion to fail.

### Current Code
```python
# Single attempt, no retry
data = source.fetch_prices(symbol, start, end)
```

### Fix Required
Add retry logic:

```python
from common.retry import retry_with_backoff

@retry_with_backoff(max_retries=3, base_delay=1)
def fetch_with_retry(self, source, symbol, start, end):
    return source.fetch_prices(symbol, start, end)

# Use it
data = self.fetch_with_retry(source, symbol, start, end)
```

---

## Summary of Issues

| Issue | Severity | Impact | Fix Effort |
|-------|----------|--------|-----------|
| Alpha Vantage doesn't support Indian stocks | CRITICAL | Can't fetch data | 2-3 weeks |
| No IST timezone enforcement | HIGH | Timezone confusion | 1 week |
| No market hours enforcement | HIGH | Runs outside hours | 1 week |
| Scheduler not configured | CRITICAL | Batch jobs don't run | 1 week |
| No API endpoints | CRITICAL | Can't interact with system | 2 weeks |
| Database migrations not applied | CRITICAL | No schema | 1 week |
| Hardcoded signal weights | MEDIUM | Can't learn | 1 week |
| No circuit breaker rules | HIGH | NSE rules not enforced | 1 week |
| No holiday calendar | MEDIUM | Trades on holidays | 1 week |
| No tests | CRITICAL | No QA | 4-5 weeks |
| No error handling | MEDIUM | Crashes on edge cases | 2 weeks |
| No retry logic | MEDIUM | Transient failures | 1 week |

**Total Effort:** 20-25 weeks to fix all issues

---

## Priority Order

### Week 1 (CRITICAL)
1. Integrate NSE/BSE data sources
2. Configure APScheduler
3. Implement API endpoints
4. Apply database migrations

### Week 2-3 (HIGH)
5. Add IST timezone enforcement
6. Add market hours enforcement
7. Add circuit breaker rules
8. Add holiday calendar

### Week 4-5 (MEDIUM)
9. Add error handling
10. Add retry logic
11. Make signal weights configurable

### Week 6-10 (TESTING)
12. Write comprehensive tests
13. Achieve 80%+ coverage
14. Fix Ruff warnings

---

## Verification Checklist

- [ ] NSE/BSE data fetching works
- [ ] IST timezone enforced everywhere
- [ ] Market hours enforced
- [ ] Scheduler jobs run on schedule
- [ ] API endpoints return correct data
- [ ] Database schema created
- [ ] Signal weights configurable
- [ ] Circuit breaker rules enforced
- [ ] Holiday calendar respected
- [ ] All tests passing
- [ ] 80%+ test coverage
- [ ] Zero Ruff warnings
