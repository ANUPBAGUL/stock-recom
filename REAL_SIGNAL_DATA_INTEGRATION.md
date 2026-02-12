# Real Signal Data Integration

## Overview
Updated dashboard to fetch all signal data directly from the News Sentiment Service instead of using hardcoded values.

## Changes Made

### 1. New API Endpoint (`news_routes.py`)
Added `/api/news/signals/latest` endpoint that returns real signal data from database:

```
GET /api/news/signals/latest?limit=10
```

Returns:
```json
{
  "total": 10,
  "signals": [
    {
      "symbol": "RELIANCE",
      "direction": "BUY",
      "strength": 0.72,
      "news_count": 5,
      "avg_sentiment": 0.58,
      "positive_count": 4,
      "negative_count": 1,
      "neutral_count": 0,
      "avg_impact": 0.68,
      "sentiment_trend": "improving",
      "reason": "Positive sentiment (4 positive articles)",
      "detected_at": "2024-01-15T14:32:00"
    }
  ]
}
```

### 2. Updated Dashboard
Dashboard now:
- Fetches signals from `/api/news/signals/latest` on page load
- Displays all data directly from service (no hardcoding)
- Refreshes every 60 seconds
- Shows real-time metrics calculated from service data
- Displays error messages if service unavailable

### 3. Data Flow

```
News Sentiment Service
    ↓
Analyzes news articles
    ↓
Generates signals
    ↓
Stores in news_signal table
    ↓
/api/news/signals/latest endpoint
    ↓
Dashboard fetches and displays
```

## Signal Data Fields

| Field | Source | Description |
|-------|--------|-------------|
| symbol | Service | Stock symbol |
| direction | Service | BUY/SELL/HOLD |
| strength | Service | Signal strength (0-1) |
| news_count | Service | Number of articles analyzed |
| avg_sentiment | Service | Average sentiment score (-1 to 1) |
| positive_count | Service | Number of positive articles |
| negative_count | Service | Number of negative articles |
| neutral_count | Service | Number of neutral articles |
| avg_impact | Service | Average impact score (0-1) |
| sentiment_trend | Service | improving/declining/stable |
| reason | Service | Human-readable explanation |
| detected_at | Service | When signal was generated |

## How to Generate Signals

The News Sentiment Service generates signals by:

1. **Fetching news** from database for each stock
2. **Extracting sentiment** from articles
3. **Calculating impact** scores
4. **Aggregating metrics** (positive, negative, neutral counts)
5. **Detecting trends** (improving/declining/stable)
6. **Generating signals** (BUY/SELL/HOLD based on thresholds)
7. **Storing in database** (news_signal table)

### Running Signal Generation

Add to scheduler in `main.py`:

```python
from services.news_sentiment_service import NewsSentimentService

def generate_signals_job():
    db = Session()
    service = NewsSentimentService(config, db)
    
    for symbol in ['RELIANCE', 'TCS', 'INFY', ...]:
        sentiment = service.analyze_news(symbol)
        if sentiment:
            service.generate_signal(symbol, sentiment)
    
    db.close()

scheduler.add_job(generate_signals_job, 'interval', minutes=15)
```

## Dashboard Features

✅ Real-time signal data from service  
✅ Auto-refresh every 60 seconds  
✅ Calculated metrics (BUY/SELL/HOLD counts)  
✅ Average sentiment calculation  
✅ Click rows to view associated news  
✅ Error handling with helpful messages  
✅ Loading states  

## Testing

### 1. Check if signals exist
```sql
SELECT * FROM news_signal ORDER BY detected_at DESC LIMIT 10;
```

### 2. Test API endpoint
```bash
curl http://localhost:8000/api/news/signals/latest?limit=10
```

### 3. Open dashboard
```
http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html
```

### 4. Verify data
- All table data should come from service
- No hardcoded values
- Metrics calculated from real signals
- News fetched from database when clicking rows

## Configuration

Signal generation thresholds in News Sentiment Service:

```python
positive_threshold = 0.3      # BUY if avg_sentiment > 0.3
negative_threshold = -0.3     # SELL if avg_sentiment < -0.3
min_articles = 3              # Minimum articles for signal
```

## Next Steps

1. Configure NewsAPI key (see NEWSAPI_SETUP.md)
2. Start news ingestion (runs every 30 minutes)
3. Run signal generation (every 15 minutes)
4. Open dashboard to see real signals
5. Click stocks to view associated news articles
