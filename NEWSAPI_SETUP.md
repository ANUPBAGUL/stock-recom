# NewsAPI Configuration

To enable real news data collection, add your NewsAPI key to the configuration:

## Setup Steps:

1. Get a free API key from https://newsapi.org/
2. Add to your environment or config file:

```python
# In common/config.py or environment variables
NEWSAPI_KEY = "your_api_key_here"
```

3. Update config dictionary:

```python
config = {
    'newsapi': {
        'api_key': os.getenv('NEWSAPI_KEY', ''),
        'base_url': 'https://newsapi.org/v2',
        'timeout': 10
    }
}
```

## How it works:

- News ingestion runs every 30 minutes
- Fetches articles for Indian stocks (RELIANCE, TCS, INFY, etc.)
- Stores articles in `news_raw` table
- Dashboard displays real news data from database
- News Sentiment Service analyzes sentiment and generates signals

## Testing:

1. Start the API: `python main.py`
2. Check news ingestion logs
3. Query database: `SELECT * FROM news_raw WHERE symbol = 'RELIANCE';`
4. Open dashboard to see real news articles
