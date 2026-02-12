# News Modal Implementation - Sprint 10 Enhancement

## Overview
Implemented clickable news modal feature in the News Sentiment Indian Market Dashboard that displays associated news articles when a stock row is clicked.

## Changes Made

### 1. Database Models (`models.py`)
Added two new database models to support news sentiment tracking:

**NewsSentiment Table:**
- Stores aggregated sentiment analysis for stocks
- Fields: symbol, period_start, period_end, total_articles, positive_count, negative_count, neutral_count, avg_sentiment, sentiment_trend, avg_impact

**NewsSignal Table:**
- Stores trading signals based on news sentiment
- Fields: symbol, direction, strength, news_count, avg_sentiment, positive_count, negative_count, neutral_count, avg_impact, sentiment_trend, reason, detected_at

### 2. Repository Updates (`services/news_sentiment_repository.py`)
- Fixed model imports to use correct class names from `models.py`
- Added `get_news_for_stock()` method to fetch recent news articles for a stock
- Updated `get_recent_news()` to include sentiment field and ISO format timestamps
- All methods properly handle database queries and error cases

### 3. API Endpoint
Existing endpoint already available:
- **GET `/api/news/symbol/{symbol}`** - Returns news articles for a specific stock with:
  - Title, description, URL
  - Source (Reuters, Bloomberg, CNBC, WSJ, FT, etc.)
  - Published date (ISO format)
  - Sentiment score (-1.0 to 1.0)

### 4. Dashboard Enhancement (`dashboards/news_sentiment_indian_market_dashboard.html`)

**Interactive Features:**
- All table rows are now clickable (cursor changes to pointer on hover)
- Clicking a row opens a modal displaying news for that stock
- Modal shows up to 50 recent news articles

**Modal Display:**
- Stock symbol in header
- News articles displayed with:
  - **Title** - Article headline
  - **Source** - News source (highlighted in orange badge)
  - **Published Date** - Full date and time
  - **Sentiment Badge** - Color-coded (Green=Positive, Red=Negative, Gray=Neutral)
  - **Description** - Article summary
  - **Read Full Article Link** - Direct link to source

**Styling:**
- Dark theme matching dashboard
- Responsive modal with scrollable content
- Color-coded sentiment indicators
- Hover effects for better UX
- Close button and click-outside-to-close functionality

## Data Flow

```
User clicks stock row in dashboard
    ↓
showNewsModal(symbol) function triggered
    ↓
Fetch from /api/news/symbol/{symbol}
    ↓
API queries NewsRaw table
    ↓
Returns articles with source, date, sentiment
    ↓
Modal renders articles with formatting
    ↓
User can read articles and click links
```

## Database Schema

### NewsRaw Table (Existing)
```
id (PK)
symbol (String)
title (String)
description (String)
url (String)
published_at (DateTime)
source (String)
sentiment (Float)
created_at (DateTime)
```

### NewsSentiment Table (New)
```
id (PK)
symbol (String)
period_start (DateTime)
period_end (DateTime)
total_articles (Integer)
positive_count (Integer)
negative_count (Integer)
neutral_count (Integer)
avg_sentiment (Float)
sentiment_trend (String)
avg_impact (Float)
created_at (DateTime)
```

### NewsSignal Table (New)
```
id (PK)
symbol (String)
direction (String)
strength (Float)
news_count (Integer)
avg_sentiment (Float)
positive_count (Integer)
negative_count (Integer)
neutral_count (Integer)
avg_impact (Float)
sentiment_trend (String)
reason (String)
detected_at (DateTime)
created_at (DateTime)
```

## Testing

To test the feature:

1. Start the API server: `python main.py`
2. Open dashboard: `http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html`
3. Click on any stock row (e.g., RELIANCE, TCS, INFY)
4. Modal opens showing recent news articles
5. Verify:
   - News articles display correctly
   - Source, date, and sentiment are shown
   - Links are clickable
   - Modal closes on close button or outside click

## API Response Format

```json
{
  "symbol": "RELIANCE",
  "total": 5,
  "news": [
    {
      "id": 1,
      "title": "Reliance Industries Q3 Results Beat Expectations",
      "description": "Reliance Industries reported strong Q3 results...",
      "url": "https://example.com/article",
      "source": "Reuters",
      "sentiment": 0.75,
      "published_at": "2024-01-15T14:30:00"
    }
  ]
}
```

## Files Modified

1. **d:\Projects\stock_recommendationssssss\models.py**
   - Added NewsSentiment class
   - Added NewsSignal class

2. **d:\Projects\stock_recommendationssssss\services\news_sentiment_repository.py**
   - Fixed model imports
   - Added get_news_for_stock() method
   - Updated get_recent_news() method

3. **d:\Projects\stock_recommendationssssss\dashboards\news_sentiment_indian_market_dashboard.html**
   - Added modal HTML structure
   - Added CSS for modal styling
   - Added JavaScript for modal functionality
   - Made table rows clickable
   - Integrated with /api/news/symbol/{symbol} endpoint

## Notes

- The API endpoint `/api/news/symbol/{symbol}` was already implemented in `news_routes.py`
- Database models are now properly defined and can be migrated using Alembic
- The implementation is minimal and focused on the core requirement
- All sentiment values are normalized to -1.0 to 1.0 range
- Modal supports up to 50 articles per stock (configurable via limit parameter)
