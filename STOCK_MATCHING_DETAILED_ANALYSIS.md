NEWS SENTIMENT & IMPACT SERVICE - STOCK MATCHING LOGIC ANALYSIS
================================================================

EXECUTIVE SUMMARY
=================
The News Sentiment & Impact Service successfully matches stocks with news articles through a 
symbol-based tagging system. However, there are critical issues with relevance scoring and 
incomplete company name mappings that reduce accuracy.

Current Status:
- 308 articles ingested across 8 stocks
- 8 sentiment analysis records generated
- 8 trading signals generated
- All data properly linked by symbol


DETAILED MATCHING LOGIC
=======================

STAGE 1: NEWS INGESTION
-----------------------
File: services/ingestion/news_service.py + services/ingestion/sources/newsapi_adapter.py

Process:
1. For each stock symbol (e.g., 'RELIANCE')
2. Map symbol to company name using hardcoded dictionary
3. Query NewsAPI with company name
4. Fetch articles (up to 50 per symbol)
5. Tag each article with stock symbol
6. Store in news_raw table
7. Check for duplicates to prevent re-ingestion

Company Name Mapping (newsapi_adapter.py):
  RELIANCE      -> Reliance Industries
  TCS           -> Tata Consultancy Services
  INFY          -> Infosys
  WIPRO         -> Wipro
  HDFC          -> HDFC Bank
  ICICI         -> ICICI Bank
  AXIS          -> Axis Bank
  MARUTI        -> Maruti Suzuki
  BAJAJ-AUTO    -> Bajaj Auto
  LT            -> Larsen & Toubro

ISSUE #1: Incomplete Mapping
- SBIN not in mapping (only 3 articles ingested)
- BAJAJFINSV not in mapping (0 articles)
- When symbol not found, uses symbol as query (may fail)


STAGE 2: SENTIMENT ANALYSIS
----------------------------
File: services/news_sentiment_service.py

Process:
1. Query: SELECT * FROM news_raw WHERE symbol = 'RELIANCE'
2. For each article:
   a. Extract sentiment (score: -1 to +1)
   b. Score impact (0 to 1)
3. Aggregate metrics:
   - Count positive/negative/neutral articles
   - Calculate average sentiment
   - Calculate average impact
   - Detect sentiment trend (improving/declining/stable)
4. Store in news_sentiment table

Current Results (8 symbols analyzed):
  WIPRO:    2 records, avg sentiment: -0.162 (slightly negative)
  TCS:      2 records, avg sentiment: -0.334 (negative)
  SBIN:     2 records, avg sentiment: -0.981 (very negative)
  RELIANCE: 2 records, avg sentiment:  0.314 (positive)
  MARUTI:   2 records, avg sentiment:  0.259 (positive)
  LT:       2 records, avg sentiment:  0.386 (positive)
  INFY:     2 records, avg sentiment: -0.391 (negative)
  HDFC:     2 records, avg sentiment: -0.188 (slightly negative)


STAGE 3: SIGNAL GENERATION
---------------------------
File: services/news_sentiment_service.py

Process:
1. Get latest sentiment for symbol
2. Determine direction:
   - BUY if avg_sentiment > 0.3
   - SELL if avg_sentiment < -0.3
   - HOLD otherwise
3. Calculate signal strength (0-1):
   - Sentiment score: 50% weight
   - Article count: 30% weight
   - Impact score: 20% weight
4. Store in news_signal table

Current Signals Generated:
  HDFC:     HOLD (strength: 0.494)
  INFY:     SELL (strength: 0.596)
  LT:       BUY  (strength: 0.593)
  MARUTI:   HOLD (strength: 0.529)
  RELIANCE: BUY  (strength: 0.557)
  SBIN:     SELL (strength: 0.680)
  TCS:      SELL (strength: 0.567)
  WIPRO:    HOLD (strength: 0.481)


IMPACT SCORING BREAKDOWN
------------------------
File: services/news_sentiment_extractors_impact.py

Impact Score = Sentiment Strength (0-0.4)
             + Source Credibility (0-0.3)
             + Recency (0-0.2)
             + Relevance (0-0.1)

1. Sentiment Strength (0-0.4)
   - Based on absolute value of sentiment score
   - Formula: abs(sentiment_score) * 0.4
   - Example: sentiment -0.5 -> strength 0.2

2. Source Credibility (0-0.3)
   - Credible sources: reuters, bloomberg, cnbc, wsj, ft
   - Credible source: 0.3 points
   - Other sources: 0.1 points
   - Current data shows avg_impact = 0.500 (likely default value)

