# Service Troubleshooting Guide

## Issue: "Error loading signals from service"

### Root Causes
1. **No signals in database** - News Sentiment Service hasn't generated signals yet
2. **API endpoint not working** - Database connection issue
3. **Service not running** - News Sentiment Service not initialized

### Solution Steps

#### Step 1: Run Diagnostic Script
```bash
python diagnose_service.py
```

This will check:
- ✅ Database connection
- ✅ Table existence (news_signal, news_raw)
- ✅ API endpoints
- ✅ Service health

#### Step 2: Check Database Directly
```sql
-- Check if news_signal table exists
SELECT * FROM news_signal LIMIT 5;

-- Check if news_raw table exists
SELECT COUNT(*) FROM news_raw;

-- Check if any signals exist
SELECT COUNT(*) FROM news_signal;
```

#### Step 3: Test API Endpoints
```bash
# Test health check
curl http://localhost:8000/health

# Test signals endpoint
curl http://localhost:8000/api/news/signals/latest

# Test test endpoint
curl http://localhost:8000/api/news/signals/test
```

#### Step 4: Generate Signals
If no signals exist, run the News Sentiment Service:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.config import config
from services.news_sentiment_service import NewsSentimentService

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

service = NewsSentimentService({}, db)

# Analyze news for each stock
for symbol in ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC']:
    sentiment = service.analyze_news(symbol)
    if sentiment:
        signal = service.generate_signal(symbol, sentiment)
        print(f"{symbol}: {signal.direction if signal else 'No signal'}")

db.close()
```

### Dashboard Behavior

**If signals exist in database:**
- ✅ Shows real data from database
- ✅ Status: "✓ Healthy"
- ✅ Data source: "database"

**If no signals in database:**
- ⚠️ Falls back to test data
- ⚠️ Status: "⚠️ Test Mode"
- ⚠️ Shows message: "Using test data (no real signals in database yet)"

**If API error:**
- ❌ Shows error message
- ❌ Check browser console for details
- ❌ Verify API is running

### Common Issues

| Issue | Check | Fix |
|-------|-------|-----|
| No signals showing | `SELECT COUNT(*) FROM news_signal;` | Run signal generation |
| API error 500 | Check logs | Verify database connection |
| API error 404 | Endpoint exists? | Restart API server |
| Database connection failed | PostgreSQL running? | Start database |
| Empty news_raw table | News ingestion ran? | Configure NewsAPI key |

### Quick Fixes

**1. Restart API Server**
```bash
# Stop current server (Ctrl+C)
# Start new server
python main.py
```

**2. Check Logs**
```bash
tail -f logs/app.log
```

**3. Verify Database**
```bash
psql -U user -d stock_db -c "SELECT COUNT(*) FROM news_signal;"
```

**4. Generate Test Data**
```bash
# Use test endpoint
curl http://localhost:8000/api/news/signals/test
```

### Next Steps

1. **If using test data:**
   - Configure NewsAPI key
   - Run news ingestion
   - Run signal generation
   - Refresh dashboard

2. **If database is empty:**
   - Check news_raw table has data
   - Run News Sentiment Service
   - Wait for signals to be generated

3. **If API is down:**
   - Check error logs
   - Verify database connection
   - Restart server

### Support

- Check `diagnose_service.py` output
- Review browser console (F12)
- Check server logs
- Verify database connectivity
- Ensure all services are running
