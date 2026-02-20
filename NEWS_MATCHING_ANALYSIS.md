# News Sentiment & Impact Service - Stock Matching Logic Analysis

## Overview
The News Sentiment & Impact Service matches stocks with their news through a multi-stage pipeline. Here's how it works:

---

## 1. NEWS INGESTION STAGE
**File:** `services/ingestion/news_service.py` + `services/ingestion/sources/newsapi_adapter.py`

### Stock-to-News Mapping
```
Symbol (e.g., 'RELIANCE') 
    ↓
Company Name Mapping (e.g., 'Reliance Industries')
    ↓
NewsAPI Query (search for company name)
    ↓
Articles fetched with symbol tagged
```

### Company Name Mapping
Located in `newsapi_adapter.py`:
```python
company_names = {
    'RELIANCE': 'Reliance Industries',
    'TCS': 'Tata Consultancy Services',
    'INFY': 'Infosys',
    'WIPRO': 'Wipro',
    'HDFC': 'HDFC Bank',
    'ICICI': 'ICICI Bank',
    'AXIS': 'Axis Bank',
    'MARUTI': 'Maruti Suzuki',
    'BAJAJ-AUTO': 'Bajaj Auto',
    'LT': 'Larsen & Toubro'
}
```

### Ingestion Flow
1. `ingest_all_symbols()` iterates through stock symbols
2. For each symbol, `ingest_news(symbol, days=7)` is called
3. `NewsAPIAdapter.fetch_news()` queries NewsAPI with company name
4. Articles are stored in `news_raw` table with `symbol` field
5. Duplicate check: prevents re-ingesting same article for same symbol

**Current Status:** 308 articles in `news_raw` table

---

## 2. SENTIMENT ANALYSIS STAGE
**File:** `services/news_sentiment_service.py`

### Sentiment Extraction
```python
def analyze_news(self, symbol: str, days: int = 7):
    # Step 1: Fetch recent news for symbol
    news_items = self.repo.get_recent_news(symbol, days=days)
    
    # Step 2: Extract sentiment from each article
    sentiments = [self.sentiment_extractor.extract(item) for item in news_items]
    
    # Step 3: Score impact of each article
    for i, item in enumerate(news_items):
        impact = self.impact_scorer.score(item, sentiments[i])
        news_items[i]['impact_score'] = impact
    
    # Step 4: Aggregate metrics
    positive = count articles with positive sentiment
    negative = count articles with negative sentiment
    neutral = count articles with neutral sentiment
    avg_sentiment = average of all sentiment scores
    avg_impact = average of all impact scores
    
    # Step 5: Create NewsSentiment object and persist
```

### Repository Query
**File:** `services/news_sentiment_repository.py`
```python
def get_recent_news(self, symbol: str, days: int = 7):
    articles = db.query(NewsRaw).filter(
        NewsRaw.symbol == symbol,  # ← STOCK MATCHING HERE
        NewsRaw.published_at >= cutoff_date
    ).order_by(NewsRaw.published_at.desc()).all()
```

**Current Status:** 8 sentiment records in `news_sentiment` table

---

## 3. SIGNAL GENERATION STAGE
**File:** `services/news_sentiment_service.py`

### Signal Generation Logic
```python
def generate_signal(self, symbol: str, sentiment: NewsSentiment):
    # Get latest sentiment for symbol
    sentiment = self.repo.get_latest_sentiment(symbol)
    
    # Determine direction based on avg_sentiment
    if sentiment.avg_sentiment > 0.3:
        direction = 'BUY'
    elif sentiment.avg_sentiment < -0.3:
        direction = 'SELL'
    else:
        direction = 'HOLD'
    
    # Calculate strength (0-1)
    strength = sentiment_score (0.5) + article_score (0.3) + impact_score (0.2)
    
    # Create NewsSignal with symbol and persist
```

**Current Status:** 8 signals in `news_signal` table

---

## 4. IMPACT SCORING LOGIC
**File:** `services/news_sentiment_extractors_impact.py`

### Impact Score Components (Total: 0-1)
```
Impact Score = Sentiment Strength (0-0.4) 
             + Source Credibility (0-0.3)
             + Recency (0-0.2)
             + Relevance (0-0.1)
```

#### Sentiment Strength (0-0.4)
- Based on absolute value of sentiment score
- Formula: `abs(sentiment['score']) * 0.4`

#### Source Credibility (0-0.3)
- Credible sources: reuters, bloomberg, cnbc, wsj, ft
- Credible source: 0.3 points
- Other sources: 0.1 points

#### Recency (0-0.2)
- Newer articles score higher
- Formula: `max(0.2 - (age_hours / 24 * 0.2), 0)`
- 24-hour-old article: ~0.0 points
- Fresh article: 0.2 points

