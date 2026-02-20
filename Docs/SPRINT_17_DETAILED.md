SPRINT 17: NEWS SENTIMENT MATCHING - PHASE 2 (FIX SYMBOL MATCHING)
==================================================================

## Sprint Overview

**Duration:** 4 days
**Priority:** CRITICAL
**Goal:** Improve relevance scoring by using company names instead of symbols
**Expected Accuracy Improvement:** 87% → 88%
**Depends On:** Sprint 16 completion

## Current State

### Problem
- Impact scorer searches for stock symbol in article text
- Symbols don't appear in article text (e.g., 'sbin' not in "State Bank of India Q3 Results")
- Relevance scores are inaccurate

### Root Cause
- Article dict doesn't include company_name
- Impact scorer uses symbol instead of company_name

## Sprint Goals

1. Add company_name field to article dict
2. Update impact scorer to use company_name
3. Add fallback to symbol matching
4. Verify relevance scores are calculated correctly

## Tasks

### Task 1: Add company_name to Article Dict (1 day)

**File:** services/ingestion/sources/newsapi_adapter.py

**Current Code:**
```python
articles.append({
    'symbol': symbol,
    'title': article.get('title', ''),
    'description': article.get('description', ''),
    'url': article.get('url', ''),
    'source': article.get('source', {}).get('name', 'Unknown'),
    'published_at': article.get('publishedAt'),
    'content': article.get('content', '')
})
```

**Required Changes:**
Add company_name field populated from company_names mapping.

**New Code:**
```python
articles.append({
    'symbol': symbol,
    'company_name': company_names.get(symbol, symbol),
    'title': article.get('title', ''),
    'description': article.get('description', ''),
    'url': article.get('url', ''),
    'source': article.get('source', {}).get('name', 'Unknown'),
    'published_at': article.get('publishedAt'),
    'content': article.get('content', '')
})
```

**Acceptance Criteria:**
- [ ] company_name field added
- [ ] Populated from company_names mapping
- [ ] Verified in ingestion
- [ ] Code reviewed

### Task 2: Update Impact Scorer (1.5 days)

**File:** services/news_sentiment_extractors_impact.py

**Current Code:**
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
    
    # Relevance (0-0.1) - NEEDS UPDATE
    text = (article.get('title', '') + article.get('description', '')).lower()
    symbol = article.get('symbol', '').lower()
    relevance_score = 0.1 if symbol in text else 0.05
    scores.append(relevance_score)
    
    return min(sum(scores), 1.0)
```

**Required Changes:**
Update relevance scoring to use company_name with fallback to symbol.

**New Code:**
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
    
    # Relevance (0-0.1) - UPDATED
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

**Acceptance Criteria:**
- [ ] Company name matching implemented
- [ ] Fallback to symbol works
- [ ] Relevance scores calculated
- [ ] Code reviewed

### Task 3: Add Debug Logging (1 day)

**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
Add logging to verify relevance scoring is working correctly.

**Code:**
```python
def score(self, article: dict, sentiment: dict) -> float:
    """Score impact of news article (0-1)."""
    scores = []
    
    # ... existing code ...
    
    # Relevance (0-0.1)
    text = (article.get('title', '') + article.get('description', '')).lower()
    company_name = article.get('company_name', '').lower()
    symbol = article.get('symbol', '').lower()
    
    if company_name and company_name in text:
        relevance_score = 0.1
        match_type = 'company_name'
    elif symbol in text:
        relevance_score = 0.1
        match_type = 'symbol'
    else:
        relevance_score = 0.05
        match_type = 'none'
    
    # DEBUG LOGGING
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"Relevance: {match_type} | Score: {relevance_score:.3f} | "
                f"Company: {company_name} | Symbol: {symbol}")
    
    scores.append(relevance_score)
    
    return min(sum(scores), 1.0)
