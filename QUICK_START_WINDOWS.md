# Quick Start Guide - Windows

## Step 1: Install Dependencies

Open PowerShell or Command Prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

Or use the provided script:

**PowerShell:**
```powershell
.\run_tests.ps1
```

**Command Prompt:**
```cmd
run_tests.bat
```

## Step 2: Run Tests

After dependencies are installed, run tests with:

```bash
python -m pytest test_common.py test_api.py -v
```

Or use the script above which does both.

## Step 3: Start API Server

```bash
python -m uvicorn main:app --reload --port 8000
```

## Step 4: Test Endpoints

Open a new terminal and test:

```bash
# Health check
curl http://localhost:8000/health

# Root endpoint
curl http://localhost:8000/

# Metrics
curl http://localhost:8000/metrics
```

## Troubleshooting

### pytest not found
Make sure you've installed dependencies:
```bash
pip install -r requirements.txt
```

Then use:
```bash
python -m pytest test_common.py test_api.py -v
```

### Port 8000 already in use
Use a different port:
```bash
python -m uvicorn main:app --reload --port 8001
```

### Database connection error
Make sure PostgreSQL is running or use SQLite for testing:
```bash
# Tests use SQLite in-memory by default
python -m pytest test_common.py test_api.py -v
```

## Project Structure

```
stock_recommendationssssss/
├── common/                 # Shared utilities
│   ├── database.py
│   ├── exceptions.py
│   ├── logging.py
│   ├── metrics.py
│   ├── retry.py
│   ├── validators.py
│   ├── repository.py
│   ├── base_service.py
│   ├── config.py
│   └── __init__.py
├── main.py                 # FastAPI application
├── orchestrator.py         # Service orchestration
├── models.py               # SQLAlchemy ORM models
├── schemas.py              # Pydantic API models
├── conftest.py             # pytest configuration
├── test_common.py          # Common utilities tests
├── test_api.py             # API endpoint tests
├── requirements.txt        # Dependencies
├── pyproject.toml          # Project configuration
├── .env                    # Environment variables
├── docker-compose.yml      # Docker setup
├── Dockerfile              # Container image
├── SPRINT_0_SCHEMA.sql     # Database schema
└── Docs/                   # Documentation
```

## Next Steps

1. ✅ Sprint 0: Database & Infrastructure (Complete)
2. ✅ Sprint 1: Project Skeleton (Complete)
3. 📋 Sprint 2: Noise Filter Service (Next)

Run tests to verify everything is working!
