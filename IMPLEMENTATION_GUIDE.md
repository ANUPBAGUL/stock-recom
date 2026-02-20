IMPLEMENTATION GUIDE: RECOMMENDED SOLUTION
===========================================

OVERVIEW
========
Implement Hybrid Approach (Company Name Mapping + Multi-Field Matching)

Expected Results:
  - Fix SBIN/BAJAJFINSV coverage
  - Improve symbol matching accuracy
  - Fix impact score calculation
  - Achieve 88% matching accuracy
  - Total effort: ~4 hours


PHASE 1: EXPAND COMPANY NAME MAPPING (30 minutes)
==================================================

File: services/ingestion/sources/newsapi_adapter.py

Current mapping (incomplete):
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

Action: Add missing stocks
  'SBIN': 'State Bank of India',
  'BAJAJFINSV': 'Bajaj Finserv',
  'ICICIBANK': 'ICICI Bank',  # Fix mapping name

Verify ingestion list in main.py matches mapping:
  indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                   'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']

Testing:
  1. Run ingestion for all stocks
  2. Verify SBIN has ~50 articles (not 3)
  3. Verify BAJAJFINSV has ~50 articles (not 0)


PHASE 2: FIX SYMBOL MATCHING (1 hour)
=====================================

File: services/ingestion/sources/newsapi_adapter.py

Current: Articles don't include company_name

Action: Add company_name to article dict

Code change:
```python
def fetch_news(self, symbol: str, days: int = 7) -> list[dict]:
    # ... existing code ...
    
    articles = []
    for article in data.get('articles', []):
        articles.append({
            'symbol': symbol,
            'company_name': company_names.get(symbol, symbol),  # ADD THIS
            'title': article.get('title', ''),
            'description': article.get('description', ''),
            'url': article.get('url', ''),
            'source': article.get('source', {}).get('name', 'Unknown'),
            'published_at': article.get('publishedAt'),
            'content': article.get('content', '')
        })
    
    return articles
```

File: services/news_sentiment_extractors_impact.py

Current: Searches for symbol in text (fragile)

Action: Search for company_name instead

Code change:
```python
def score(self, article: dict, sentiment: dict) -> float:
    """Score impact of news article (0-1)."""
    scores = []
    
    # Sentiment strength (0-0.4)
    sentiment_strength = abs(sentiment['score']) * 0.4
    scores.append(sentiment_strength)
    
    # Source credibility (0-0.3)
    source = article.get('source', '').lower()
    source_score = 0.3 if any(s in source for s in self.credible_sources) else 0.1
    scores.append(source_score)
    
    # Recency (0-0.2)
    pub_time = article['published_at']
    if pub_time.tzinfo is None:
        pub_time = pub_time.replace(tzinfo=IST)
    age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
    recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
    scores.append(recency_score)
    
    # Relevance (0-0.1) - FIXED
    text = (article.get('title', '') + article.get('description', '')).lower()
    
    # Try company name first (more accurate)
    company_name = article.get('company_name', '').lower()
    if company_name and company_name in text:
        relevance_score = 0.1
    # Fallback to symbol
    elif article.get('symbol', '').lower() in text:
        relevance_score = 0.1
    else:
        relevance_score = 0.05
    
    scores.append(relevance_score)
    
    return min(sum(scores), 1.0)
```

Testing:
  1. Verify impact scores vary (not all 0.500)
  2. Check relevance scores are calculated
  3. Verify company name matching works


PHASE 3: DEBUG IMPACT SCORE CALCULATION (2 hours)
==================================================

Problem: All news_sentiment records show avg_impact = 0.500

Investigation Steps:

Step 1: Add logging to impact_scorer.py
```python
def score(self, article: dict, sentiment: dict) -> float:
    scores = []
    
    sentiment_strength = abs(sentiment['score']) * 0.4
    source_score = 0.3 if any(s in article.get('source', '').lower() 
                              for s in self.credible_sources) else 0.1
    
    pub_time = article['published_at']
    if pub_time.tzinfo is None:
        pub_time = pub_time.replace(tzinfo=IST)
    age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
    recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
    
    text = (article.get('title', '') + article.get('description', '')).lower()
    company_name = article.get('company_name', '').lower()
    relevance_score = 0.1 if company_name and company_name in text else 0.05
    
    scores = [sentiment_strength, source_score, recency_score, relevance_score]
    total = min(sum(scores), 1.0)
    
    # DEBUG LOGGING
    print(f"Impact Score Debug:")
    print(f"  Sentiment: {sentiment_strength:.3f}")
    print(f"  Source: {source_score:.3f}")
    print(f"  Recency: {recency_score:.3f}")
    print(f"  Relevance: {relevance_score:.3f}")
    print(f"  Total: {total:.3f}")
    
    return total
```

Step 2: Run sentiment analysis and check logs
```python
sentiment = sentiment_service.analyze_news('RELIANCE', days=7)
```

Step 3: Check database
```sql
SELECT DISTINCT avg_impact FROM news_sentiment;
```

Expected: Values should vary (not all 0.500)

Step 4: If still 0.500, check:
  - Is impact_scorer.score() being called?
  - Is result being persisted?
  - Is aggregation logic correct?

