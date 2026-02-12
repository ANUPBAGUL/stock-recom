# Database Verification - News Sentiment Indian Market Dashboard

## Database Configuration

**Database Type:** SQLite  
**Database File:** `stock_predictions.db`  
**Location:** Project root directory  
**Configuration Source:** `.env` file

### Configuration Details

```
DATABASE_URL=sqlite:///./stock_predictions.db
```

### Database Connection

- **Type:** SQLite (file-based)
- **File Path:** `./stock_predictions.db`
- **Fallback:** PostgreSQL (if DATABASE_URL env var is set)
- **Default:** SQLite (development)

## Dashboard Configuration

**Dashboard File:** `news_sentiment_indian_market_dashboard.html`  
**Location:** `/dashboards/`  
**Data Source:** API endpoints

### Dashboard Data Sources

1. **Primary:** `/api/news/signals/latest?limit=10`
   - Fetches latest signals from database
   - Falls back to test endpoint if no data

2. **Fallback:** `/api/news/signals/test`
   - Test data endpoint
   - Used when database is empty

3. **News Details:** `/api/news/symbol/{symbol}?limit=50`
   - Fetches news articles for specific stock
   - Displays sentiment analysis

## Database Tables Used

The dashboard queries these tables:
- `news_signal` - Trading signals based on news sentiment
- `news_raw` - Raw news articles
- `news_sentiment` - Aggregated sentiment analysis

## Timezone Configuration

**Timezone:** IST (Indian Standard Time)  
**UTC Offset:** UTC+5:30  
**Market Hours:** 9:15 AM - 3:30 PM IST  
**Configuration:** `common/timezone.py`

## Verification Summary

✅ **Database Type:** SQLite  
✅ **File:** stock_predictions.db  
✅ **Location:** Project root  
✅ **Timezone:** IST (UTC+5:30)  
✅ **Dashboard:** news_sentiment_indian_market_dashboard.html  
✅ **Data Source:** API endpoints  
✅ **Fallback:** Test data endpoint  

## How It Works

1. Dashboard loads signals from `/api/news/signals/latest`
2. If database is empty, falls back to `/api/news/signals/test`
3. User clicks on a signal row to view associated news
4. News is fetched from `/api/news/symbol/{symbol}`
5. All timestamps are in IST timezone
6. Market hours: 9:15 AM - 3:30 PM IST

## Status

✅ **Database:** SQLite (stock_predictions.db)  
✅ **Timezone:** IST  
✅ **Dashboard:** Configured and ready  
✅ **API Endpoints:** Configured  