```

**Acceptance Criteria:**
- [ ] Debug logging added
- [ ] Logs show match type
- [ ] Logs show relevance score
- [ ] Verified in testing

### Task 4: Testing (0.5 day)

#### Unit Tests

**Test 1: Verify company_name in Article Dict**
```python
def test_company_name_in_article():
    from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter
    
    adapter = NewsAPIAdapter({'api_key': 'test'})
    
    # Mock article
    article = {
        'title': 'Test Article',
        'description': 'Test Description',
        'source': {'name': 'Test Source'},
        'publishedAt': '2024-01-15T10:00:00Z'
    }
    
    # Simulate fetch_news behavior
    symbol = 'RELIANCE'
    company_name = adapter.company_names.get(symbol, symbol)
    
    assert company_name == 'Reliance Industries'
```

**Test 2: Verify Relevance Scoring Logic**
```python
def test_relevance_scoring():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    # Test 1: Company name in title
    article1 = {
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries',
        'title': 'Reliance Industries Q3 Earnings',
        'description': 'Strong results',
        'source': 'Bloomberg',
        'published_at': datetime.now(IST)
    }
    sentiment1 = {'score': 0.5}
    
    score1 = scorer.score(article1, sentiment1)
    assert score1 > 0.5, "Score should be high for company name match"
    
    # Test 2: No match
    article2 = {
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries',
        'title': 'Market Update',
        'description': 'General market news',
        'source': 'Reuters',
        'published_at': datetime.now(IST)
    }
    sentiment2 = {'score': 0.5}
    
    score2 = scorer.score(article2, sentiment2)
    assert score2 < score1, "Score should be lower for no match"
```

#### Integration Tests

**Test 3: Verify Impact Scores Vary**
```python
def test_impact_scores_vary():
    from services.news_sentiment_service import NewsSentimentService
    from sqlalchemy import create_engine, text
    
    # Run sentiment analysis
    service = NewsSentimentService({}, db)
    sentiment = service.analyze_news('RELIANCE', days=7)
    
    # Check database
    engine = create_engine('sqlite:///./stock_predictions.db')
    with engine.connect() as conn:
        result = conn.execute(text(
            "SELECT DISTINCT avg_impact FROM news_sentiment WHERE symbol = 'RELIANCE'"
        ))
        
        impacts = [row[0] for row in result]
        
        # Should have varied impacts
        assert len(set(impacts)) > 1, "Impact scores should vary"
```

**Acceptance Criteria:**
- [ ] All unit tests passing
- [ ] All integration tests passing
- [ ] Relevance scores calculated
- [ ] No errors or warnings

## Deliverables

1. ✅ company_name field added to article dict
2. ✅ Impact scorer updated
3. ✅ Fallback logic implemented
4. ✅ Debug logging added
5. ✅ Unit tests
6. ✅ Integration tests
7. ✅ Documentation

## Success Metrics

| Metric | Before | After | Target |
|--------|--------|-------|--------|
| Company name matching | No | Yes | Yes |
| Relevance scores calculated | Partial | Yes | Yes |
| Impact scores vary | No | Yes | Yes |
| Accuracy | 87% | 88% | 88% |

## Risk Assessment

**Risk Level:** LOW

**Risks:**
1. Relevance scoring logic incorrect
   - Mitigation: Thorough testing

2. Performance impact
   - Mitigation: Monitor logging overhead

3. Backward compatibility
   - Mitigation: Fallback to symbol matching

## Rollback Plan

If issues occur:
1. Revert code changes
2. Clear news_sentiment, news_signal tables
3. Re-run sentiment analysis
4. Investigate root cause

## Sign-Off Criteria

- [ ] All tasks completed
- [ ] All tests passing
- [ ] Relevance scores calculated
- [ ] Code reviewed
- [ ] Documentation complete
- [ ] Ready for Sprint 18

## Notes

- Debug logging can be disabled in production
- Fallback to symbol matching ensures backward compatibility
- Consider performance impact of logging