Step 5: Fix aggregation if needed
```python
# In news_sentiment_service.py
avg_impact = sum(item.get('impact_score', 0.5) for item in news_items) / len(news_items)
```

Verify: avg_impact should vary based on articles


PHASE 4: ADD MULTI-FIELD MATCHING (1.5 hours)
==============================================

File: services/news_sentiment_extractors_impact.py

Add new method for multi-field matching:

```python
def is_relevant_to_stock(self, article: dict, symbol: str, company_name: str) -> bool:
    """Check if article is relevant to stock using multiple fields."""
    score = 0
    text = (article.get('title', '') + article.get('description', '')).lower()
    
    # Company name in title (strong signal: 0.6)
    if company_name.lower() in article.get('title', '').lower():
        score += 0.6
    # Company name in description (medium signal: 0.4)
    elif company_name.lower() in article.get('description', '').lower():
        score += 0.4
    # Symbol in text (weak signal: 0.2)
    elif symbol.lower() in text:
        score += 0.2
    
    # Threshold: 0.4 (40% match required)
    return score >= 0.4
```

Update relevance scoring to use multi-field matching:

```python
def score(self, article: dict, sentiment: dict) -> float:
    """Score impact of news article (0-1)."""
    scores = []
    
    # ... existing code for sentiment, source, recency ...
    
    # Relevance (0-0.1) - IMPROVED
    company_name = article.get('company_name', '')
    symbol = article.get('symbol', '')
    
    if self.is_relevant_to_stock(article, symbol, company_name):
        relevance_score = 0.1
    else:
        relevance_score = 0.05
    
    scores.append(relevance_score)
    
    return min(sum(scores), 1.0)
```

Testing:
  1. Test with articles that mention company name
  2. Test with articles that mention symbol
  3. Test with unrelated articles
  4. Verify relevance scores are correct


IMPLEMENTATION CHECKLIST
========================

Phase 1: Company Name Mapping
  [ ] Expand company_names dictionary
  [ ] Add SBIN, BAJAJFINSV, ICICIBANK
  [ ] Verify ingestion list matches mapping
  [ ] Test ingestion for all stocks
  [ ] Verify article distribution is even

Phase 2: Fix Symbol Matching
  [ ] Add company_name to article dict in newsapi_adapter.py
  [ ] Update impact_scorer.py to use company_name
  [ ] Add fallback to symbol matching
  [ ] Test impact score calculation
  [ ] Verify scores vary

Phase 3: Debug Impact Scores
  [ ] Add logging to impact_scorer.py
  [ ] Run sentiment analysis
  [ ] Check logs for score breakdown
  [ ] Verify database shows varied scores
  [ ] Fix aggregation if needed

Phase 4: Multi-Field Matching
  [ ] Add is_relevant_to_stock() method
  [ ] Update relevance scoring logic
  [ ] Test with various articles
  [ ] Verify accuracy improvement
  [ ] Document matching logic


TESTING PLAN
============

Unit Tests:
  1. Test company_names mapping is complete
  2. Test impact_scorer.score() returns varied values
  3. Test is_relevant_to_stock() with different articles
  4. Test relevance scoring logic

Integration Tests:
  1. Ingest news for all stocks
  2. Verify all stocks have articles
  3. Verify sentiment analysis works
  4. Verify signals are generated
  5. Check article distribution

Validation:
  1. Query: SELECT symbol, COUNT(*) FROM news_raw GROUP BY symbol
     Expected: Even distribution (~40 articles per stock)
  
  2. Query: SELECT DISTINCT avg_impact FROM news_sentiment
     Expected: Multiple different values (not all 0.500)
  
  3. Query: SELECT symbol, direction, COUNT(*) FROM news_signal GROUP BY symbol, direction
     Expected: Mix of BUY/SELL/HOLD signals
  
  4. Manual review: Sample 10 articles and verify relevance


ROLLBACK PLAN
=============

If issues occur:

1. Revert newsapi_adapter.py to previous version
2. Revert impact_scorer.py to previous version
3. Clear news_raw, news_sentiment, news_signal tables
4. Re-run ingestion
5. Investigate root cause

Backup:
  - Save current code before making changes
  - Keep database backup


EXPECTED OUTCOMES
=================

After Implementation:

1. Article Distribution:
   Before: WIPRO 50, RELIANCE 50, ..., SBIN 3, BAJAJFINSV 0
   After:  All stocks ~40 articles each

2. Impact Scores:
   Before: All 0.500
   After:  Varied (0.25 to 0.95)

3. Signal Strength:
   Before: 0.481 to 0.680
   After:  More varied based on actual impact

4. Matching Accuracy:
   Before: 85%
   After:  88%

5. Code Quality:
   - Better maintainability
   - Easier to debug
   - More robust matching


TIMELINE
========

Phase 1: 30 minutes
Phase 2: 1 hour
Phase 3: 2 hours
Phase 4: 1.5 hours
Testing: 1 hour
Documentation: 30 minutes
---
Total: ~6 hours


NEXT STEPS
==========

1. Review this implementation guide
2. Start with Phase 1 (expand mapping)
3. Test after each phase
4. Document any issues
5. Consider Phase 4 for additional robustness
6. Plan for future improvements (fuzzy matching, external API)
