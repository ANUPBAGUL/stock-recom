NEWS SENTIMENT SERVICE - CODE LOCATIONS & REFERENCES
====================================================

STOCK MATCHING LOGIC - WHERE TO FIND IT
========================================

1. COMPANY NAME MAPPING
   File: services/ingestion/sources/newsapi_adapter.py
   Lines: ~30-40
   
   Code:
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
   
   query = company_names.get(symbol, symbol)
   ```
   
   Issue: Missing SBIN, BAJAJFINSV, ICICIBANK


2. NEWS INGESTION
   File: services/ingestion/news_service.py
   Method: ingest_news(symbol, days=7)
   
   Key logic:
   - Calls NewsAPIAdapter.fetch_news(symbol, days=days)
   - For each article, creates NewsRaw record with symbol
   - Checks for duplicates before inserting
   
   Database insert:
   ```python
   news_item = NewsRaw(
       symbol=symbol,  # <-- STOCK MATCHING HERE
       title=article['title'],
       description=article['description'],
       url=article['url'],
       source=article['source'],
       published_at=datetime.fromisoformat(article['published_at']),
       sentiment=None,
       created_at=datetime.utcnow()
   )
   self.db.add(news_item)
   ```


3. SENTIMENT ANALYSIS - STOCK RETRIEVAL
   File: services/news_sentiment_repository.py
   Method: get_recent_news(symbol, days=7)
   
   Key query:
   ```python
   articles = self.db.query(NewsRaw).filter(
       NewsRaw.symbol == symbol,  # <-- STOCK MATCHING HERE
       NewsRaw.published_at >= cutoff_date
   ).order_by(NewsRaw.published_at.desc()).all()
   ```


4. SENTIMENT ANALYSIS - MAIN LOGIC
   File: services/news_sentiment_service.py
   Method: analyze_news(symbol, days=7)
   
   Flow:
   a. Fetch recent news for symbol
   b. Extract sentiment from each article
   c. Score impact of each article
   d. Aggregate metrics
   e. Store in news_sentiment table
   
   Key code:
   ```python
   news_items = self.repo.get_recent_news(symbol, days=days)
   
   sentiments = []
   for item in news_items:
       sentiment = self.sentiment_extractor.extract(item)
       sentiments.append(sentiment)
   
   for i, item in enumerate(news_items[:len(sentiments)]):
       impact = self.impact_scorer.score(item, sentiments[i])
       news_items[i]['impact_score'] = impact
   
   # Aggregate
   positive = sum(1 for s in sentiments if s.get('type') == SentimentType.POSITIVE)
   negative = sum(1 for s in sentiments if s.get('type') == SentimentType.NEGATIVE)
   neutral = len(sentiments) - positive - negative
   
   avg_sentiment = sum(s.get('score', 0) for s in sentiments) / len(sentiments)
   avg_impact = sum(item.get('impact_score', 0.5) for item in news_items) / len(news_items)
   ```


5. IMPACT SCORING
   File: services/news_sentiment_extractors_impact.py
   Method: score(article, sentiment)
   
   Components:
   ```python
   # Sentiment strength (0-0.4)
   sentiment_strength = abs(sentiment['score']) * 0.4
   
   # Source credibility (0-0.3)
   source = article.get('source', '').lower()
   source_score = 0.3 if any(s in source for s in self.credible_sources) else 0.1
   
   # Recency (0-0.2)
   pub_time = article['published_at']
   if pub_time.tzinfo is None:
       pub_time = pub_time.replace(tzinfo=IST)
   age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
   recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
   
   # Relevance (0-0.1) - BUG HERE
   text = (article.get('title', '') + article.get('description', '')).lower()
   symbol = article.get('symbol', '').lower()
   relevance_score = 0.1 if symbol in text else 0.05
   
   return min(sum([sentiment_strength, source_score, recency_score, relevance_score]), 1.0)
   ```
   
   Issue: Symbol matching is fragile


6. SIGNAL GENERATION - STOCK RETRIEVAL
   File: services/news_sentiment_repository.py
   Method: get_latest_sentiment(symbol)
   
   Key query:
   ```python
   sentiment = self.db.query(NewsSentimentModel).filter(
       NewsSentimentModel.symbol == symbol  # <-- STOCK MATCHING HERE
   ).order_by(NewsSentimentModel.created_at.desc()).first()
   ```


7. SIGNAL GENERATION - MAIN LOGIC
   File: services/news_sentiment_service.py
   Method: generate_signal(symbol, sentiment=None)
   
   Flow:
   a. Get latest sentiment for symbol
   b. Determine direction (BUY/SELL/HOLD)
   c. Calculate strength
   d. Store in news_signal table
   
   Key code:
   ```python
   if sentiment is None:
       sentiment = self.repo.get_latest_sentiment(symbol)
   
   if sentiment.avg_sentiment > self.positive_threshold:
       direction = 'BUY'
   elif sentiment.avg_sentiment < self.negative_threshold:
       direction = 'SELL'
   else:
       direction = 'HOLD'
   
   strength = self._calculate_signal_strength(sentiment)
   
   signal = NewsSignal(
       symbol=symbol,  # <-- STOCK MATCHING HERE
       direction=direction,
       strength=strength,
       ...
   )
   ```


8. SCHEDULER INTEGRATION
   File: main.py
   Function: start_indian_market_ingestion()
   
   Scheduler jobs:
   ```python
   def ingest_job():
       ingestion_service.ingest_all_symbols(indian_stocks)
   
   def news_ingest_job():
       news_service.ingest_all_symbols(indian_stocks, days=7)
   
   def signal_generation_job():
       for symbol in indian_stocks:
           sentiment = sentiment_service.analyze_news(symbol)
           if sentiment:
               sentiment_service.generate_signal(symbol, sentiment)
   
   scheduler.add_job(ingest_job, 'interval', minutes=5)
   scheduler.add_job(news_ingest_job, 'interval', minutes=5)
   scheduler.add_job(signal_generation_job, 'interval', minutes=5)
   ```


DATABASE SCHEMA
===============

news_raw table:
  - id (INTEGER PRIMARY KEY)
  - symbol (TEXT) - Stock symbol
  - title (TEXT)
  - description (TEXT)
  - url (TEXT)
  - source (TEXT)
  - published_at (DATETIME)
  - sentiment (TEXT)
  - created_at (DATETIME)

news_sentiment table:
  - id (INTEGER PRIMARY KEY)
  - symbol (TEXT) - Stock symbol
  - period_start (DATETIME)
  - period_end (DATETIME)
  - total_articles (INTEGER)
  - positive_count (INTEGER)
  - negative_count (INTEGER)
  - neutral_count (INTEGER)
  - avg_sentiment (FLOAT)
  - sentiment_trend (TEXT)
  - avg_impact (FLOAT)
  - created_at (DATETIME)

news_signal table:
  - id (INTEGER PRIMARY KEY)
  - symbol (TEXT) - Stock symbol
  - direction (TEXT) - BUY/SELL/HOLD
  - strength (FLOAT)
  - news_count (INTEGER)
  - avg_sentiment (FLOAT)
  - positive_count (INTEGER)
  - negative_count (INTEGER)
  - neutral_count (INTEGER)
  - avg_impact (FLOAT)
  - sentiment_trend (TEXT)
  - reason (TEXT)
  - detected_at (DATETIME)
  - created_at (DATETIME)


MISSING IMPLEMENTATIONS
=======================

1. SentimentExtractor.extract()
   File: services/news_sentiment_extractors_sentiment.py
   Status: Not provided in code review
   
   Expected behavior:
   - Input: news article dict
   - Output: {'score': float (-1 to 1), 'type': SentimentType, 'confidence': float}
   
   Unknown:
   - How is sentiment calculated?
   - Rule-based or ML-based?
   - What's the accuracy?


2. Signal Persistence
   File: services/news_sentiment_repository.py
   Method: insert_news_signal(signal)
   
   Status: Implemented but may have issues
   
   Observation:
   - All avg_impact values are exactly 0.500
   - Suggests impact scoring not working or default value used


TESTING QUERIES
===============

1. Verify stock matching:
   SELECT symbol, COUNT(*) as count FROM news_raw GROUP BY symbol ORDER BY count DESC

2. Check sentiment analysis:
   SELECT symbol, COUNT(*) as records, 
          ROUND(AVG(avg_sentiment), 3) as avg_sent,
          ROUND(AVG(avg_impact), 3) as avg_imp
   FROM news_sentiment GROUP BY symbol

3. Check signals:
   SELECT symbol, direction, COUNT(*) as count,
          ROUND(AVG(strength), 3) as avg_strength
   FROM news_signal GROUP BY symbol, direction

4. Investigate impact scores:
   SELECT DISTINCT avg_impact FROM news_sentiment

5. Sample articles:
   SELECT symbol, title, source FROM news_raw LIMIT 10

6. Check for data integrity:
   SELECT COUNT(*) FROM news_sentiment 
   WHERE symbol NOT IN (SELECT DISTINCT symbol FROM news_raw)
