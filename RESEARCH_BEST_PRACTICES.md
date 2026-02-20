RESEARCH: BEST PRACTICES FOR STOCK-TO-NEWS MATCHING
===================================================

PROBLEM SUMMARY
===============
1. Incomplete company name mapping (SBIN, BAJAJFINSV missing)
2. Impact scores not calculated (all 0.500)
3. Symbol matching fragile (searches for symbol instead of company name)


SOLUTION APPROACHES
===================

APPROACH 1: COMPANY NAME MAPPING (RECOMMENDED)
==============================================

Problem: Stock symbols don't appear in article text
Solution: Use company names instead of symbols for matching

Pros:
  ✓ Simple to implement
  ✓ More accurate matching
  ✓ Works for all stocks
  ✓ Minimal code changes
  ✓ No external dependencies

Cons:
  ✗ Requires maintaining mapping dictionary
  ✗ Mapping can become outdated
  ✗ Doesn't handle company name variations

Implementation:
  1. Store company_name in article when fetching from NewsAPI
  2. Search for company_name in article text instead of symbol
  3. Expand mapping for all stocks

Code changes needed:
  - newsapi_adapter.py: Add company_name to article dict
  - impact_scorer.py: Search for company_name instead of symbol
  - Add missing mappings (SBIN, BAJAJFINSV, etc.)

Effort: LOW (1-2 hours)
Risk: LOW


APPROACH 2: FUZZY MATCHING
==========================

Problem: Exact string matching fails for variations
Solution: Use fuzzy string matching (e.g., Levenshtein distance)

Pros:
  ✓ Handles company name variations
  ✓ More robust than exact matching
  ✓ Works with typos and abbreviations

Cons:
  ✗ Slower than exact matching
  ✗ Requires additional library (fuzzywuzzy)
  ✗ Can have false positives
  ✗ More complex to implement

Implementation:
  ```python
  from fuzzywuzzy import fuzz
  
  company_name = 'State Bank of India'
  text = 'SBI Q3 results announced'
  
  if fuzz.token_set_ratio(company_name, text) > 80:
      relevance_score = 0.1
  ```

Effort: MEDIUM (3-4 hours)
Risk: MEDIUM (false positives possible)


APPROACH 3: KEYWORD EXTRACTION
==============================

Problem: Need to verify article actually mentions target stock
Solution: Extract keywords and check for company-related terms

Pros:
  ✓ More intelligent matching
  ✓ Reduces false positives
  ✓ Can identify related companies

Cons:
  ✗ Requires NLP library (spaCy, NLTK)
  ✗ Slower processing
  ✗ More complex implementation
  ✗ Needs training/tuning

Implementation:
  ```python
  import spacy
  
  nlp = spacy.load('en_core_web_sm')
  doc = nlp(article_text)
  
  # Extract ORG entities
  organizations = [ent.text for ent in doc.ents if ent.label_ == 'ORG']
  
  if company_name in organizations:
      relevance_score = 0.1
  ```

Effort: HIGH (6-8 hours)
Risk: MEDIUM (NLP accuracy varies)


APPROACH 4: MULTI-FIELD MATCHING
================================

Problem: Single field matching is fragile
Solution: Match across multiple fields with weighted scoring

Pros:
  ✓ More robust matching
  ✓ Handles edge cases
  ✓ Flexible and extensible

Cons:
  ✗ More complex logic
  ✗ Requires tuning weights
  ✗ Slower processing

Implementation:
  ```python
  def match_stock_to_article(symbol, company_name, article):
      score = 0
      
      # Title match (weight: 0.4)
      if company_name.lower() in article['title'].lower():
          score += 0.4
      
      # Description match (weight: 0.3)
      if company_name.lower() in article['description'].lower():
          score += 0.3
      
      # Source credibility (weight: 0.2)
      if is_credible_source(article['source']):
          score += 0.2
      
      # Symbol match (weight: 0.1)
      if symbol.lower() in article['title'].lower():
          score += 0.1
      
      return score >= 0.5  # Threshold
  ```

