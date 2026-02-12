# 🚀 Development Workflow Guide

## Timezone

**All times in this project are in IST (Indian Standard Time, UTC+5:30).**

- Market open: 09:15 IST (Monday-Friday)
- Market close: 15:30 IST (Monday-Friday)
- Batch jobs: 17:00 IST (after market close)
- All logs show IST timestamps
- All database timestamps are stored in IST
- All API responses return IST timestamps

Use `from common.timezone import get_ist_now()` instead of `datetime.now()`.

---

## Daily Development Cycle

### 1. Start Your Day

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Pull latest changes
git pull origin main

# Install any new dependencies
pip install -r requirements.txt

# Start PostgreSQL and Redis
# macOS:
brew services start postgresql@15
brew services start redis

# Linux:
sudo systemctl start postgresql
sudo systemctl start redis-server

# Windows (WSL2):
sudo service postgresql start
sudo service redis-server start
```

### 2. Run Tests Before Coding

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/services/noise_filter/test_service.py -v

# Run with coverage
pytest tests/ --cov=services --cov-report=term-missing

# Run only unit tests (fast)
pytest tests/unit/ -v

# Run only integration tests (slower)
pytest tests/integration/ -v
```

### 3. Code Quality Checks

```bash
# Check linting
ruff check .

# Fix linting issues automatically
ruff check . --fix

# Format code
black .

# Type checking
mypy services/

# All checks at once
ruff check . && black . && mypy services/
```

### 4. Write Code

Follow the structure in `CODING_STANDARDS.md`:
- Type hints on all functions
- Docstrings (Google style)
- Pydantic validation
- Custom exceptions
- Structured logging
- Metrics collection

### 5. Run Tests Again

```bash
# After making changes
pytest tests/ -v --cov=services

# Must have >80% coverage
pytest tests/ --cov=services --cov-report=term-missing
```

### 6. Commit Code

```bash
# Check what changed
git status

# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: implement noise filter service

- Add multi-layer filtering (statistical, volume, trend)
- Implement adaptive threshold calculation
- Add confidence scoring (0-1)
- Add 85% test coverage"

# Push to remote
git push origin feature/noise-filter
```

---

## Running Locally

### Start All Services

```bash
# Terminal 1: Start PostgreSQL
brew services start postgresql@15

# Terminal 2: Start Redis
brew services start redis

# Terminal 3: Start application
python -m uvicorn api.main:app --reload --port 8000

# Terminal 4: Run scheduler (for background jobs)
python -m orchestrator.scheduler
```

### Access Application

- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Metrics:** http://localhost:9090/metrics

---

## Testing

### Unit Tests (Fast)

```bash
# Run all unit tests
pytest tests/unit/ -v

# Run specific service tests
pytest tests/unit/services/noise_filter/ -v

# Run with coverage
pytest tests/unit/ --cov=services --cov-report=html
```

### Integration Tests (Slower)

```bash
# Run all integration tests
pytest tests/integration/ -v

# Run specific integration test
pytest tests/integration/test_prediction_pipeline.py -v
```

### Test Coverage

```bash
# Generate coverage report
pytest tests/ --cov=services --cov-report=html

# Open report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

### Test Database

```bash
# Tests use separate test database
# Configured in pytest.ini

# Reset test database
pytest tests/ --create-db

# Keep test database between runs
pytest tests/ --keep-db
```

---

## Debugging

### Print Debugging

```python
# Use logging instead of print
from common.logging import get_logger

logger = get_logger(__name__)

logger.debug("Debug info", extra={"variable": value})
logger.info("Info message", extra={"context": data})
logger.warning("Warning", extra={"issue": problem})
logger.error("Error", extra={"error": str(e)})
```

### Interactive Debugging

```bash
# Start Python REPL
python

# Import and test
from services.noise_filter.service import NoiseFilterService
from common.database import Database

db = Database()
service = NoiseFilterService(config, db)
result = service.filter_moves("AAPL")
```

### Debugger (ipdb)

```python
# Add breakpoint in code
import ipdb; ipdb.set_trace()

# Or use built-in breakpoint (Python 3.7+)
breakpoint()

# Commands:
# n - next line
# s - step into
# c - continue
# l - list code
# p variable - print variable
# h - help
```

### Database Debugging

```bash
# Connect to database
psql -U stock_user -d stock_predictions

