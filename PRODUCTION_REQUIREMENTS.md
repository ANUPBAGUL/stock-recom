# Production-Ready System Requirements

## What You Need to Provide

### 1. News Data Source
Choose ONE:

**Option A: NewsAPI (Recommended)**
- ✅ Get free API key from https://newsapi.org/
- ✅ Provides real news articles
- ✅ 100 requests/day free tier
- ✅ Covers all Indian stocks
- **Action:** Provide your NewsAPI key

**Option B: Custom News Feed**
- ✅ Your own news database/API
- ✅ Real-time news ingestion
- ✅ Custom stock coverage
- **Action:** Provide API endpoint and credentials

**Option C: Financial News APIs**
- ✅ Alpha Vantage News API
- ✅ Finnhub News API
- ✅ Polygon.io News API
- **Action:** Provide API key and preference

### 2. Sentiment Analysis Model
Choose ONE:

**Option A: Rule-Based (Current)**
- ✅ Keyword matching
- ✅ No external dependencies
- ✅ Fast processing
- ⚠️ Less accurate
- **Status:** Already implemented

**Option B: ML Model**
- ✅ Better accuracy
- ✅ Trained on financial news
- ⚠️ Requires model file
- **Action:** Provide trained model or training data

**Option C: Third-Party API**
- ✅ AWS Comprehend
- ✅ Google Cloud NLP
- ✅ Azure Text Analytics
- **Action:** Provide API credentials

### 3. Configuration
Provide:
- ✅ NewsAPI key (if using NewsAPI)
- ✅ Market hours (currently: 9:15 AM - 3:30 PM IST)
- ✅ Stock symbols to monitor
- ✅ Sentiment thresholds (currently: 0.3 / -0.3)
- ✅ Minimum articles for signal (currently: 3)

### 4. Database
Provide:
- ✅ PostgreSQL connection string
- ✅ Database name
- ✅ User credentials
- ✅ Ensure tables exist (news_raw, news_signal, news_sentiment)

### 5. Monitoring & Logging
Provide:
- ✅ Log file location
- ✅ Alert email (for errors)
- ✅ Monitoring dashboard URL
- ✅ Error notification method

## Setup Instructions

### Step 1: Choose News Source
```
NewsAPI (Recommended for production)
- Go to https://newsapi.org/
- Sign up for account
- Get API key
- Provide key to us
```

### Step 2: Configure System
```
Set environment variable:
export NEWSAPI_KEY="your_key_here"

Or update config file with:
newsapi:
  api_key: "your_key_here"
  base_url: "https://newsapi.org/v2"
  timeout: 10
```

### Step 3: Verify Database
```sql
-- Ensure tables exist
SELECT * FROM news_raw LIMIT 1;
SELECT * FROM news_signal LIMIT 1;
SELECT * FROM news_sentiment LIMIT 1;
```

### Step 4: Start System
```bash
python main.py
```

### Step 5: Monitor
```bash
# Check logs
tail -f logs/app.log

# Verify signals
curl http://localhost:8000/api/news/signals/latest

# Open dashboard
http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html
```

## Production Checklist

- [ ] NewsAPI key obtained
- [ ] Environment variable configured
- [ ] Database connection verified
- [ ] Tables created
- [ ] System started
- [ ] News ingestion running (check logs)
- [ ] Signals generating (check database)
- [ ] Dashboard displaying signals
- [ ] Monitoring configured
- [ ] Error alerts configured

## What We'll Do

Once you provide the above:

1. ✅ Remove sample data fallback
2. ✅ Configure production API key
3. ✅ Set up monitoring
4. ✅ Configure alerts
5. ✅ Optimize performance
6. ✅ Add data validation
7. ✅ Set up backup strategy
8. ✅ Document deployment

## Timeline

- **Day 1:** You provide NewsAPI key
- **Day 2:** System configured and tested
- **Day 3:** Production deployment
- **Day 4+:** Monitoring and optimization

## Questions?

What news source would you like to use?
- NewsAPI (recommended)
- Custom API
- Other financial news provider

Please provide:
1. Your choice of news source
2. API key or credentials
3. Any specific configuration preferences
