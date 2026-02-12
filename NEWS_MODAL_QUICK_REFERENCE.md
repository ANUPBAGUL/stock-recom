# News Modal Feature - Quick Reference

## How to Use

### For End Users
1. Open the dashboard: `http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html`
2. Locate the "Recent Signals" table
3. Click on any stock row (e.g., RELIANCE, TCS, INFY, etc.)
4. A modal window opens showing recent news articles for that stock
5. Each article displays:
   - **Title** - Article headline
   - **Source** - News source (Reuters, Bloomberg, CNBC, WSJ, FT, etc.)
   - **Date** - Publication date and time
   - **Sentiment** - Color-coded badge (Green=Positive, Red=Negative, Gray=Neutral)
   - **Description** - Article summary
   - **Link** - Click to read full article
6. Close the modal by:
   - Clicking the X button
   - Clicking outside the modal
   - Pressing Escape (if implemented)

### For Developers

#### API Endpoint
```
GET /api/news/symbol/{symbol}?limit=50
```

**Response:**
```json
{
  "symbol": "RELIANCE",
  "total": 5,
  "news": [
    {
      "id": 1,
      "title": "Article Title",
      "description": "Article summary...",
      "url": "https://example.com",
      "source": "Reuters",
      "sentiment": 0.75,
      "published_at": "2024-01-15T14:30:00"
    }
  ]
}
```

#### Database Tables

**NewsRaw** - Raw news articles
```sql
SELECT * FROM news_raw WHERE symbol = 'RELIANCE' ORDER BY published_at DESC;
```

**NewsSentiment** - Aggregated sentiment analysis
```sql
SELECT * FROM news_sentiment WHERE symbol = 'RELIANCE' ORDER BY created_at DESC;
```

**NewsSignal** - Trading signals based on news
```sql
SELECT * FROM news_signal WHERE symbol = 'RELIANCE' ORDER BY detected_at DESC;
```

#### Repository Methods

```python
from services.news_sentiment_repository import NewsRepository

# Get news for a stock
news = repo.get_news_for_stock('RELIANCE', limit=50)

# Get recent news (last 7 days)
recent = repo.get_recent_news('RELIANCE', days=7)

# Get latest sentiment
sentiment = repo.get_latest_sentiment('RELIANCE')
```

## Implementation Details

### Frontend (Dashboard)
- **File:** `dashboards/news_sentiment_indian_market_dashboard.html`
- **Technology:** HTML5, CSS3, JavaScript (Vanilla)
- **Features:**
  - Clickable table rows
  - Modal popup
  - Async API calls
  - Error handling
  - Responsive design

### Backend (API)
- **File:** `news_routes.py`
- **Endpoint:** `/api/news/symbol/{symbol}`
- **Method:** GET
- **Parameters:** symbol (required), limit (optional, default=50)
- **Returns:** JSON with news articles

### Database
- **Models:** `models.py`
- **Tables:** 
  - `news_raw` (existing)
  - `news_sentiment` (new)
  - `news_signal` (new)

### Repository
- **File:** `services/news_sentiment_repository.py`
- **Methods:**
  - `get_news_for_stock()` - Fetch news for a stock
  - `get_recent_news()` - Fetch news from last N days
  - `get_latest_sentiment()` - Get latest sentiment analysis
  - `insert_sentiment()` - Store sentiment analysis
  - `insert_news_signal()` - Store trading signal

## Sentiment Interpretation

| Sentiment Score | Badge Color | Interpretation |
|---|---|---|
| > 0.5 | Green | Positive |
| -0.5 to 0.5 | Gray | Neutral |
| < -0.5 | Red | Negative |

## Troubleshooting

### Modal doesn't open
- Check browser console for errors
- Verify API endpoint is accessible: `http://localhost:8000/api/news/symbol/RELIANCE`
- Ensure database has news data for the stock

### No news articles shown
- Check if news data exists in `news_raw` table
- Verify stock symbol is correct (case-sensitive in some cases)
- Check API response in browser Network tab

### Styling issues
- Clear browser cache (Ctrl+Shift+Delete)
- Check if CSS is loading correctly
- Verify no conflicting CSS from other sources

## Performance Notes

- Modal fetches up to 50 articles per request
- Articles are sorted by published date (newest first)
- API response time typically < 100ms
- Modal renders smoothly with CSS transitions

## Future Enhancements

- Add pagination for large article lists
- Add filtering by date range
- Add search functionality
- Add sentiment trend chart
- Add article categorization
- Add export to CSV/PDF
- Add real-time updates via WebSocket
