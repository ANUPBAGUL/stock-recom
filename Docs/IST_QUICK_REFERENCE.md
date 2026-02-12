# IST Quick Reference Guide

## TL;DR - IST Rules

**All times must be IST (UTC+5:30). Never use UTC or naive datetime.**

### ✅ DO THIS

```python
# Get current time in IST
from common.timezone import get_ist_now
now = get_ist_now()

# Check if market is open
from common.timezone import is_market_hours
if is_market_hours():
    print("Market is open (09:15-15:30 IST)")

# Format for logging
from common.timezone import format_ist
logger.info("Time", extra={"time": format_ist(now)})

# Store in database
db.save({"timestamp": get_ist_now()})

# API response
return {"timestamp": format_ist(get_ist_now())}
```

### ❌ DON'T DO THIS

```python
# WRONG - Naive datetime
from datetime import datetime
now = datetime.now()

# WRONG - UTC
now = datetime.utcnow()

# WRONG - Hardcoded UTC hours
if hour >= 14 and hour <= 21:  # UTC market hours
    pass

# WRONG - No timezone
db.save({"timestamp": datetime.now()})
```

---

## Market Hours (IST)

| Time | Status |
|------|--------|
| 09:15 - 15:30 | **Market Open** (Mon-Fri) |
| 15:30 - 09:15 | Market Closed |
| Saturday-Sunday | Market Closed |

---

## Common Functions

### Get Current Time
```python
from common.timezone import get_ist_now
now = get_ist_now()  # Returns: datetime in IST
```

### Check Market Hours
```python
from common.timezone import is_market_hours
if is_market_hours():
    print("Market is open")
```

### Get Next Market Open
```python
from common.timezone import next_market_open
next_open = next_market_open()  # Returns: 09:15 IST tomorrow or today
```

### Get Next Market Close
```python
from common.timezone import next_market_close
next_close = next_market_close()  # Returns: 15:30 IST today or tomorrow
```

### Format for Display
```python
from common.timezone import format_ist
formatted = format_ist(get_ist_now())  # Returns: "2024-01-15 14:30:45 IST"
```

### Check if Weekday
```python
from common.timezone import is_weekday
if is_weekday():
    print("It's a trading day")
```

### Minutes Until Close
```python
from common.timezone import minutes_until_market_close
mins = minutes_until_market_close()  # Returns: 45 (if market open)
```

---

## Service Template

```python
"""Service with IST timestamps."""

from common.timezone import get_ist_now, is_market_hours, format_ist
from common.logging import get_logger

class MyService:
    def __init__(self, config, db):
        self.config = config
        self.db = db
        self.logger = get_logger(__name__)
    
    def process(self, symbol: str):
        """Process with IST timestamps."""
        now = get_ist_now()
        
        # Check market hours
        if not is_market_hours(now):
            self.logger.warning(
                "Market closed",
                extra={"time": format_ist(now)}
            )
            return None
        
        # Store with IST timestamp
        result = self.db.save({
            "symbol": symbol,
            "timestamp": now,
            "processed_at": now
        })
        
        self.logger.info(
            "Processed",
            extra={
                "symbol": symbol,
                "time": format_ist(now)
            }
        )
        
        return result
```

---

## Scheduler Template

```python
"""Scheduler with IST timezone."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.timezone import IST

scheduler = BackgroundScheduler(timezone=IST)

# Every 5 minutes during market hours (09:15-15:30 IST)
scheduler.add_job(
    ingest_data,
    CronTrigger(
        day_of_week='mon-fri',
        hour='9-15',
        minute='*/5',
        timezone=IST
    ),
    id='ingestion_job'
)

# After market close (17:00 IST)
scheduler.add_job(
    batch_jobs,
    CronTrigger(
        day_of_week='mon-fri',
        hour=17,
        minute=0,
        timezone=IST
    ),
    id='batch_jobs'
)

scheduler.start()
```

---

## API Response Template

```python
"""API with IST timestamps."""

from fastapi import FastAPI
from common.timezone import get_ist_now, format_ist, is_market_open

app = FastAPI()

@app.get("/api/predictions")
def get_predictions():
    return {
        "timestamp": format_ist(get_ist_now()),
        "timezone": "IST (UTC+5:30)",
        "market_open": is_market_open(),
        "predictions": [
            {
                "symbol": "AAPL",
                "action": "BUY",
                "predicted_at": format_ist(get_ist_now()),
                "confidence": 0.75
            }
        ]
    }
```

