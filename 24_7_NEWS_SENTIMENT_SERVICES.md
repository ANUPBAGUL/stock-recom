# 24/7 News & Sentiment Services - Updated Scheduling

## Scheduler Configuration

### Market Data Ingestion (Market Hours Only)
- **Frequency**: Every 60 minutes
- **Hours**: 9:15 AM - 3:30 PM IST (Monday-Friday)
- **Service**: IngestionService
- **Function**: Fetches price data from NSE/BSE
- **Job ID**: `ingest_job`

### News Ingestion (24/7)
- **Frequency**: Every 30 minutes
- **Hours**: 24/7 (all day, every day)
- **Service**: NewsIngestionService
- **Function**: Fetches news articles from NewsAPI
- **Job ID**: `news_job`

### Sentiment Analysis & Signal Generation (24/7)
- **Frequency**: Every 30 minutes
- **Hours**: 24/7 (all day, every day)
- **Service**: NewsSentimentService
- **Function**: Analyzes sentiment and generates news signals
- **Job ID**: `signal_job`

---

## Data Flow

### During Market Hours (9:15 AM - 3:30 PM IST)
```
Every 60 minutes:
├─ Market Data Ingestion
│  ├─ Fetch prices from NSE/BSE
│  ├─ Store in prices_raw
│  └─ Generate signals (breakout, momentum, volume)
│
Every 30 minutes:
├─ News Ingestion (24/7)
│  ├─ Fetch news articles
│  └─ Store in news_raw
│
└─ Sentiment Analysis (24/7)
   ├─ Analyze sentiment
   ├─ Generate news signals
   └─ Store in news_sentiment
```

### Outside Market Hours (3:30 PM - 9:15 AM IST)
```
Every 30 minutes:
├─ News Ingestion (24/7)
│  ├─ Fetch news articles
│  └─ Store in news_raw
│
└─ Sentiment Analysis (24/7)
   ├─ Analyze sentiment
   ├─ Generate news signals
   └─ Store in news_sentiment
```

---

## Benefits of 24/7 News & Sentiment

1. **Continuous Market Monitoring**
   - News doesn't stop after market close
   - Sentiment changes overnight
   - Prepare for next trading day

2. **Early Signal Detection**
   - Detect news-based opportunities before market opens
   - Identify risks overnight
   - React faster to global events

3. **Better Predictions**
   - Combine overnight news with market data
   - More comprehensive signal analysis
   - Improved decision making

4. **Risk Management**
   - Monitor news during non-trading hours
   - Adjust positions based on overnight developments
   - Prepare risk mitigation strategies

---

## Scheduler Jobs

### Job 1: Market Data Ingestion
```python
app_state.scheduler.add_job(
    ingest_job,
    'interval',
    minutes=60,
    id='ingest_job'
)
```
- Runs every 60 minutes
- Only executes during market hours (9:15 AM - 3:30 PM IST)
- Fetches price data from NSE/BSE

### Job 2: News Ingestion
```python
app_state.scheduler.add_job(
    news_ingest_job,
    'interval',
    minutes=30,
    id='news_job'
)
```
- Runs every 30 minutes
- Runs 24/7 (no time restrictions)
- Fetches news articles from NewsAPI

### Job 3: Sentiment Analysis
```python
app_state.scheduler.add_job(
    signal_generation_job,
    'interval',
    minutes=30,
    id='signal_job'
)
```
- Runs every 30 minutes
- Runs 24/7 (no time restrictions)
- Analyzes sentiment and generates signals

---

## Execution Timeline

### Example: Friday 3:00 PM IST
```
3:00 PM - Market Data Ingestion (last one for the day)
3:00 PM - News Ingestion
3:00 PM - Sentiment Analysis

3:30 PM - News Ingestion
3:30 PM - Sentiment Analysis

4:00 PM - News Ingestion
4:00 PM - Sentiment Analysis

... continues every 30 minutes ...

9:00 AM (Next Day) - News Ingestion
9:00 AM - Sentiment Analysis

9:15 AM - Market Data Ingestion (first one for the day)
9:15 AM - News Ingestion
9:15 AM - Sentiment Analysis

9:30 AM - News Ingestion
9:30 AM - Sentiment Analysis

10:00 AM - Market Data Ingestion
10:00 AM - News Ingestion
10:00 AM - Sentiment Analysis
```

---

## Database Updates

### Continuous (24/7)
- `news_raw` - New articles added every 30 minutes
- `news_sentiment` - Sentiment aggregates updated every 30 minutes
- `news_signal` - News signals generated every 30 minutes

### Market Hours Only
- `prices_raw` - Price data added every 60 minutes
- `signals` - Breakout/momentum/volume signals every 60 minutes
- `predictions` - Predictions generated every 60 minutes

---

## API Endpoints for News & Sentiment

### Get Latest News
```bash
GET /api/news/all
GET /api/news/recent
GET /api/news/symbol/{symbol}
```

### Get Sentiment Analysis
```bash
GET /api/news/sentiment/{symbol}
```

### Get News Signals
```bash
GET /api/news/signals/latest
```

### Get News Statistics
```bash
GET /api/news/stats
```

---

## Monitoring 24/7 Operations

### Check News Ingestion
```bash
curl http://127.0.0.1:8000/metrics/data-pipeline
```

### Check Sentiment Signals
```bash
curl http://127.0.0.1:8000/metrics/signals
```

### Check System Status
```bash
curl http://127.0.0.1:8000/status
```

---

## Configuration

### News Ingestion Config
- File: `config/news_sentiment.yaml`
- Fetches articles from NewsAPI
- Matches to Indian stocks
- Stores in database

### Sentiment Analysis Config
- File: `config/news_sentiment.yaml`
- Analyzes sentiment using ML models
- Calculates impact scores
- Generates trading signals

---

## Performance Impact

### CPU Usage
- Market ingestion: Spikes every 60 minutes (market hours)
- News ingestion: Steady every 30 minutes (24/7)
- Sentiment analysis: Steady every 30 minutes (24/7)

### Memory Usage
- Baseline: ~500MB
- Peak: ~600MB (during ingestion)

### Database Growth
- News articles: ~40-50 per day per stock
- Sentiment records: ~48 per day per stock (every 30 min)
- News signals: ~48 per day per stock (every 30 min)

---

## Benefits Summary

| Aspect | Before | After |
|--------|--------|-------|
| News Processing | Market hours only | 24/7 |
| Sentiment Analysis | Market hours only | 24/7 |
| Signal Generation | Market hours only | 24/7 |
| Overnight Monitoring | No | Yes |
| Early Detection | No | Yes |
| Risk Awareness | Limited | Comprehensive |

---

## Next Steps

1. Server is running with 24/7 news & sentiment services
2. News ingestion runs every 30 minutes (24/7)
3. Sentiment analysis runs every 30 minutes (24/7)
4. Market data ingestion runs every 60 minutes (market hours only)
5. Monitor `/api/news/sentiment/{symbol}` for overnight sentiment changes
6. Check `/api/news/signals/latest` for news-based signals

---

**Status**: ✓ 24/7 News & Sentiment Services Enabled
**Market Data**: Market hours only (9:15 AM - 3:30 PM IST)
**News & Sentiment**: 24/7 (every 30 minutes)
