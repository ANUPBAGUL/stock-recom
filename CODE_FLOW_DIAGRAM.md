NEWS SENTIMENT SERVICE - CODE FLOW DIAGRAM
===========================================

FLOW 1: NEWS INGESTION
======================

main.py (startup)
  |
  +-> start_indian_market_ingestion()
      |
      +-> NewsIngestionService(config, db)
          |
          +-> ingest_all_symbols(['RELIANCE', 'TCS', 'INFY', ...])
              |
              +-> for symbol in symbols:
                  |
                  +-> ingest_news(symbol, days=7)
                      |
                      +-> NewsAPIAdapter.fetch_news(symbol, days=7)
                          |
                          +-> company_names = {
                          |     'RELIANCE': 'Reliance Industries',
                          |     'TCS': 'Tata Consultancy Services',
                          |     ...
                          |   }
                          |
                          +-> query = company_names.get(symbol, symbol)
                          |   # e.g., 'Reliance Industries'
                          |
                          +-> NewsAPI.everything(q=query, from=date, ...)
                          |   # Returns ~50 articles
                          |
                          +-> for article in articles:
                              |
                              +-> articles.append({
                                    'symbol': symbol,  # TAG WITH SYMBOL
                                    'title': article['title'],
                                    'description': article['description'],
                                    'source': article['source']['name'],
                                    'published_at': article['publishedAt'],
                                    'url': article['url']
                                  })
                      |
                      +-> for article in articles:
                          |
                          +-> Check if already exists:
                          |   SELECT * FROM news_raw 
                          |   WHERE title = ? AND symbol = ?
                          |
                          +-> If not exists:
                              |
                              +-> INSERT INTO news_raw (
                                    symbol, title, description, 
                                    url, source, published_at
                                  )
                                  VALUES (?, ?, ?, ?, ?, ?)

RESULT: news_raw table populated with 308 articles
        Each article tagged with stock symbol


FLOW 2: SENTIMENT ANALYSIS
===========================

main.py (scheduler job every 5 minutes)
  |
  +-> signal_generation_job()
      |
      +-> for symbol in ['RELIANCE', 'TCS', ...]:
          |
          +-> NewsSentimentService.analyze_news(symbol, days=7)
              |
              +-> NewsRepository.get_recent_news(symbol, days=7)
              |   |
              |   +-> SELECT * FROM news_raw 
              |       WHERE symbol = 'RELIANCE'  <-- STOCK MATCHING HERE
              |       AND published_at >= (now - 7 days)
              |       ORDER BY published_at DESC
              |
              +-> for item in news_items:
              |   |
              |   +-> SentimentExtractor.extract(item)
              |       # Returns: {'score': 0.5, 'type': 'POSITIVE', ...}
              |
              +-> for i, item in enumerate(news_items):
              |   |
              |   +-> ImpactScorer.score(item, sentiment)
              |       |
              |       +-> sentiment_strength = abs(sentiment['score']) * 0.4
              |       |
              |       +-> source_score = 0.3 if source in credible_sources else 0.1
              |       |
              |       +-> recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
              |       |
              |       +-> symbol = article.get('symbol', '').lower()
              |       |   relevance_score = 0.1 if symbol in text else 0.05
              |       |   # BUG: symbol won't match company name in text
              |       |
              |       +-> return min(sum([sentiment_strength, source_score, 
              |                           recency_score, relevance_score]), 1.0)
              |
              +-> Aggregate metrics:
              |   positive = count(sentiment.type == 'POSITIVE')
              |   negative = count(sentiment.type == 'NEGATIVE')
              |   neutral = count(sentiment.type == 'NEUTRAL')
              |   avg_sentiment = mean(sentiment.score)
              |   avg_impact = mean(impact_scores)
              |   trend = detect_trend(sentiments)
              |
              +-> INSERT INTO news_sentiment (
                    symbol, period_start, period_end,
                    total_articles, positive_count, negative_count,
                    neutral_count, avg_sentiment, sentiment_trend,
                    avg_impact, created_at
                  )

RESULT: news_sentiment table populated with 8 records
        One per symbol analyzed