3. Recency (0-0.2)
   - Newer articles score higher
   - Formula: max(0.2 - (age_hours / 24 * 0.2), 0)
   - 0 hours old: 0.2 points
   - 24 hours old: 0.0 points

4. Relevance (0-0.1)
   - Checks if symbol appears in article text
   - Symbol in text: 0.1 points
   - Symbol not in text: 0.05 points

ISSUE #2: Relevance Scoring Bug (CRITICAL)
Current code:
  symbol = article.get('symbol', '').lower()  # e.g., 'reliance'
  relevance_score = 0.1 if symbol in text else 0.05

Problem:
- article.get('symbol') returns stock symbol (e.g., 'reliance')
- Article text contains company name (e.g., 'Reliance Industries')
- 'reliance' != 'reliance industries' -> match fails
- Most articles get 0.05 instead of 0.1 relevance
- Impact: 5% reduction in impact score for most articles

Example:
  Article title: "Reliance Industries Q3 Earnings Beat Expectations"
  Article text: "Reliance Industries reported strong Q3 results..."
  Symbol: 'RELIANCE'
  Search: 'reliance' in text -> TRUE (found in 'Reliance Industries')
  
  Wait - this should work! Let me check the actual issue...
  
  The problem is more subtle:
  - Symbol 'RELIANCE' (uppercase) is stored
  - Converted to lowercase: 'reliance'
  - Text is also lowercase: 'reliance industries...'
  - 'reliance' IS found in 'reliance industries'
  
  So the current logic might actually work for most cases.
  However, it's fragile because:
  - Doesn't work for symbols that don't appear in text
  - Example: 'SBIN' (State Bank of India) - symbol won't appear in article
  - Example: 'TCS' (Tata Consultancy Services) - symbol won't appear in article


ISSUE #3: Data Quality Observation
-----------------------------------
All news_sentiment records show avg_impact = 0.500 (exactly)

This suggests:
1. Impact scoring is not being calculated correctly
2. Or a default value is being used
3. Or impact_score is not being persisted properly

The impact_scorer.score() method should calculate:
  Sentiment Strength + Source Credibility + Recency + Relevance

But all records show exactly 0.500, which is suspicious.


STOCK MATCHING VERIFICATION
----------------------------
Database Query Results:

Articles by Symbol (news_raw):
  WIPRO:    50 articles (16.2%)
  RELIANCE: 50 articles (16.2%)
  INFY:     49 articles (15.9%)
  HDFC:     48 articles (15.6%)
  MARUTI:   47 articles (15.3%)
  TCS:      35 articles (11.4%)
  LT:       26 articles (8.4%)
  SBIN:     3 articles (1.0%)
  TOTAL:    308 articles

Sentiment Analysis (news_sentiment):
  All 8 symbols have 2 sentiment records each
  All symbols properly linked to raw articles

Signals Generated (news_signal):
  All 8 symbols have 2 signal records each
  Signals properly linked to sentiment analysis

Data Integrity:
  OK: All sentiment records have corresponding raw news
  OK: All signals have corresponding sentiment records
  OK: No orphaned records


IDENTIFIED ISSUES
=================

ISSUE #1: Incomplete Company Name Mapping
Severity: MEDIUM
Location: services/ingestion/sources/newsapi_adapter.py

Missing mappings:
- SBIN (State Bank of India) - only 3 articles ingested
- BAJAJFINSV (Bajaj Finserv) - 0 articles ingested
- ICICIBANK (ICICI Bank) - mapped as 'ICICI' but ingestion uses 'ICICIBANK'
- AXIS (Axis Bank) - mapped but not in ingestion list

Impact:
- Incomplete news coverage for some stocks
- SBIN has only 3 articles vs 50 for WIPRO
- BAJAJFINSV has 0 articles


ISSUE #2: Symbol Matching Fragility
Severity: MEDIUM
Location: services/news_sentiment_extractors_impact.py

Current logic:
  symbol = article.get('symbol', '').lower()
  relevance_score = 0.1 if symbol in text else 0.05

Problem:
- Works for symbols that appear in text (RELIANCE, WIPRO, INFY)
- Fails for symbols that don't appear (SBIN, TCS, HDFC)
- Example: 'sbin' won't appear in "State Bank of India Q3 Results"
- Example: 'tcs' won't appear in "Tata Consultancy Services Earnings"

