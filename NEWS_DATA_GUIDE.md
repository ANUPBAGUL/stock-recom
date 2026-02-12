# News Data - Complete Guide

## What News Data is Stored?

The system collects and stores news from news services in the `news_raw` table with the following information:

### News Data Structure

```json
{
  "id": 1,
  "symbol": "RELIANCE",
  "title": "Reliance Industries Q3 earnings beat expectations",
  "description": "Reliance Industries reported strong Q3 earnings with revenue growth of 12% YoY.",
  "url": "https://example.com/news/1",
  "source": "Reuters",
  "sentiment": 0.8,
  "published_at": "2024-01-15T10:30:00",
  "created_at": "2024-01-15T10:35:00"
}
```

### Fields

- **id**: Unique news identifier
- **symbol**: Stock symbol (e.g., RELIANCE, TCS, INFY)
- **title**: News headline
- **description**: Full news description
- **url**: Link to original news article
- **source**: News source (Reuters, Bloomberg, etc.)
- **sentiment**: Sentiment score (-1.0 to 1.0)
  - > 0.5: Positive
  - < -0.5: Negative
  - -0.5 to 0.5: Neutral
- **published_at**: When news was published
- **created_at**: When news was stored in database

---

## How to Access News Data

### Option 1: News Dashboard (Visual)

**URL**: `http://localhost:8000/dashboards/news_dashboard.html`

Features:
- View all collected news
- Filter by symbol
- Filter by sentiment (Positive/Negative/Neutral)
- See statistics (Total news, Symbols, Sources)
- Click "Read More" to view original article

### Option 2: API Endpoints

#### Get All News
```bash
curl http://localhost:8000/api/news/all?limit=100
```

Response:
```json
{
  "total": 5,
  "news": [
    {
      "id": 1,
      "symbol": "RELIANCE",
      "title": "...",
      "description": "...",
      "url": "...",
      "source": "Reuters",
      "sentiment": 0.8,
      "published_at": "2024-01-15T10:30:00"
    }
  ]
}
```

#### Get News for Specific Symbol
```bash
curl http://localhost:8000/api/news/symbol/RELIANCE?limit=50
```

#### Get Recent News (Last 24 hours)
```bash
curl http://localhost:8000/api/news/recent?hours=24&limit=100
```

#### Get Sentiment Analysis for Symbol
```bash
curl http://localhost:8000/api/news/sentiment/RELIANCE
```

Response:
```json
{
  "symbol": "RELIANCE",
  "total": 5,
  "average_sentiment": 0.65,
  "positive": 3,
  "negative": 1,
  "neutral": 1
}
```

#### Get All News Sources
```bash
curl http://localhost:8000/api/news/sources
```

#### Get News Statistics
```bash
curl http://localhost:8000/api/news/stats
```

Response:
```json
{
  "total_news": 100,
  "unique_symbols": 10,
  "unique_sources": 5,
  "latest_news_date": "2024-01-15T10:30:00"
}
```

### Option 3: Database Query

#### Connect to Database
```bash
psql -U user -d stock_predictions -h localhost
```

#### Get All News
```sql
SELECT * FROM news_raw ORDER BY published_at DESC LIMIT 20;
```

#### Get News for Specific Symbol
```sql
SELECT * FROM news_raw 
WHERE symbol = 'RELIANCE' 
ORDER BY published_at DESC 
LIMIT 10;
```

#### Get News by Sentiment
```sql
SELECT * FROM news_raw 
WHERE sentiment > 0.5 
ORDER BY published_at DESC;
```

#### Get News Statistics
```sql
SELECT 
  symbol,
  COUNT(*) as total_news,
  AVG(sentiment) as avg_sentiment,
  COUNT(CASE WHEN sentiment > 0.5 THEN 1 END) as positive,
  COUNT(CASE WHEN sentiment < -0.5 THEN 1 END) as negative
FROM news_raw
GROUP BY symbol
ORDER BY total_news DESC;
```

#### Get News by Source
```sql
SELECT source, COUNT(*) as count 
FROM news_raw 
GROUP BY source 
ORDER BY count DESC;
```

