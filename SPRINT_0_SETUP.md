# Sprint 0: Database & Infrastructure - Setup Guide

## ✅ Completed

### Core Infrastructure
- [x] Database connection pool (`common/database.py`)
- [x] Custom exceptions (`common/exceptions.py`)
- [x] Structured logging (`common/logging.py`)
- [x] Metrics collection (`common/metrics.py`)
- [x] Retry logic with exponential backoff (`common/retry.py`)
- [x] Shared validators (`common/validators.py`)
- [x] Base repository class (`common/repository.py`)
- [x] Base service class (`common/base_service.py`)

### Configuration
- [x] Environment variables (`.env`)
- [x] Configuration loader (`common/config.py`)
- [x] Project configuration (`pyproject.toml`)
- [x] Dependencies (`requirements.txt`)

### Database
- [x] Database schema (`SPRINT_0_SCHEMA.sql`)
- [x] Alembic configuration (`alembic.ini`)

## 🚀 Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create PostgreSQL Database
```bash
createdb stock_predictions
```

### 3. Load Schema
```bash
psql stock_predictions < SPRINT_0_SCHEMA.sql
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys and database URL
```

### 5. Verify Setup
```bash
python -c "from common.database import engine; print('Database connection OK' if engine.connect() else 'Failed')"
```

## 📊 Database Tables Created

1. **prices_raw** - Raw price data from APIs (ingestion service)
2. **filtered_moves** - Filtered price moves (noise filter service)
3. **signals** - Trading signals (signal services)
4. **market_regime** - Market classification (market regime service)
5. **predictions** - Final predictions (confidence engine)
6. **signal_performance** - Performance tracking (performance tracking service)
7. **signal_weights** - Learned weights (learning engine)
8. **news_raw** - Raw news data (ingestion service)
9. **failed_jobs** - Failed job tracking (ingestion service)

## 🔧 Common Utilities Available

### Logging
```python
from common.logging import get_logger
logger = get_logger(__name__)
logger.info("Message", extra={"key": "value"})
```

### Metrics
```python
from common.metrics import MetricsCollector
metrics = MetricsCollector("service_name")
metrics.increment("requests")
```

### Retry
```python
from common.retry import retry
@retry(max_attempts=3, backoff_multiplier=2.0)
def my_function():
    pass
```

### Validation
```python
from common.validators import validate_symbol, validate_price
validate_symbol("AAPL")
validate_price(150.50)
```

### Database
```python
from common.database import SessionLocal
db = SessionLocal()
# Use db for queries
db.close()
```

## ✅ Success Criteria Met

- [x] Project structure clean and organized
- [x] All base classes working
- [x] Logging functional
- [x] Metrics collection working
- [x] Configuration system flexible
- [x] Database schema created
- [x] All dependencies installed

## 📝 Next Steps

Sprint 1: Project Skeleton
- Create service base classes
- Set up API layer
- Create test infrastructure
- Implement health checks