---

## Test Template

```python
"""Tests with IST timezone."""

import pytest
from datetime import datetime
from common.timezone import IST, is_market_hours

@pytest.fixture
def ist_now():
    return datetime.now(IST)

def test_market_hours_open():
    # 09:15 IST on Monday
    market_open = datetime(2024, 1, 15, 9, 15, tzinfo=IST)
    assert is_market_hours(market_open) == True

def test_market_hours_closed():
    # 16:00 IST (after close)
    after_hours = datetime(2024, 1, 15, 16, 0, tzinfo=IST)
    assert is_market_hours(after_hours) == False

def test_market_hours_weekend():
    # Saturday
    weekend = datetime(2024, 1, 20, 10, 0, tzinfo=IST)
    assert is_market_hours(weekend) == False
```

---

## Database

### Set Timezone
```sql
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

### Verify Timezone
```sql
SELECT current_timestamp;  -- Should show IST time
```

### Query with IST
```sql
-- All timestamps are automatically in IST
SELECT symbol, timestamp FROM prices_raw
WHERE timestamp > NOW() - INTERVAL '1 day';
```

---

## Configuration

### `config/default.yaml`

```yaml
timezone:
  name: Asia/Kolkata
  utc_offset: +05:30
  abbreviation: IST

ingestion:
  scheduling:
    market_open_hour: 9
    market_open_minute: 15
    market_close_hour: 15
    market_close_minute: 30
    timezone: Asia/Kolkata
```

---

## Logging

### Structured Logging with IST

```python
from common.logging import get_logger
from common.timezone import format_ist, get_ist_now

logger = get_logger(__name__)

logger.info(
    "Processing complete",
    extra={
        "symbol": "AAPL",
        "timestamp": format_ist(get_ist_now()),
        "duration_ms": 1250
    }
)
```

### Log Output (JSON)
```json
{
  "timestamp": "2024-01-15T14:30:45.123456+05:30",
  "level": "INFO",
  "logger": "services.noise_filter.service",
  "message": "Processing complete",
  "symbol": "AAPL",
  "duration_ms": 1250
}
```

---

## Troubleshooting

### Issue: Getting UTC time instead of IST

**Solution:** Use `get_ist_now()` instead of `datetime.now()`

```python
# WRONG
from datetime import datetime
now = datetime.now()  # Returns UTC

# CORRECT
from common.timezone import get_ist_now
now = get_ist_now()  # Returns IST
```

### Issue: Market hours check not working

**Solution:** Use `is_market_hours()` function

```python
# WRONG
if hour >= 14 and hour <= 21:  # UTC hours
    pass

# CORRECT
from common.timezone import is_market_hours
if is_market_hours():
    pass
```

### Issue: Database showing UTC time

**Solution:** Set PostgreSQL timezone to IST

```sql
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

### Issue: Scheduler running at wrong time

**Solution:** Use IST timezone in CronTrigger

```python
# WRONG
CronTrigger(hour=14, minute=30)  # UTC

# CORRECT
from common.timezone import IST
CronTrigger(hour=9, minute=15, timezone=IST)  # IST
```

---

## Imports Cheat Sheet

```python
# Get current time
from common.timezone import get_ist_now

# Check market hours
from common.timezone import is_market_hours, is_market_open

# Get market times
from common.timezone import next_market_open, next_market_close

# Format timestamps
from common.timezone import format_ist, get_ist_timestamp

# Check day
from common.timezone import is_weekday, is_weekend

# Get time deltas
from common.timezone import minutes_until_market_close, minutes_since_market_open

# Timezone objects
from common.timezone import IST, UTC

# Convert between timezones
from common.timezone import to_ist, to_utc
```

---

## Summary

| What | How |
|------|-----|
| Current time | `get_ist_now()` |
| Market open? | `is_market_hours()` |
| Format time | `format_ist(dt)` |
| Next open | `next_market_open()` |
| Next close | `next_market_close()` |
| Weekday? | `is_weekday()` |
| Weekend? | `is_weekend()` |
| Minutes to close | `minutes_until_market_close()` |
| Minutes since open | `minutes_since_market_open()` |

**Remember: IST = UTC+5:30, Market hours = 09:15-15:30 IST (Mon-Fri)**