### Option 4: Python Script

#### Query News from Database
```bash
python query_news.py
```

This script displays:
- All news items with details
- News grouped by symbol
- Summary statistics

---

## News Dashboard Features

### Dashboard URL
```
http://localhost:8000/dashboards/news_dashboard.html
```

### Features

1. **Statistics Panel**
   - Total news items
   - Number of unique symbols
   - Number of news sources
   - Latest news date

2. **Filters**
   - Filter by symbol (dropdown)
   - Filter by sentiment (Positive/Negative/Neutral)
   - Refresh button

3. **News Display**
   - Symbol badge
   - News source
   - Sentiment indicator with percentage
   - News title
   - News description
   - Publication date
   - Link to original article

4. **Color Coding**
   - Green: Positive sentiment
   - Red: Negative sentiment
   - Yellow: Neutral sentiment

---

## Sample News Data

The system includes sample news for:
- RELIANCE: Earnings beat expectations (Positive)
- TCS: Major IT contract win (Positive)
- INFY: Slower growth reported (Negative)
- HDFC: New digital platform launch (Positive)
- WIPRO: Strategic partnership (Positive)

---

## News Sources

Common news sources collected:
- Reuters
- Bloomberg
- Economic Times
- Mint
- Business Standard
- And others

---

## Sentiment Analysis

### Sentiment Scores
- **1.0**: Extremely positive
- **0.5 to 1.0**: Positive
- **-0.5 to 0.5**: Neutral
- **-1.0 to -0.5**: Negative
- **-1.0**: Extremely negative

### Use Cases
- Identify positive/negative news for stocks
- Calculate average sentiment per symbol
- Track sentiment trends over time
- Correlate news sentiment with price movements

---

## API Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/news/all` | GET | Get all news |
| `/api/news/symbol/{symbol}` | GET | Get news for symbol |
| `/api/news/recent` | GET | Get recent news |
| `/api/news/sentiment/{symbol}` | GET | Get sentiment analysis |
| `/api/news/sources` | GET | Get all sources |
| `/api/news/stats` | GET | Get statistics |

---

## Files Created

1. **dashboards/news_dashboard.html** (News dashboard)
2. **news_routes.py** (API endpoints)
3. **query_news.py** (Database query script)
4. **NEWS_DATA_GUIDE.md** (This file)

---

## Quick Start

### Step 1: View News Dashboard
```
http://localhost:8000/dashboards/news_dashboard.html
```

### Step 2: Filter News
- Select symbol from dropdown
- Select sentiment filter
- Click Refresh

### Step 3: View Details
- Click "Read More" to view original article
- See sentiment score and source

### Step 4: Use API
```bash
# Get all news
curl http://localhost:8000/api/news/all

# Get news for RELIANCE
curl http://localhost:8000/api/news/symbol/RELIANCE

# Get sentiment analysis
curl http://localhost:8000/api/news/sentiment/RELIANCE
```

---

## Database Schema

### news_raw Table

```sql
CREATE TABLE news_raw (
  id INTEGER PRIMARY KEY,
  symbol VARCHAR(10) NOT NULL,
  title VARCHAR(500) NOT NULL,
  description VARCHAR(2000),
  url VARCHAR(500),
  published_at TIMESTAMP NOT NULL,
  source VARCHAR(100),
  sentiment FLOAT,
  idempotency_key VARCHAR(255) UNIQUE,
  created_at TIMESTAMP DEFAULT NOW()
);
```

---

## Integration with Predictions

News data is used for:
1. **Sentiment Analysis**: Incorporate news sentiment into predictions
2. **Signal Confirmation**: Validate technical signals with news
3. **Risk Assessment**: Identify risks from negative news
4. **Opportunity Detection**: Find opportunities from positive news

---

## Next Steps

1. Open news dashboard
2. View collected news
3. Filter by symbol or sentiment
4. Use API endpoints for custom analysis
5. Query database for detailed reports

---

**Open now**: `http://localhost:8000/dashboards/news_dashboard.html`