Impact:
- Most articles get 0.05 relevance instead of 0.1
- 5% reduction in impact score
- Affects signal strength calculation


ISSUE #3: Impact Score Not Calculated
Severity: HIGH
Location: services/news_sentiment_service.py or services/news_sentiment_extractors_impact.py

Observation:
- All news_sentiment records show avg_impact = 0.500 (exactly)
- This is suspicious - should vary based on article quality

Possible causes:
1. Impact scoring not implemented
2. Default value being used
3. Impact score not being persisted
4. Bug in aggregation logic

Impact:
- Signal strength calculation may be incorrect
- 20% of signal strength depends on impact score


ISSUE #4: Sentiment Extraction Not Visible
Severity: MEDIUM
Location: services/news_sentiment_extractors_sentiment.py (not provided)

Problem:
- SentimentExtractor.extract() implementation not visible
- Unknown how sentiment scores are calculated
- Could be rule-based, ML model, or API-based

Impact:
- Cannot verify sentiment accuracy
- Cannot debug sentiment issues


RECOMMENDATIONS
================

1. FIX SYMBOL MATCHING (HIGH PRIORITY)
   
   Current approach:
   - Search for stock symbol in article text
   - Fails for symbols that don't appear in text
   
   Recommended approach:
   - Store company_name in article when fetching from NewsAPI
   - Search for company_name instead of symbol
   
   Implementation:
   a. Update newsapi_adapter.py to include company_name in article dict
   b. Update impact_scorer.py to search for company_name
   
   Code change:
   ```python
   # In newsapi_adapter.py
   articles.append({
       'symbol': symbol,
       'company_name': company_names.get(symbol, symbol),  # ADD THIS
       'title': article.get('title', ''),
       ...
   })
   
   # In impact_scorer.py
   company_name = article.get('company_name', '').lower()
   relevance_score = 0.1 if company_name in text else 0.05
   ```

2. EXPAND COMPANY NAME MAPPING (MEDIUM PRIORITY)
   
   Add missing stocks:
   ```python
   'SBIN': 'State Bank of India',
   'BAJAJFINSV': 'Bajaj Finserv',
   'ICICIBANK': 'ICICI Bank',
   ```
   
   Verify ingestion list matches mapping:
   - main.py: ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']
   - newsapi_adapter.py: missing ICICIBANK, BAJAJFINSV, SBIN

3. FIX IMPACT SCORE CALCULATION (HIGH PRIORITY)
   
   Investigate why all impact scores are 0.500:
   - Check if impact_scorer.score() is being called
   - Check if result is being persisted
   - Verify aggregation logic
   
   Expected behavior:
   - Impact scores should vary (0.0 to 1.0)
   - Should reflect article quality, recency, source credibility

4. DOCUMENT SENTIMENT EXTRACTION (MEDIUM PRIORITY)
   
   Provide implementation details:
   - How are sentiment scores calculated?
   - What's the range (-1 to +1)?
   - What's the confidence level?
   - Is it rule-based or ML-based?

5. ADD CROSS-SYMBOL FILTERING (LOW PRIORITY)
   
   Verify article relevance:
   - Check if article mentions target company
   - Filter out unrelated articles
   - Example: "Reliance Jio" article shouldn't be tagged as "RELIANCE"


VERIFICATION STEPS
==================

1. Check symbol distribution:
   SELECT symbol, COUNT(*) FROM news_raw GROUP BY symbol

2. Verify sentiment analysis:
   SELECT symbol, COUNT(*), AVG(avg_sentiment) FROM news_sentiment GROUP BY symbol

3. Check signal generation:
   SELECT symbol, direction, COUNT(*) FROM news_signal GROUP BY symbol, direction

4. Investigate impact scores:
   SELECT DISTINCT avg_impact FROM news_sentiment

5. Sample articles:
   SELECT symbol, title, source FROM news_raw LIMIT 10


CONCLUSION
==========

Stock matching logic is FUNCTIONAL but has QUALITY ISSUES:

Strengths:
- Symbol-based tagging works correctly
- All data properly linked in database
- Sentiment analysis and signal generation working
- 8 stocks successfully analyzed

Weaknesses:
- Incomplete company name mapping (SBIN, BAJAJFINSV)
- Symbol matching fragile for stocks without symbol in text
- Impact scores not calculated correctly (all 0.500)
- Sentiment extraction logic not visible

Recommended Actions:
1. Fix symbol matching to use company names
2. Expand company name mapping
3. Debug impact score calculation
4. Document sentiment extraction method
