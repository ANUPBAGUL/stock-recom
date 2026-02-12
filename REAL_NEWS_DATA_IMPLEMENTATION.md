# Real News Data Collection Implementation

## Overview
Implemented real news data collection system that fetches actual news articles from NewsAPI and stores them in the database. The dashboard now displays real news data instead of hardcoded samples.

## Components Added

### 1. NewsAPI Adapter (`services/ingestion/sources/newsapi_adapter.py`)
- Fetches news articles from NewsAPI.org
- Maps Indian stock symbols to company names
- Returns articles with title, description, source, URL, and published date
- Handles API errors gracefully

### 2. News Ingestion Service (`services/ingestion/news_service.py`)
- Fetches and stores news articles in database
- Prevents duplicate articles
- Supports batch ingestion for multiple stocks
- Logs ingestion results

### 3. Updated Main Scheduler (`main.py`)
- Added news ingestion job running every 30 minutes
- Fetches news for all Indian stocks
- Runs alongside price data ingestion

### 4. Updated Dashboard (`dashboards/news_sentiment_indian_market_dashboard.html`)
- Fetches real news from `/api/news/symbol/{symbol}` endpoint
- Displays articles with source, date, and sentiment
- Shows error message if no data available
- Graceful fallback with helpful messages

## Data Flow

```
NewsAPI.org
    ↓
NewsAPI Adapter (fetches articles)
    ↓
News Ingestion Service (deduplicates & stores)
    ↓
news_raw table (database)
    ↓
/api/news/symbol/{symbol} endpoint
    ↓
Dashboard (displays real news)
```

## Setup Instructions

### 1. Get NewsAPI Key
- Visit https://newsapi.org/
- Sign up for free account
- Copy your API key

### 2. Configure API Key
Add to environment or config:
```bash
export NEWSAPI_KEY="your_api_key_here"
```

Or update `common/config.py`:
```python
config = {
    'newsapi': {
        'api_key': os.getenv('NEWSAPI_KEY', ''),
        'base_url': 'https://newsapi.org/v2',
        'timeout': 10
    }
}
```

### 3. Start the System
```bash
python main.py
```

### 4. Monitor News Ingestion
- Check logs for "News ingestion completed"
- Query database: `SELECT * FROM news_raw WHERE symbol = 'RELIANCE';`
- Open dashboard to see real news

## How It Works

1. **Scheduler**: Every 30 minutes, news ingestion job runs
2. **Fetch**: NewsAPI adapter queries for articles about each stock
3. **Deduplicate**: System checks if article already exists
4. **Store**: New articles inserted into `news_raw` table
5. **Display**: Dashboard fetches from `/api/news/symbol/{symbol}` API
6. **Sentiment**: News Sentiment Service analyzes articles and generates signals

## Database Schema

### news_raw Table
```sql
CREATE TABLE news_raw (
    id INTEGER PRIMARY KEY,
    symbol VARCHAR(10),
    title VARCHAR(500),
    description VARCHAR(2000),
    url VARCHAR(500),
    published_at DATETIME,
    source VARCHAR(100),
    sentiment FLOAT,
    created_at DATETIME
);
```

## API Endpoint

**GET** `/api/news/symbol/{symbol}?limit=50`

Response:
```json
{
  "symbol": "RELIANCE",
  "total": 5,
  "news": [
    {
      "id": 1,
      "title": "Reliance Q3 Results Beat Expectations",
      "description": "Reliance Industries reported strong Q3 results...",
      "url": "https://example.com/article",
      "source": "Reuters",
      "sentiment": null,
      "published_at": "2024-01-15T14:30:00"
    }
  ]
}
```

## Supported Stocks

- RELIANCE → Reliance Industries
- TCS → Tata Consultancy Services
- INFY → Infosys
- WIPRO → Wipro
- HDFC → HDFC Bank
- ICICI → ICICI Bank
- AXIS → Axis Bank
- MARUTI → Maruti Suzuki
- BAJAJ-AUTO → Bajaj Auto
- LT → Larsen & Toubro

## Features

✅ Real news data from NewsAPI  
✅ Automatic deduplication  
✅ Scheduled ingestion every 30 minutes  
✅ Database persistence  
✅ API endpoint for retrieval  
✅ Dashboard integration  
✅ Error handling and logging  
✅ Graceful fallback messages  

## Troubleshooting

### No news appearing in dashboard
1. Check if NewsAPI key is configured
2. Verify news ingestion job ran: check logs
3. Query database: `SELECT COUNT(*) FROM news_raw;`
4. Wait 30 minutes for next ingestion cycle

### API errors
1. Check NewsAPI key validity
2. Verify internet connection
3. Check API rate limits (free tier: 100 requests/day)
4. Review logs for specific error messages

### Database issues
1. Ensure database is running
2. Check connection string in config
3. Verify `news_raw` table exists
4. Check database permissions

## Next Steps

1. Configure NewsAPI key
2. Start the system
3. Wait for first news ingestion (up to 30 minutes)
4. Open dashboard and click on stocks to see real news
5. Monitor logs for ingestion status