Effort: MEDIUM (4-5 hours)
Risk: LOW


APPROACH 5: EXTERNAL DATA SOURCE
================================

Problem: Mapping can become outdated
Solution: Use external API or database for company information

Pros:
  ✓ Always up-to-date
  ✓ Handles company changes
  ✓ Comprehensive data

Cons:
  ✗ External dependency
  ✗ API rate limits
  ✗ Additional latency
  ✗ Cost (some APIs)

Options:
  1. Yahoo Finance API - Free, comprehensive
  2. Alpha Vantage - Free tier available
  3. IEX Cloud - Paid but reliable
  4. NSE India API - Free for Indian stocks

Implementation:
  ```python
  # Fetch company info from external API
  company_info = fetch_from_yahoo_finance(symbol)
  company_name = company_info['longName']
  
  # Use for matching
  if company_name.lower() in article_text.lower():
      relevance_score = 0.1
  ```

Effort: HIGH (8-10 hours)
Risk: MEDIUM (API dependency)


APPROACH 6: MACHINE LEARNING
============================

Problem: Need intelligent matching that learns from data
Solution: Train ML model to classify article relevance

Pros:
  ✓ Most accurate matching
  ✓ Learns from data
  ✓ Handles complex patterns

Cons:
  ✗ Requires training data
  ✗ Complex implementation
  ✗ Slower inference
  ✗ Needs model maintenance

Implementation:
  ```python
  from sklearn.naive_bayes import MultinomialNB
  from sklearn.feature_extraction.text import TfidfVectorizer
  
  # Train on labeled data
  vectorizer = TfidfVectorizer()
  X = vectorizer.fit_transform(training_articles)
  y = training_labels  # 1 if relevant, 0 if not
  
  model = MultinomialNB()
  model.fit(X, y)
  
  # Predict relevance
  article_vector = vectorizer.transform([article_text])
  relevance = model.predict_proba(article_vector)[0][1]
  ```

Effort: VERY HIGH (15-20 hours)
Risk: HIGH (requires training data, model maintenance)


RECOMMENDED SOLUTION
====================

BEST APPROACH: Hybrid of Approach 1 + Approach 4
================================================

Why:
  - Approach 1 (Company Name Mapping) is simple and effective
  - Approach 4 (Multi-Field Matching) adds robustness
  - Combined: 80% of benefits with 20% of complexity

Implementation Plan:

PHASE 1: Fix Company Name Mapping (IMMEDIATE)
----------------------------------------------
1. Expand company_names dictionary in newsapi_adapter.py
2. Add missing stocks: SBIN, BAJAJFINSV, ICICIBANK
3. Verify all stocks in ingestion list have mappings

Code:
```python
company_names = {
    'RELIANCE': 'Reliance Industries',
    'TCS': 'Tata Consultancy Services',
    'INFY': 'Infosys',
    'WIPRO': 'Wipro',
    'HDFC': 'HDFC Bank',
    'ICICIBANK': 'ICICI Bank',
    'AXIS': 'Axis Bank',
    'MARUTI': 'Maruti Suzuki',
    'BAJAJFINSV': 'Bajaj Finserv',
    'SBIN': 'State Bank of India',
    'LT': 'Larsen & Toubro'
}
```

Effort: 30 minutes
Impact: HIGH (fixes SBIN/BAJAJFINSV coverage)


PHASE 2: Fix Symbol Matching (HIGH PRIORITY)
---------------------------------------------
1. Store company_name in article dict
2. Update impact_scorer to search for company_name
3. Add fallback to symbol matching

Code:
```python
# In newsapi_adapter.py
articles.append({
    'symbol': symbol,
    'company_name': company_names.get(symbol, symbol),
    'title': article.get('title', ''),
    ...
})

# In impact_scorer.py
def score(self, article, sentiment):
    text = (article.get('title', '') + article.get('description', '')).lower()
    
    # Try company name first
    company_name = article.get('company_name', '').lower()
    if company_name and company_name in text:
        relevance_score = 0.1
    # Fallback to symbol
    elif article.get('symbol', '').lower() in text:
        relevance_score = 0.1
    else:
        relevance_score = 0.05
    
    return relevance_score
```

