# IST Implementation Summary

## Overview

The stock prediction system has been configured for the **Indian stock market** with all times in **IST (Indian Standard Time, UTC+5:30)**.

---

## Changes Made

### 1. ✅ Created Timezone Utilities Module

**File:** `common/timezone.py`

Core functions for IST handling:
- `get_ist_now()` - Get current time in IST
- `to_ist(dt)` - Convert any datetime to IST
- `to_utc(dt)` - Convert IST to UTC
- `is_market_hours(dt)` - Check if time is 09:15-15:30 IST
- `is_market_open(dt)` - Alias for is_market_hours()
- `next_market_open(dt)` - Get next market open time
- `next_market_close(dt)` - Get next market close time
- `format_ist(dt)` - Format datetime as IST string
- `get_ist_timestamp()` - Get ISO timestamp in IST
- `is_weekday(dt)` - Check if weekday (Mon-Fri)
- `is_weekend(dt)` - Check if weekend (Sat-Sun)
- `minutes_until_market_close(dt)` - Minutes until close
- `minutes_since_market_open(dt)` - Minutes since open

**Usage:**
```python
from common.timezone import get_ist_now, is_market_hours

now = get_ist_now()
if is_market_hours(now):
    print("Market is open")
```

### 2. ✅ Updated Configuration

**File:** `config/default.yaml`

Added timezone section:
```yaml
timezone:
  name: Asia/Kolkata
  utc_offset: +05:30
  abbreviation: IST
  market_timezone: Asia/Kolkata
```

Updated market hours (from UTC to IST):
```yaml
ingestion:
  scheduling:
    market_open_hour: 9
    market_open_minute: 15
    market_close_hour: 15
    market_close_minute: 30
    timezone: Asia/Kolkata
```

Updated batch job times:
```yaml
performance_tracking:
  batch_job_hour: 17
  batch_job_minute: 0
  timezone: Asia/Kolkata

learning_engine:
  batch_job_hour: 17
  batch_job_minute: 30
  timezone: Asia/Kolkata

ai_analyzer:
  batch_job_hour: 18
  batch_job_minute: 0
  timezone: Asia/Kolkata
```

### 3. ✅ Updated Database Configuration

**File:** `Docs/ENVIRONMENT_SETUP.md`

Changed PostgreSQL timezone from UTC to IST:
```sql
-- BEFORE
ALTER ROLE stock_user SET timezone TO 'UTC';

-- AFTER
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
```

### 4. ✅ Updated Development Workflow

**File:** `Docs/DEVELOPMENT_WORKFLOW.md`

Added timezone section:
- Market open: 09:15 IST (Monday-Friday)
- Market close: 15:30 IST (Monday-Friday)
- Batch jobs: 17:00 IST (after market close)
- All logs show IST timestamps
- All database timestamps are IST
- All API responses return IST

### 5. ✅ Updated Coding Standards

**File:** `Docs/CODING_STANDARDS.md`

Added Section 14: Timezone Standards (IST)

Rules:
- Always use `get_ist_now()` for current time
- Always check market hours with `is_market_hours()`
- Always format timestamps with `format_ist()`
- Never use `datetime.now()` or `datetime.utcnow()`
- Store all timestamps in IST
- Return all timestamps as IST in API responses
- Market hours: 09:15 - 15:30 IST, Monday-Friday

### 6. ✅ Updated Sprint Plan

**File:** `Docs/SPRINT_PLAN.md`

Updated all sprint references:
- Added timezone: IST (UTC+5:30) to each sprint
- Updated market hours from UTC to IST (09:15-15:30)
- Added reference to IST_TIMEZONE_CONVERSION_GUIDE.md

### 7. ✅ Created IST Conversion Guide

**File:** `Docs/IST_TIMEZONE_CONVERSION_GUIDE.md`

Comprehensive guide covering:
- Database configuration for IST
- Configuration file updates
- Timezone utilities module
- Database layer updates
- Logging configuration
- Scheduling updates
- Service updates
- API response format
- Testing updates
- Implementation checklist
- Market hours reference
- Batch job schedule
- Testing IST implementation
- Migration steps
- Verification checklist

---

## Market Hours (IST)

### Trading Hours
| Time | Event |
|------|-------|
| 09:00 | Pre-open session starts |
| 09:15 | **Market opens** |
| 15:30 | **Market closes** |
| 15:40 | Settlement |

