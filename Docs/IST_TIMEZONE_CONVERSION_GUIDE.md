# 🕐 IST Timezone Conversion Guide

## Overview

This system is being built for the **Indian stock market**, so all times must be in **IST (Indian Standard Time, UTC+5:30)**.

**Key Points:**
- IST is UTC+5:30 (no daylight saving)
- NSE/BSE market hours: 09:15 - 15:30 IST
- All timestamps in database must be IST
- All scheduling must use IST
- All logging must show IST
- All API responses must return IST

---

## 1. Database Configuration

### Current Issue
```sql
-- WRONG: Uses UTC
ALTER ROLE stock_user SET timezone TO 'UTC';
```

### Fix
```sql
-- CORRECT: Use IST
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

### Implementation
Update `ENVIRONMENT_SETUP.md`:
```bash
# In psql:
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

---

## 2. Configuration Files

### Update `config/default.yaml`

**Add timezone section:**
```yaml
# ============================================================================
# TIMEZONE
# ============================================================================
timezone:
  name: Asia/Kolkata
  utc_offset: +05:30
  abbreviation: IST
  market_timezone: Asia/Kolkata
```

**Update market hours (currently wrong):**
```yaml
# WRONG (US market hours)
ingestion:
  scheduling:
    market_open_hour: 14
    market_close_hour: 21

# CORRECT (IST - Indian market hours)
ingestion:
  scheduling:
    market_open_hour: 9
    market_close_hour: 15
    market_open_minute: 15
    market_close_minute: 30
    market_hours_only: true
```

**Update noise filter time windows:**
```yaml
# WRONG
noise_filter:
  time_windows:
    opening_minutes: 30
    closing_minutes: 30

# CORRECT (IST-aware)
noise_filter:
  time_windows:
    opening_minutes: 30  # 09:15 - 09:45 IST
    closing_minutes: 30  # 15:00 - 15:30 IST
    ignore_opening: true
    ignore_closing: false
```

---

## 3. Common Module - Timezone Utilities

### Create `common/timezone.py`

```python
"""Timezone utilities for IST handling."""

from datetime import datetime, timezone, timedelta
from typing import Optional
import pytz

# IST timezone
IST = pytz.timezone('Asia/Kolkata')
UTC = pytz.UTC

def get_ist_now() -> datetime:
    """Get current time in IST."""
    return datetime.now(IST)

def to_ist(dt: datetime) -> datetime:
    """Convert datetime to IST."""
    if dt.tzinfo is None:
        dt = UTC.localize(dt)
    return dt.astimezone(IST)

def to_utc(dt: datetime) -> datetime:
    """Convert datetime to UTC."""
    if dt.tzinfo is None:
        dt = IST.localize(dt)
    return dt.astimezone(UTC)

def is_market_hours(dt: Optional[datetime] = None) -> bool:
    """Check if time is within NSE market hours (09:15-15:30 IST)."""
    if dt is None:
        dt = get_ist_now()
    else:
        dt = to_ist(dt)
    
    # Market closed on weekends
    if dt.weekday() >= 5:
        return False
    
    # Market hours: 09:15 - 15:30
    market_open = dt.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = dt.replace(hour=15, minute=30, second=0, microsecond=0)
    
    return market_open <= dt <= market_close

def is_market_open(dt: Optional[datetime] = None) -> bool:
    """Check if market is currently open."""
    return is_market_hours(dt)

def next_market_open(dt: Optional[datetime] = None) -> datetime:
    """Get next market open time."""
    if dt is None:
        dt = get_ist_now()
    else:
        dt = to_ist(dt)
    
    # If before market open today, return today's open
    market_open = dt.replace(hour=9, minute=15, second=0, microsecond=0)
    if dt < market_open and dt.weekday() < 5:
        return market_open
    
    # Otherwise, find next market day
    next_day = dt + timedelta(days=1)
    while next_day.weekday() >= 5:  # Skip weekends
        next_day += timedelta(days=1)
    
    return next_day.replace(hour=9, minute=15, second=0, microsecond=0)

def next_market_close(dt: Optional[datetime] = None) -> datetime:
    """Get next market close time."""
    if dt is None:
        dt = get_ist_now()
    else:
        dt = to_ist(dt)
    
    market_close = dt.replace(hour=15, minute=30, second=0, microsecond=0)
    
    # If before market close today, return today's close
    if dt < market_close and dt.weekday() < 5:
        return market_close
    
    # Otherwise, find next market day
    next_day = dt + timedelta(days=1)
    while next_day.weekday() >= 5:  # Skip weekends
        next_day += timedelta(days=1)
    
    return next_day.replace(hour=15, minute=30, second=0, microsecond=0)

def format_ist(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S %Z") -> str:
    """Format datetime in IST."""
    return to_ist(dt).strftime(fmt)
```