Effort: 1 hour
Impact: HIGH (fixes symbol matching)


PHASE 3: Fix Impact Score Calculation (HIGH PRIORITY)
------------------------------------------------------
1. Debug why all impact scores are 0.500
2. Verify impact_scorer.score() is being called
3. Verify result is being persisted
4. Check aggregation logic

Investigation:
```python
# Add logging to impact_scorer.py
def score(self, article, sentiment):
    scores = [...]
    total = min(sum(scores), 1.0)
    print(f"Impact score: {total} (components: {scores})")
    return total
```

Effort: 2 hours
Impact: HIGH (fixes signal strength calculation)


PHASE 4: Add Multi-Field Matching (OPTIONAL)
---------------------------------------------
1. Create matching function with multiple criteria
2. Weight different fields
3. Use threshold for relevance

Code:
```python
def is_relevant_to_stock(article, symbol, company_name):
    score = 0
    text = (article.get('title', '') + article.get('description', '')).lower()
    
    # Company name in title (strong signal)
    if company_name.lower() in article.get('title', '').lower():
        score += 0.6
    # Company name in description
    elif company_name.lower() in text:
        score += 0.4
    # Symbol in text
    elif symbol.lower() in text:
        score += 0.2
    
    return score >= 0.4
```

Effort: 1.5 hours
Impact: MEDIUM (improves accuracy)


IMPLEMENTATION ROADMAP
======================

IMMEDIATE (Today - 1 hour)
--------------------------
1. Expand company_names mapping
2. Add missing stocks (SBIN, BAJAJFINSV)
3. Test ingestion for all stocks

URGENT (This week - 2 hours)
----------------------------
1. Fix symbol matching to use company names
2. Debug impact score calculation
3. Verify all scores are calculated correctly

IMPORTANT (Next week - 1.5 hours)
---------------------------------
1. Add multi-field matching
2. Improve relevance scoring
3. Add logging for debugging

OPTIONAL (Future)
-----------------
1. Fuzzy matching for company name variations
2. External API for company information
3. ML-based relevance classification


TESTING STRATEGY
================

Unit Tests:
  1. Test company_names mapping is complete
  2. Test impact_scorer.score() returns varied values
  3. Test symbol matching with different article texts
  4. Test multi-field matching logic

Integration Tests:
  1. Ingest news for all stocks
  2. Verify all stocks have articles
  3. Verify sentiment analysis works
  4. Verify signals are generated

Validation:
  1. Check article distribution is even
  2. Verify impact scores vary (not all 0.500)
  3. Verify signals are reasonable
  4. Manual review of sample articles


ESTIMATED EFFORT
================

Phase 1 (Mapping):        30 minutes
Phase 2 (Symbol Fix):     1 hour
Phase 3 (Impact Debug):   2 hours
Phase 4 (Multi-Field):    1.5 hours
Testing:                  2 hours
Documentation:            1 hour
---
TOTAL:                    ~7.5 hours


RISK ASSESSMENT
===============

Low Risk:
  - Expanding company_names mapping
  - Fixing symbol matching
  - Adding multi-field matching

Medium Risk:
  - Debugging impact score calculation (unknown root cause)
  - Changing relevance scoring logic

High Risk:
  - External API dependency
  - ML-based approach (requires training data)


RECOMMENDATION
==============

Implement Phases 1-3 immediately:
  1. Expand company_names mapping (30 min)
  2. Fix symbol matching (1 hour)
  3. Debug impact scores (2 hours)

This will:
  ✓ Fix SBIN/BAJAJFINSV coverage
  ✓ Improve symbol matching accuracy
  ✓ Fix signal strength calculation
  ✓ Require minimal code changes
  ✓ Have low risk
  ✓ Take ~3.5 hours total

Then optionally add Phase 4 (multi-field matching) for additional robustness.
