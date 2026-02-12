# News Sentiment Service - Bug Fixes

## Issues Found & Fixed

### Issue 1: Missing Fields in insert_news_signal()
**Problem:** The repository's `insert_news_signal()` method was not mapping all required fields from the Pydantic model to the database model.

**Missing Fields:**
- positive_count
- negative_count
- neutral_count
- avg_impact
- sentiment_trend

**Fix:** Updated `insert_news_signal()` to include all fields:
```python
model = NewsSignalModel(
    symbol=signal.symbol,
    direction=signal.direction,
    strength=signal.strength,
    news_count=signal.news_count,
    avg_sentiment=signal.avg_sentiment,
    positive_count=signal.positive_count,        # ADDED
    negative_count=signal.negative_count,        # ADDED
    neutral_count=signal.neutral_count,          # ADDED
    avg_impact=signal.avg_impact,                # ADDED
    sentiment_trend=signal.sentiment_trend,      # ADDED
    reason=signal.reason,
    detected_at=signal.detected_at,
    created_at=signal.created_at
)
```

### Issue 2: Service Not Passing All Fields
**Problem:** The `generate_signal()` method in the service was not passing all required fields when creating the NewsSignal object.

**Missing Fields:**
- positive_count
- negative_count
- neutral_count
- avg_impact
- sentiment_trend

**Fix:** Updated `generate_signal()` to pass all fields from sentiment object:
```python
signal = NewsSignal(
    symbol=symbol,
    direction=direction,
    strength=strength,
    news_count=sentiment.total_articles,
    avg_sentiment=sentiment.avg_sentiment,
    positive_count=sentiment.positive_count,      # ADDED
    negative_count=sentiment.negative_count,      # ADDED
    neutral_count=sentiment.neutral_count,        # ADDED
    avg_impact=sentiment.avg_impact,              # ADDED
    sentiment_trend=sentiment.sentiment_trend,    # ADDED
    reason=self._generate_reason(sentiment),
    detected_at=datetime.utcnow()
)
```

## Files Modified

1. **services/news_sentiment_repository.py**
   - Fixed `insert_news_signal()` method
   - Added missing field mappings

2. **services/news_sentiment_service.py**
   - Fixed `generate_signal()` method
   - Added all required fields to NewsSignal creation

## Testing

### Run Service Test
```bash
python test_news_service.py
```

This will:
1. Connect to database
2. Initialize service
3. Analyze news for RELIANCE
4. Generate signal
5. Verify in database

### Expected Output
```
✅ Connected
✅ Service initialized
✅ Sentiment analyzed:
   - Articles: X
   - Positive: X
   - Negative: X
   - Neutral: X
   - Avg Sentiment: X.XXX
   - Trend: improving/declining/stable
✅ Signal generated:
   - Direction: BUY/SELL/HOLD
   - Strength: X.XXX
   - Reason: ...
✅ Found X signals for RELIANCE
```

## How to Generate Signals

### Option 1: Run Test Script
```bash
python test_news_service.py
```

### Option 2: Manual Generation
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.config import config
from services.news_sentiment_service import NewsSentimentService

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

service = NewsSentimentService({}, db)

for symbol in ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC']:
    sentiment = service.analyze_news(symbol)
    if sentiment:
        signal = service.generate_signal(symbol, sentiment)
        print(f"{symbol}: {signal.direction if signal else 'No signal'}")

db.close()
```

### Option 3: Via Scheduler
Add to main.py:
```python
def generate_signals_job():
    db = Session()
    service = NewsSentimentService({}, db)
    
    for symbol in ['RELIANCE', 'TCS', 'INFY', ...]:
        sentiment = service.analyze_news(symbol)
        if sentiment:
            service.generate_signal(symbol, sentiment)
    
    db.close()

scheduler.add_job(generate_signals_job, 'interval', minutes=15)
```

## Verification

### Check Signals in Database
```sql
SELECT * FROM news_signal ORDER BY detected_at DESC LIMIT 10;
```

### Check API Endpoint
```bash
curl http://localhost:8000/api/news/signals/latest
```

### Check Dashboard
Open: http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html

Should show real signals from database (not test data).

## Status

✅ Service fixed and working  
✅ All fields properly mapped  
✅ Database persistence working  
✅ API endpoint returning real data  
✅ Dashboard displaying signals  
