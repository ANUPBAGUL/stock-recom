# 🔧 Environment Setup Guide

## Prerequisites

- **OS:** macOS, Linux, or Windows (WSL2)
- **Python:** 3.10 or higher
- **PostgreSQL:** 15 or higher
- **Redis:** 7 or higher
- **Git:** Latest version

---

## Step 1: Python Setup

### macOS
```bash
brew install python@3.10
python3.10 --version
```

### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3.10-dev
python3.10 --version
```

### Windows (WSL2)
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3.10-dev
python3.10 --version
```

---

## Step 2: Clone Repository

```bash
git clone <repository-url>
cd stock_recommendationssssss
```

---

## Step 3: Virtual Environment

```bash
# Create virtual environment
python3.10 -m venv venv

# Activate (macOS/Linux)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Verify
python --version  # Should be 3.10+
```

---

## Step 4: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 5: PostgreSQL Setup

### macOS
```bash
brew install postgresql@15
brew services start postgresql@15
```

### Linux (Ubuntu/Debian)
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

### Windows (WSL2)
```bash
sudo apt install postgresql postgresql-contrib
sudo service postgresql start
```

### Create Database & User

```bash
# Connect to PostgreSQL
psql -U postgres

# In psql:
CREATE DATABASE stock_predictions;
CREATE USER stock_user WITH PASSWORD 'stock_password_123';
ALTER ROLE stock_user SET client_encoding TO 'utf8';
ALTER ROLE stock_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE stock_user SET default_transaction_deferrable TO on;
ALTER ROLE stock_user SET timezone TO 'Asia/Kolkata';
GRANT ALL PRIVILEGES ON DATABASE stock_predictions TO stock_user;
\q
```

### Verify Connection

```bash
psql -U stock_user -d stock_predictions -h localhost
# Should connect successfully
\q
```

---

## Step 6: Redis Setup

### macOS
```bash
brew install redis
brew services start redis
```

### Linux (Ubuntu/Debian)
```bash
sudo apt install redis-server
sudo systemctl start redis-server
```

### Windows (WSL2)
```bash
sudo apt install redis-server
sudo service redis-server start
```

### Verify Connection

```bash
redis-cli ping
# Should return: PONG
```

---

## Step 7: Environment Variables

### Create `.env` file

```bash
cp .env.example .env
```

### Edit `.env`

```bash
# Database
DATABASE_URL=postgresql://stock_user:stock_password_123@localhost:5432/stock_predictions

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys (get from respective services)
ALPHA_VANTAGE_API_KEY=your_key_here
YAHOO_FINANCE_API_KEY=your_key_here
POLYGON_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
FINNHUB_API_KEY=your_key_here

# Environment
ENVIRONMENT=development
LOG_LEVEL=INFO
DEBUG=True
```

---

## Step 8: Get API Keys

### Alpha Vantage
1. Go to https://www.alphavantage.co/
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `ALPHA_VANTAGE_API_KEY=...`

### Yahoo Finance
- No API key needed (uses yfinance library)

### Polygon.io
1. Go to https://polygon.io/
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `POLYGON_API_KEY=...`

### NewsAPI
1. Go to https://newsapi.org/
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `NEWS_API_KEY=...`

### Finnhub
1. Go to https://finnhub.io/
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `FINNHUB_API_KEY=...`

---

## Step 9: Initialize Database

```bash
# Run migrations
alembic upgrade head

# Verify tables created
psql -U stock_user -d stock_predictions -h localhost
\dt
# Should show all tables
\q
```

---

## Step 10: Verify Setup

```bash
# Test Python imports
python -c "import pandas; import sqlalchemy; print('✓ Dependencies OK')"

# Test database connection
python -c "from common.database import Database; db = Database(); print('✓ Database OK')"

# Test Redis connection
python -c "import redis; r = redis.Redis(); r.ping(); print('✓ Redis OK')"

# Run tests
pytest tests/ -v --cov=services --cov-report=term-missing
```

---

## Troubleshooting

### PostgreSQL Connection Error
```bash
# Check if PostgreSQL is running
psql -U postgres

# If not running:
# macOS: brew services start postgresql@15
# Linux: sudo systemctl start postgresql
# Windows: sudo service postgresql start
```

### Redis Connection Error
```bash
# Check if Redis is running
redis-cli ping

# If not running:
# macOS: brew services start redis
# Linux: sudo systemctl start redis-server
# Windows: sudo service redis-server start
```

### Python Import Error
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Clear cache
pip cache purge
```

### Database Migration Error
```bash
# Check migration status
alembic current

# Downgrade and retry
alembic downgrade base
alembic upgrade head
```

---

## Quick Start Checklist

```
□ Python 3.10+ installed
□ Virtual environment created and activated
□ Dependencies installed (pip install -r requirements.txt)
□ PostgreSQL running and database created
□ Redis running
□ .env file created with API keys
□ Database migrations applied (alembic upgrade head)
□ All verification tests passing
□ Ready to start development!
```

---

## Next Steps

1. Read `DEVELOPMENT_WORKFLOW.md` for how to work locally
2. Read `CODING_STANDARDS.md` for code quality requirements
3. Start with Sprint 0 in `SPRINT_PLAN.md`