---

## 4. Database Layer Updates

### Update `common/database.py`

```python
"""Database connection with IST timezone."""

from sqlalchemy import create_engine, event
from sqlalchemy.pool import QueuePool
import pytz

IST = pytz.timezone('Asia/Kolkata')

class Database:
    def __init__(self, url: str):
        self.engine = create_engine(
            url,
            poolclass=QueuePool,
            pool_size=20,
            max_overflow=40,
            pool_recycle=3600,
            echo=False
        )
        
        # Set timezone for all connections
        @event.listens_for(self.engine, "connect")
        def set_timezone(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("SET timezone TO 'Asia/Kolkata'")
            cursor.close()
```

### Update Database Schema

**Change all TIMESTAMP columns to use IST:**

```sql
-- WRONG
ALTER ROLE stock_user SET timezone TO 'UTC';

-- CORRECT
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';

-- All TIMESTAMP columns will now use IST
-- Example:
CREATE TABLE prices_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,  -- Now IST
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- Now IST
    ...
);
```

---

## 5. Logging Configuration

### Update `common/logging.py`

```python
"""Structured JSON logging with IST timestamps."""

import logging
import json
from datetime import datetime
import pytz

IST = pytz.timezone('Asia/Kolkata')

class ISTFormatter(logging.Formatter):
    """Custom formatter that uses IST timestamps."""
    
    def format(self, record):
        # Convert to IST
        record.created_ist = datetime.fromtimestamp(
            record.created,
            tz=IST
        ).isoformat()
        
        # Create JSON log
        log_data = {
            "timestamp": record.created_ist,
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add extra fields
        if hasattr(record, 'extra'):
            log_data.update(record.extra)
        
        return json.dumps(log_data)

def get_logger(name: str):
    """Get logger with IST formatting."""
    logger = logging.getLogger(name)
    
    handler = logging.StreamHandler()
    handler.setFormatter(ISTFormatter())
    logger.addHandler(handler)
    
    return logger
```

---

## 6. Scheduling Updates

### Update `orchestrator/scheduler.py`

```python
"""APScheduler with IST timezone."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

IST = pytz.timezone('Asia/Kolkata')

class Scheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=IST)
    
    def schedule_ingestion(self):
        """Schedule data ingestion every 5 minutes during market hours."""
        # Every 5 minutes, 09:15 - 15:30 IST, Monday-Friday
        self.scheduler.add_job(
            self.ingest_data,
            CronTrigger(
                day_of_week='mon-fri',
                hour='9-15',
                minute='*/5',
                timezone=IST
            ),
            id='ingestion_job'
        )
    
    def schedule_batch_jobs(self):
        """Schedule batch jobs after market close."""
        # 17:00 IST (1.5 hours after market close)
        self.scheduler.add_job(
            self.run_batch_jobs,
            CronTrigger(
                day_of_week='mon-fri',
                hour=17,
                minute=0,
                timezone=IST
            ),
            id='batch_jobs'
        )
    
    def start(self):
        self.scheduler.start()
```

---

## 7. Service Updates

### Update All Services

**Pattern for all services:**

```python
"""Service with IST-aware timestamps."""

from datetime import datetime
from common.timezone import get_ist_now, to_ist, is_market_hours
from common.logging import get_logger

class MyService:
    def __init__(self, config, db):
        self.config = config
        self.db = db
        self.logger = get_logger(__name__)
    
    def process(self, symbol: str):
        """Process with IST timestamps."""
        now = get_ist_now()
        
        # Check if market is open
        if not is_market_hours(now):
            self.logger.warning(
                "Market closed",
                extra={"current_time": now.isoformat()}
            )
            return None
        
        # Store timestamp in IST
        result = self.repo.save({
            "symbol": symbol,
            "timestamp": now,  # IST
            "processed_at": now  # IST
        })
        
        return result
```