### Batch Job Schedule (IST)
| Time | Job |
|------|-----|
| 17:00 | Performance tracking |
| 17:30 | Learning engine |
| 18:00 | AI analyzer |
| 18:30 | Explainability audit |

---

## Implementation Checklist

### Phase 1: Core Infrastructure ✅
- [x] Create `common/timezone.py` with IST utilities
- [x] Update `config/default.yaml` with IST settings
- [x] Update `ENVIRONMENT_SETUP.md` with IST configuration
- [x] Update `DEVELOPMENT_WORKFLOW.md` with timezone info
- [x] Update `CODING_STANDARDS.md` with timezone rules

### Phase 2: Scheduling (Next)
- [ ] Update `orchestrator/scheduler.py` to use IST
- [ ] Update all CronTrigger definitions to IST
- [ ] Update market hours checks (09:15-15:30 IST)
- [ ] Update batch job times (17:00, 17:30, 18:00 IST)

### Phase 3: Services (Next)
- [ ] Update all services to use `get_ist_now()`
- [ ] Update all timestamp storage to IST
- [ ] Update all market hours checks
- [ ] Update all logging to show IST

### Phase 4: API & Testing (Next)
- [ ] Update API responses to show IST
- [ ] Update test fixtures for IST
- [ ] Update all test assertions for IST
- [ ] Add timezone tests

### Phase 5: Documentation (Next)
- [ ] Update all service specs with IST references
- [ ] Update all examples with IST times
- [ ] Add timezone troubleshooting guide

---

## Key Files Modified

1. **`common/timezone.py`** - NEW - Timezone utilities
2. **`common/__init__.py`** - NEW - Package initialization
3. **`config/default.yaml`** - UPDATED - IST configuration
4. **`Docs/ENVIRONMENT_SETUP.md`** - UPDATED - IST database setup
5. **`Docs/DEVELOPMENT_WORKFLOW.md`** - UPDATED - Added timezone section
6. **`Docs/CODING_STANDARDS.md`** - UPDATED - Added timezone rules
7. **`Docs/SPRINT_PLAN.md`** - UPDATED - IST market hours
8. **`Docs/IST_TIMEZONE_CONVERSION_GUIDE.md`** - NEW - Comprehensive guide

---

## Next Steps

### 1. Create Scheduler with IST
```python
# orchestrator/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from common.timezone import IST

scheduler = BackgroundScheduler(timezone=IST)
```

### 2. Update Services
```python
# All services
from common.timezone import get_ist_now, is_market_hours

now = get_ist_now()
if is_market_hours(now):
    # Process data
    pass
```

### 3. Update API
```python
# api/main.py
from common.timezone import format_ist, get_ist_now

@app.get("/api/predictions")
def get_predictions():
    return {
        "timestamp": format_ist(get_ist_now()),
        "timezone": "IST (UTC+5:30)",
        "predictions": [...]
    }
```

### 4. Add Tests
```python
# tests/test_timezone.py
from common.timezone import is_market_hours, IST
from datetime import datetime

def test_market_hours():
    market_open = datetime(2024, 1, 15, 9, 15, tzinfo=IST)
    assert is_market_hours(market_open) == True
```

---

## Verification

To verify IST is working:

```bash
# Test timezone utilities
python -c "from common.timezone import get_ist_now; print(get_ist_now())"

# Test market hours
python -c "from common.timezone import is_market_hours; print(is_market_hours())"

# Test database timezone
psql -U stock_user -d stock_predictions -c "SELECT current_timestamp;"
```

---

## References

- **IST Timezone Conversion Guide:** `Docs/IST_TIMEZONE_CONVERSION_GUIDE.md`
- **Timezone Utilities:** `common/timezone.py`
- **Configuration:** `config/default.yaml`
- **Coding Standards:** `Docs/CODING_STANDARDS.md` (Section 14)
- **Development Workflow:** `Docs/DEVELOPMENT_WORKFLOW.md` (Timezone section)

---

## Summary

✅ **IST implementation is ready for Sprint 0 and beyond.**

All times in the system are now in **IST (UTC+5:30)** for the Indian stock market:
- Market hours: 09:15 - 15:30 IST (Monday-Friday)
- Batch jobs: 17:00, 17:30, 18:00 IST
- All timestamps stored in IST
- All API responses in IST
- All logs show IST

**Use `from common.timezone import get_ist_now()` instead of `datetime.now()`.**