FLOW 3: SIGNAL GENERATION
==========================

main.py (scheduler job every 5 minutes)
  |
  +-> signal_generation_job()
      |
      +-> for symbol in ['RELIANCE', 'TCS', ...]:
          |
          +-> NewsSentimentService.generate_signal(symbol)
              |
              +-> NewsRepository.get_latest_sentiment(symbol)
              |   |
              |   +-> SELECT * FROM news_sentiment
              |       WHERE symbol = 'RELIANCE'  <-- STOCK MATCHING HERE
              |       ORDER BY created_at DESC
              |       LIMIT 1
              |
              +-> if sentiment.total_articles < min_articles:
              |   return None
              |
              +-> Determine direction:
              |   if sentiment.avg_sentiment > 0.3:
              |       direction = 'BUY'
              |   elif sentiment.avg_sentiment < -0.3:
              |       direction = 'SELL'
              |   else:
              |       direction = 'HOLD'
              |
              +-> Calculate strength:
              |   sentiment_score = min(abs(avg_sentiment), 1.0) * 0.5
              |   article_score = min(total_articles / 10, 1.0) * 0.3
              |   impact_score = avg_impact * 0.2
              |   strength = min(sentiment_score + article_score + impact_score, 1.0)
              |
              +-> INSERT INTO news_signal (
                    symbol, direction, strength,
                    news_count, avg_sentiment, reason,
                    detected_at, created_at
                  )

RESULT: news_signal table populated with 8 records
        One per symbol analyzed


STOCK MATCHING POINTS
=====================

1. INGESTION STAGE
   - Symbol provided as parameter
   - Mapped to company name
   - Articles fetched and tagged with symbol
   - Stored in news_raw.symbol

2. SENTIMENT ANALYSIS STAGE
   - Query: WHERE symbol = 'RELIANCE'
   - All articles for symbol retrieved
   - Sentiment extracted and aggregated
   - Result stored with symbol

3. SIGNAL GENERATION STAGE
   - Query: WHERE symbol = 'RELIANCE'
   - Latest sentiment retrieved
   - Signal generated and stored with symbol

4. DATABASE SCHEMA
   news_raw:
     - id (PK)
     - symbol (FK to stock)
     - title
     - description
     - url
     - source
     - published_at
     - created_at
   
   news_sentiment:
     - id (PK)
     - symbol (FK to stock)
     - period_start
     - period_end
     - total_articles
     - positive_count
     - negative_count
     - neutral_count
     - avg_sentiment
     - sentiment_trend
     - avg_impact
     - created_at
   
   news_signal:
     - id (PK)
     - symbol (FK to stock)
     - direction
     - strength
     - news_count
     - avg_sentiment
     - reason
     - detected_at
     - created_at


CURRENT DATA DISTRIBUTION
==========================

news_raw (308 articles):
  WIPRO:    50 (16.2%)
  RELIANCE: 50 (16.2%)
  INFY:     49 (15.9%)
  HDFC:     48 (15.6%)
  MARUTI:   47 (15.3%)
  TCS:      35 (11.4%)
  LT:       26 (8.4%)
  SBIN:     3  (1.0%)

news_sentiment (8 records):
  All 8 symbols have 2 records each
  (likely from 2 scheduler runs)

news_signal (8 records):
  All 8 symbols have 2 signal records each
  (likely from 2 scheduler runs)


KEY OBSERVATIONS
================

1. Stock matching works through symbol field
   - Symbol is primary key for matching
   - All three tables linked by symbol
   - No cross-symbol contamination

2. Data integrity is good
   - All sentiment records have corresponding raw articles
   - All signals have corresponding sentiment records
   - No orphaned records

3. Uneven article distribution
   - WIPRO: 50 articles
   - SBIN: 3 articles
   - Likely due to company name mapping issues

4. Impact scores suspicious
   - All news_sentiment records show avg_impact = 0.500
   - Should vary based on article quality
   - Suggests impact scoring not working correctly

5. Sentiment analysis working
   - Sentiment scores vary (-0.981 to +0.386)
   - Signals generated correctly (BUY/SELL/HOLD)
   - Signal strength varies (0.481 to 0.680)
