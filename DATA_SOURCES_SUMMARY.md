## Data Sources Summary

### 1. NEWS DATA
**Primary Source**: NewsAPI.org
- **API Key**: `NEWSAPI_KEY` (from .env)
- **Endpoint**: `https://newsapi.org/v2/everything`
- **Coverage**: Global news articles
- **Frequency**: Every 30 minutes (24/7)
- **Fallback**: Google News RSS (free, unlimited)

**What We Collect**:
- Article title, description, URL
- Publication date (published_at)
- Source name
- Company name mapping (RELIANCE → Reliance Industries)

**Stocks Covered**: 81 stocks (11 configured + 70 additional from RSS)

**Database Table**: `news_raw` (2,977 articles)

---

### 2. MARKET DATA (Price/OHLCV)
**Primary Source**: Zerodha Kite API
- **API Key**: `KITE_API_KEY` (from .env)
- **API Secret**: `KITE_API_SECRET` (from .env)
- **Coverage**: Indian stocks (NSE/BSE)
- **Frequency**: Every 60 minutes (market hours only: 9:15 AM - 3:30 PM IST)
- **Fallback**: Yahoo Finance

**What We Collect**:
- Open, High, Low, Close (OHLC)
- Volume
- Timestamp

**Stocks Covered**: 10 configured stocks
- RELIANCE, TCS, INFY, WIPRO, HDFC
- ICICIBANK, SBIN, MARUTI, BAJAJFINSV, LT

**Database Table**: `prices_raw` (currently empty - needs market hours)

---

### 3. SENTIMENT DATA
**Source**: Derived from news articles
- **Processing**: NewsSentimentService
- **Frequency**: Every 30 minutes (24/7)
- **Analysis**: 
  - Positive/Negative/Neutral classification
  - Sentiment score (-1 to +1)
  - Impact score (0 to 1)
  - Sentiment trend (rising/declining/stable)

**Database Table**: `news_sentiment` (511 records)

---

### 4. SIGNAL DATA
**Source**: Generated from market data
- **Breakout Signal**: From price breakouts
- **Momentum Signal**: From RSI, MACD, ADX
- **Volume Signal**: From volume anomalies
- **Frequency**: Every 60 minutes (market hours only)

**Database Table**: `signals` (currently empty - needs market data)

---

### 5. MARKET REGIME DATA
**Source**: Calculated from price data
- **Indicators**: SMA (20/50), ADX, ATR
- **Frequency**: Every 60 minutes (market hours only)
- **Classification**: UPTREND, DOWNTREND, SIDEWAYS

**Database Table**: `market_regime` (currently empty - needs market data)

---

## Data Source Priority & Fallback

### Market Data (Price)
```
1. Zerodha Kite API (Primary)
   ↓ (if fails)
2. Yahoo Finance (Fallback)
```

### News Data
```
1. NewsAPI.org (Primary)
   ↓ (if rate limited or fails)
2. Google News RSS (Fallback - free, unlimited)
```

---

## Configuration in .env

```
# News Sources
NEWSAPI_KEY=0e49113941814a5e9dc803e29cc36d6c
NEWS_API_KEY=0e49113941814a5e9dc803e29cc36d6c

# Market Data Sources
KITE_API_KEY=tp7bteect4nr04aa
KITE_API_SECRET=iy6t10otudqwerryrhtv7qb1u2kf5gsh

# Backup (not used for Indian market)
ALPHA_VANTAGE_API_KEY=3FJJU9XN9W52K03Y
POLYGON_API_KEY=your_api_key_here
FINNHUB_API_KEY=your_api_key_here

# Market Hours (IST)
MARKET_HOURS_IST_START=09:15
MARKET_HOURS_IST_END=15:30
```

---

## Data Collection Schedule

### 24/7 (Always Running)
- **News Ingestion**: Every 30 minutes
- **Sentiment Analysis**: Every 30 minutes
- **Signal Generation (from news)**: Every 30 minutes

### Market Hours Only (9:15 AM - 3:30 PM IST)
- **Market Data Ingestion**: Every 60 minutes
- **Market Regime Detection**: Every 60 minutes
- **Technical Signal Generation**: Every 60 minutes
- **Predictions**: Every 60 minutes

---

## Current Data Status

| Data Type | Source | Status | Records |
|-----------|--------|--------|---------|
| News | NewsAPI + Google News RSS | ✅ Active | 2,977 |
| Sentiment | Derived from news | ✅ Active | 511 |
| Market Data | Zerodha Kite | ⚠️ Inactive (market hours) | 0 |
| Signals | Derived from market data | ⚠️ Inactive | 0 |
| Market Regime | Derived from market data | ⚠️ Inactive | 0 |
| Predictions | Generated from signals | ⚠️ Inactive | 0 |

---

## How to Activate Market Data Collection

1. **During Market Hours** (9:15 AM - 3:30 PM IST):
   - System automatically fetches from Zerodha Kite
   - Populates `prices_raw` table
   - Generates market regime
   - Creates technical signals
   - Generates predictions

2. **After Market Close**:
   - System continues collecting news (24/7)
   - Sentiment analysis continues
   - Market data collection pauses

3. **Next Market Open**:
   - Cycle repeats

---

## Data Quality & Validation

**News Data**:
- ✅ 7-day filter applied (only last 7 days)
- ✅ Duplicate detection (by title + symbol)
- ✅ Automatic cleanup of old articles

**Market Data**:
- ✅ Idempotency keys prevent duplicates
- ✅ Circuit breaker for fault tolerance
- ✅ Rate limiting per source
- ✅ Batch optimization (1000x performance)

**Sentiment Data**:
- ✅ Multi-field matching (title, description, URL)
- ✅ Company name mapping
- ✅ Impact score calculation

---

## API Limits & Costs

| Source | Limit | Cost | Status |
|--------|-------|------|--------|
| NewsAPI | 500/month | Free tier | ⚠️ Exceeded |
| Google News RSS | Unlimited | Free | ✅ Active |
| Zerodha Kite | Unlimited | Free | ✅ Ready |
| Yahoo Finance | Unlimited | Free | ✅ Ready |

---

## Next Steps to Activate Full System

1. ✅ News collection: Already active (2,977 articles)
2. ✅ Sentiment analysis: Already active (511 records)
3. ⏳ Market data: Activate during market hours
4. ⏳ Signal generation: Automatic after market data
5. ⏳ Predictions: Automatic after signals
6. ⏳ Performance tracking: Automatic after predictions
