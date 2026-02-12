# Quick Start: Real News Data Collection

## 5-Minute Setup

### Step 1: Get NewsAPI Key (2 minutes)
1. Go to https://newsapi.org/
2. Click "Get API Key"
3. Sign up (free account)
4. Copy your API key

### Step 2: Configure System (1 minute)
Add to your environment:
```bash
export NEWSAPI_KEY="your_key_here"
```

Or edit `common/config.py` and add:
```python
'newsapi': {
    'api_key': 'your_key_here',
    'base_url': 'https://newsapi.org/v2',
    'timeout': 10
}
```

### Step 3: Start System (1 minute)
```bash
python main.py
```

### Step 4: Verify (1 minute)
1. Check logs for "News ingestion completed"
2. Open dashboard: http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html
3. Click on any stock (e.g., RELIANCE)
4. See real news articles from database

## What Happens

- **Every 30 minutes**: System fetches latest news for all stocks
- **Automatic storage**: Articles saved to database
- **Real-time display**: Dashboard shows actual news data
- **Sentiment analysis**: News Sentiment Service analyzes articles

## Files Created/Modified

1. `services/ingestion/sources/newsapi_adapter.py` - NewsAPI integration
2. `services/ingestion/news_service.py` - News ingestion logic
3. `main.py` - Added news scheduler
4. `dashboards/news_sentiment_indian_market_dashboard.html` - Updated to fetch real data

## Testing

### Check if news is being collected
```sql
SELECT COUNT(*) FROM news_raw;
SELECT * FROM news_raw WHERE symbol = 'RELIANCE' LIMIT 5;
```

### Test API endpoint
```bash
curl http://localhost:8000/api/news/symbol/RELIANCE?limit=10
```

### Monitor logs
```bash
tail -f logs/app.log | grep "News ingestion"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No news in dashboard | Wait 30 min for first ingestion, check API key |
| API errors | Verify NewsAPI key, check internet connection |
| Database errors | Ensure PostgreSQL is running, check connection |
| Empty results | Check if news_raw table exists, verify stock symbols |

## Next: Sentiment Analysis

Once news is collecting, the News Sentiment Service will:
1. Extract sentiment from articles
2. Calculate impact scores
3. Generate BUY/SELL/HOLD signals
4. Store results in database

## Support

- NewsAPI docs: https://newsapi.org/docs
- Check logs for detailed error messages
- Verify database connectivity
- Ensure API key has remaining requests