---

## 8. API Response Format

### Update `api/main.py`

```python
"""API with IST timestamps in responses."""

from fastapi import FastAPI
from common.timezone import get_ist_now, format_ist
from datetime import datetime

app = FastAPI()

@app.get("/api/predictions")
def get_predictions():
    """Return predictions with IST timestamps."""
    return {
        "timestamp": format_ist(get_ist_now()),
        "timezone": "IST (UTC+5:30)",
        "predictions": [
            {
                "symbol": "AAPL",
                "action": "BUY",
                "predicted_at": format_ist(datetime.now()),
                "confidence": 0.75
            }
        ]
    }

@app.get("/api/market-status")
def market_status():
    """Return market status with IST times."""
    from common.timezone import is_market_open, next_market_open, next_market_close
    
    now = get_ist_now()
    
    return {
        "current_time": format_ist(now),
        "timezone": "IST (UTC+5:30)",
        "market_open": is_market_open(now),
        "next_open": format_ist(next_market_open(now)),
        "next_close": format_ist(next_market_close(now))
    }
```

---

## 9. Testing Updates

### Update `tests/conftest.py`

```python
"""Test fixtures with IST timezone."""

import pytest
from datetime import datetime
import pytz
from common.timezone import IST

@pytest.fixture
def ist_now():
    """Current time in IST."""
    return datetime.now(IST)

@pytest.fixture
def market_open_time():
    """Market open time (09:15 IST)."""
    now = datetime.now(IST)
    return now.replace(hour=9, minute=15, second=0, microsecond=0)

@pytest.fixture
def market_close_time():
    """Market close time (15:30 IST)."""
    now = datetime.now(IST)
    return now.replace(hour=15, minute=30, second=0, microsecond=0)

@pytest.fixture
def after_market_hours():
    """After market hours (17:00 IST)."""
    now = datetime.now(IST)
    return now.replace(hour=17, minute=0, second=0, microsecond=0)
```

---

## 10. Documentation Updates

### Update `ENVIRONMENT_SETUP.md`

**Change:**
```bash
# WRONG
ALTER ROLE stock_user SET timezone TO 'UTC';

# CORRECT
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

### Update `SPRINT_PLAN.md`

**Change all market hours references:**
```markdown
# WRONG
- Execution: Every 5 minutes during market hours (14:30 - 21:00 UTC)

# CORRECT
- Execution: Every 5 minutes during market hours (09:15 - 15:30 IST)
```

### Update `DEVELOPMENT_WORKFLOW.md`

**Add timezone section:**
```markdown
## Timezone

All times in this project are in **IST (Indian Standard Time, UTC+5:30)**.