#### Relevance (0-0.1)
- Checks if symbol appears in title or description
- Symbol in text: 0.1 points
- Symbol not in text: 0.05 points

---

## 5. STOCK MATCHING VERIFICATION

### How Stocks Are Matched to News

| Stage | Matching Method | Key Field |
|-------|-----------------|-----------|
| **Ingestion** | Company name → NewsAPI query | `symbol` parameter |
| **Storage** | Tagged with symbol in DB | `news_raw.symbol` |
| **Retrieval** | SQL filter by symbol | `WHERE symbol = ?` |
| **Analysis** | Aggregated by symbol | `NewsSentiment.symbol` |
| **Signals** | Generated per symbol | `NewsSignal.symbol` |

### Potential Issues Identified

#### 1. **Company Name Mapping Limitations**
- Only 10 stocks mapped
- If symbol not in mapping, uses symbol as query (may not work)
- Example: 'SBIN' not in mapping, would search for 'SBIN' instead of 'State Bank of India'

#### 2. **Relevance Scoring Issue**
```python
# Current logic
symbol = article.get('symbol', '').lower()
relevance_score = 0.1 if symbol in text else 0.05
```
- Problem: `article.get('symbol')` is the stock symbol (e.g., 'RELIANCE')
- But article text contains company name (e.g., 'Reliance Industries')
- Symbol 'RELIANCE' unlikely to appear in article text
- **Result:** Most articles get 0.05 relevance instead of 0.1

#### 3. **Sentiment Extraction Not Shown**
- `SentimentExtractor.extract()` implementation not visible
- Unknown how sentiment is actually calculated
- Could be rule-based or ML model

#### 4. **No Cross-Symbol Filtering**
- If NewsAPI returns articles about multiple companies
- All articles tagged with queried symbol
- No verification that article actually mentions the target stock

---

## 6. DATA FLOW DIAGRAM

```
Stock Symbol (e.g., 'RELIANCE')
    ↓
NewsAPI Adapter
    ├─ Map to company name: 'Reliance Industries'
    ├─ Query NewsAPI with company name
    └─ Fetch articles (up to 50)
    ↓
News Ingestion Service
    ├─ Check for duplicates
    ├─ Tag each article with symbol
    └─ Store in news_raw table
    ↓
News Sentiment Service
    ├─ Query: SELECT * FROM news_raw WHERE symbol = 'RELIANCE'
    ├─ Extract sentiment from each article
    ├─ Score impact (credibility, recency, relevance, sentiment)
    └─ Aggregate into NewsSentiment record
    ↓
Signal Generation
    ├─ Get latest sentiment for symbol
    ├─ Determine direction (BUY/SELL/HOLD)
    ├─ Calculate strength
    └─ Create NewsSignal record
    ↓
Database
    ├─ news_raw: 308 rows (raw articles)
    ├─ news_sentiment: 8 rows (aggregated sentiment)
    └─ news_signal: 8 rows (trading signals)
```

---

## 7. CURRENT DATABASE STATE

### news_raw (308 rows)
- Contains raw articles fetched from NewsAPI
- Each row has: symbol, title, description, url, source, published_at

### news_sentiment (8 rows)
- Aggregated sentiment analysis per symbol
- Fields: symbol, period_start, period_end, total_articles, positive_count, negative_count, neutral_count, avg_sentiment, sentiment_trend, avg_impact

### news_signal (8 rows)
- Trading signals generated from sentiment
- Fields: symbol, direction, strength, news_count, avg_sentiment, reason, detected_at

---

## 8. RECOMMENDATIONS

### Fix Relevance Scoring
```python
# Current (WRONG)
symbol = article.get('symbol', '').lower()
relevance_score = 0.1 if symbol in text else 0.05

# Should be (CORRECT)
company_name = article.get('company_name', '').lower()  # Add company name to article
relevance_score = 0.1 if company_name in text else 0.05
```

### Expand Company Name Mapping
Add missing stocks:
```python
'SBIN': 'State Bank of India',
'BAJAJFINSV': 'Bajaj Finserv',
# ... etc
```

### Add Cross-Symbol Filtering
Verify article actually mentions target stock before tagging:
```python
def is_relevant_to_symbol(article_text, company_name):
    return company_name.lower() in article_text.lower()
```

### Expose Sentiment Extraction Logic
Document how `SentimentExtractor.extract()` works for transparency.

---

## Summary

**Stock matching works through:**
1. Symbol → Company name mapping
2. NewsAPI query with company name
3. Articles tagged with symbol in database
4. SQL filtering by symbol for analysis
5. Aggregation and signal generation per symbol

**Current matching is functional but has room for improvement in relevance scoring and cross-symbol filtering.**