# List tables
\dt

# Query data
SELECT * FROM signals LIMIT 10;

# Check table structure
\d signals

# Exit
\q
```

### Redis Debugging

```bash
# Connect to Redis
redis-cli

# List all keys
KEYS *

# Get value
GET key_name

# Delete key
DEL key_name

# Monitor commands
MONITOR

# Exit
EXIT
```

---

## Common Tasks

### Add New Service

```bash
# 1. Create service directory
mkdir -p services/my_service/tests

# 2. Create files
touch services/my_service/__init__.py
touch services/my_service/service.py
touch services/my_service/repository.py
touch services/my_service/models.py
touch services/my_service/config.py
touch services/my_service/tests/__init__.py
touch services/my_service/tests/test_service.py

# 3. Follow template in CODING_STANDARDS.md
# 4. Add configuration to config/default.yaml
# 5. Write tests (80%+ coverage)
# 6. Run: pytest tests/services/my_service/ -v
```

### Add Database Migration

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Review migration in alembic/versions/

# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

### Update Dependencies

```bash
# Add new dependency
pip install package_name

# Update requirements.txt
pip freeze > requirements.txt

# Commit changes
git add requirements.txt
git commit -m "chore: add package_name dependency"
```

### Run Specific Service

```bash
# Test noise filter service
pytest tests/services/noise_filter/ -v --cov=services.noise_filter

# Test ingestion service
pytest tests/services/ingestion/ -v --cov=services.ingestion

# Test signal services
pytest tests/services/breakout/ -v --cov=services.breakout
pytest tests/services/momentum/ -v --cov=services.momentum
pytest tests/services/volume_anomaly/ -v --cov=services.volume_anomaly
```

---

## Git Workflow

### Create Feature Branch

```bash
# Create and switch to branch
git checkout -b feature/service-name

# Make changes and commit
git add .
git commit -m "feat: implement service"

# Push to remote
git push origin feature/service-name

# Create pull request on GitHub
```

### Code Review

```bash
# Before merging, ensure:
# 1. All tests passing: pytest tests/ -v
# 2. Coverage >80%: pytest tests/ --cov=services
# 3. No linting issues: ruff check .
# 4. Code formatted: black .
# 5. Type checking passes: mypy services/
```

### Merge to Main

```bash
# After approval, merge
git checkout main
git pull origin main
git merge feature/service-name
git push origin main

# Delete feature branch
git branch -d feature/service-name
git push origin --delete feature/service-name
```

---

## Performance Profiling

### Profile Function

```python
import cProfile
import pstats

# Profile function
profiler = cProfile.Profile()
profiler.enable()

# Run code
result = service.filter_moves("AAPL")

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 functions
```

### Memory Profiling

```bash
# Install memory profiler
pip install memory-profiler

# Profile function
python -m memory_profiler script.py
```

---

## Troubleshooting

### Tests Failing

```bash
# Clear cache
pytest --cache-clear

# Run with verbose output
pytest tests/ -vv

# Run with print statements
pytest tests/ -s

# Run specific test
pytest tests/test_file.py::test_function -v
```

### Database Issues

```bash
# Reset database
dropdb stock_predictions
createdb stock_predictions
alembic upgrade head

# Check migrations
alembic current
alembic history
```

### Import Errors

```bash
# Reinstall package in development mode
pip install -e .

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

---

## Pre-Commit Checklist

Before pushing code:

```
□ All tests passing (pytest tests/ -v)
□ Coverage >80% (pytest tests/ --cov=services)
□ No linting issues (ruff check .)
□ Code formatted (black .)
□ Type checking passes (mypy services/)
□ Docstrings on all public functions
□ Type hints on all functions
□ No hardcoded values (use config)
□ Pydantic validation for inputs
□ Custom exceptions used
□ Structured logging with extra={}
□ Metrics collected
□ Git commit message descriptive
```

---

## Resources

- **Pytest:** https://docs.pytest.org/
- **SQLAlchemy:** https://docs.sqlalchemy.org/
- **FastAPI:** https://fastapi.tiangolo.com/
- **Pydantic:** https://docs.pydantic.dev/
- **Ruff:** https://docs.astral.sh/ruff/