- Market open: 09:15 IST
- Market close: 15:30 IST
- Batch jobs: 17:00 IST (after market close)
- All logs show IST
- All database timestamps are IST
```

---

## 11. Implementation Checklist

### Phase 1: Core Infrastructure
- [ ] Create `common/timezone.py` with IST utilities
- [ ] Update `common/database.py` to set IST timezone
- [ ] Update `common/logging.py` for IST timestamps
- [ ] Update `config/default.yaml` with IST settings
- [ ] Update `ENVIRONMENT_SETUP.md` with IST configuration

### Phase 2: Scheduling
- [ ] Update `orchestrator/scheduler.py` to use IST
- [ ] Update all CronTrigger definitions to IST
- [ ] Update market hours checks (09:15-15:30 IST)
- [ ] Update batch job times (17:00 IST)

### Phase 3: Services
- [ ] Update all services to use `get_ist_now()`
- [ ] Update all timestamp storage to IST
- [ ] Update all market hours checks
- [ ] Update all logging to show IST

### Phase 4: API & Testing
- [ ] Update API responses to show IST
- [ ] Update test fixtures for IST
- [ ] Update all test assertions for IST
- [ ] Add timezone tests

### Phase 5: Documentation
- [ ] Update `ENVIRONMENT_SETUP.md`
- [ ] Update `SPRINT_PLAN.md`
- [ ] Update `DEVELOPMENT_WORKFLOW.md`
- [ ] Update `CODING_STANDARDS.md` with timezone rules

---

## 12. Key Timezone Rules

### For All Code

1. **Always use IST for current time:**
   ```python
   # WRONG
   now = datetime.now()
   
   # CORRECT
   from common.timezone import get_ist_now
   now = get_ist_now()
   ```

2. **Always check market hours in IST:**
   ```python
   # WRONG
   if hour >= 14 and hour <= 21:  # UTC hours
   
   # CORRECT
   from common.timezone import is_market_hours
   if is_market_hours():
   ```

3. **Always store timestamps in IST:**
   ```python
   # WRONG
   db.save({"timestamp": datetime.utcnow()})
   
   # CORRECT
   from common.timezone import get_ist_now
   db.save({"timestamp": get_ist_now()})
   ```

4. **Always format timestamps as IST in logs:**
   ```python
   # WRONG
   logger.info(f"Time: {datetime.now()}")
   
   # CORRECT
   from common.timezone import format_ist, get_ist_now
   logger.info("Time", extra={"time": format_ist(get_ist_now())})
   ```

5. **Always use IST in scheduling:**
   ```python
   # WRONG
   CronTrigger(hour=14, minute=30)  # UTC
   
   # CORRECT
   CronTrigger(hour=9, minute=15, timezone=IST)  # IST
   ```

---

## 13. Market Hours Reference

### NSE/BSE Market Hours (IST)

| Time | Event |
|------|-------|
| 09:00 | Pre-open session starts |
| 09:15 | Market opens |
| 15:30 | Market closes |
| 15:40 | Settlement |

### Batch Job Schedule (IST)

| Time | Job |
|------|-----|
| 17:00 | Performance tracking |
| 17:30 | Learning engine |
| 18:00 | AI analyzer |
| 18:30 | Explainability audit |

---

## 14. Testing IST Implementation

### Test Market Hours Detection

```python
def test_market_hours_detection():
    from common.timezone import is_market_hours, IST
    from datetime import datetime
    
    # Market open (09:15 IST)
    market_open = datetime(2024, 1, 15, 9, 15, tzinfo=IST)
    assert is_market_hours(market_open) == True
    
    # Market close (15:30 IST)
    market_close = datetime(2024, 1, 15, 15, 30, tzinfo=IST)
    assert is_market_hours(market_close) == True
    
    # After hours (16:00 IST)
    after_hours = datetime(2024, 1, 15, 16, 0, tzinfo=IST)
    assert is_market_hours(after_hours) == False
    
    # Weekend
    weekend = datetime(2024, 1, 20, 10, 0, tzinfo=IST)  # Saturday
    assert is_market_hours(weekend) == False
```

---

## 15. Migration Steps

### Step 1: Deploy timezone utilities
```bash
# Create common/timezone.py
# Create tests/test_timezone.py
# Run tests: pytest tests/test_timezone.py -v
```

### Step 2: Update database
```bash
# Update ENVIRONMENT_SETUP.md
# Run: ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
# Verify: SELECT current_timestamp;
```

### Step 3: Update configuration
```bash
# Update config/default.yaml
# Update config/development.yaml
# Update config/production.yaml
```

### Step 4: Update services
```bash
# Update each service to use get_ist_now()
# Update all market hours checks
# Run tests: pytest tests/ -v
```

### Step 5: Update documentation
```bash
# Update all .md files
# Update code comments
# Update API documentation
```

---

## 16. Verification Checklist

After implementation, verify:

- [ ] `SELECT current_timestamp;` returns IST time
- [ ] `get_ist_now()` returns IST time
- [ ] `is_market_hours()` correctly identifies 09:15-15:30 IST
- [ ] Logs show IST timestamps
- [ ] API responses show IST timestamps
- [ ] Scheduler runs jobs at IST times
- [ ] All tests pass with IST
- [ ] Database stores IST timestamps
- [ ] No UTC references in code (except conversions)

---

## Summary

**All times in this system must be IST (UTC+5:30):**

1. Database: `ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata'`
2. Code: Use `get_ist_now()` instead of `datetime.now()`
3. Market hours: 09:15 - 15:30 IST (Monday-Friday)
4. Batch jobs: 17:00 IST (after market close)
5. Logging: All timestamps in IST
6. API: All responses in IST
7. Scheduling: All jobs in IST timezone

**This ensures the system correctly handles Indian stock market timing.**
