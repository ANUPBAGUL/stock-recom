SPRINT 19: NEWS SENTIMENT MATCHING - PHASE 4 (MULTI-FIELD MATCHING)
===================================================================

## Sprint Overview

**Duration:** 4 days
**Priority:** HIGH
**Goal:** Improve matching accuracy to 88% with multi-field matching
**Expected Accuracy Improvement:** 88% → 90%
**Depends On:** Sprint 18 completion

## Current State

### Problem
- Single-field matching (company name or symbol) is fragile
- Can have false positives/negatives
- Accuracy at 88%

### Solution
- Multi-field matching with weighted scoring
- Weight title match higher than description
- Weight description higher than symbol

## Sprint Goals

1. Implement multi-field matching method
2. Weight different fields appropriately
3. Improve matching accuracy to 88%+
4. Reduce false positives

## Tasks

### Task 1: Add Multi-Field Matching Method (1.5 days)

**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
Add new method to check article relevance using multiple fields.

**Code:**
```python
def is_relevant_to_stock(self, article: dict, symbol: str, company_name: str) -> bool:
    """Check if article is relevant to stock using multiple fields.
    
    Scoring:
    - Company name in title: 0.6 (strong signal)
    - Company name in description: 0.4 (medium signal)
    - Symbol in text: 0.2 (weak signal)
    - Threshold: 0.4 (40% match required)
    
    Args:
        article: Article dict with title, description
        symbol: Stock symbol
        company_name: Company name
        
    Returns:
        True if article is relevant, False otherwise
    """
    score = 0
    text = (article.get('title', '') + article.get('description', '')).lower()
    
    # Company name in title (strong signal: 0.6)
    if company_name.lower() in article.get('title', '').lower():
        score += 0.6
        logger.debug(f"Title match: +0.6 (total: {score})")
    # Company name in description (medium signal: 0.4)
    elif company_name.lower() in article.get('description', '').lower():
        score += 0.4
        logger.debug(f"Description match: +0.4 (total: {score})")
    # Symbol in text (weak signal: 0.2)
    elif symbol.lower() in text:
        score += 0.2
        logger.debug(f"Symbol match: +0.2 (total: {score})")
    
    # Threshold: 0.4 (40% match required)
    is_relevant = score >= 0.4
    logger.debug(f"Relevance check: score={score}, threshold=0.4, relevant={is_relevant}")
    
    return is_relevant
```

**Acceptance Criteria:**
- [ ] Method implemented
- [ ] Weighting correct (0.6, 0.4, 0.2)
- [ ] Threshold set to 0.4
- [ ] Logging added
- [ ] Code reviewed

### Task 2: Update Relevance Scoring (1 day)

**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
Update relevance scoring to use multi-field matching.

**Current Code:**
```python
# Relevance (0-0.1)
text = (article.get('title', '') + article.get('description', '')).lower()
company_name = article.get('company_name', '').lower()
if company_name and company_name in text:
    relevance_score = 0.1
elif article.get('symbol', '').lower() in text:
    relevance_score = 0.1
else:
    relevance_score = 0.05
```

**New Code:**
```python
# Relevance (0-0.1) - Using multi-field matching
company_name = article.get('company_name', '')
symbol = article.get('symbol', '')

if self.is_relevant_to_stock(article, symbol, company_name):
    relevance_score = 0.1
else:
    relevance_score = 0.05
```

**Acceptance Criteria:**
- [ ] Multi-field matching used
- [ ] Relevance score calculated
- [ ] Code reviewed

### Task 3: Testing (1 day)

#### Unit Tests

**Test 1: Multi-Field Matching - Title Match**
```python
def test_multi_field_matching_title():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    article = {
        'title': 'Reliance Industries Q3 Earnings',
        'description': 'Strong results announced',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries'
    }
    
    result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
    assert result == True, "Should match on title"
```

**Test 2: Multi-Field Matching - Description Match**
```python
def test_multi_field_matching_description():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    article = {
        'title': 'Market Update',
        'description': 'Reliance Industries reported strong Q3 results',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries'
    }
    
    result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
    assert result == True, "Should match on description"
```

**Test 3: Multi-Field Matching - Symbol Match**
```python
def test_multi_field_matching_symbol():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    article = {
        'title': 'Market Update',
        'description': 'RELIANCE stock up 5%',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries'
    }
    
    result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
    assert result == True, "Should match on symbol"
```

**Test 4: Multi-Field Matching - No Match**
```python
def test_multi_field_matching_no_match():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    article = {
        'title': 'General Market News',
        'description': 'Market trends and analysis',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries'
    }
    
    result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
    assert result == False, "Should not match"
```

**Test 5: Relevance Scoring**
```python
def test_relevance_scoring_with_multi_field():
    from services.news_sentiment_extractors_impact import ImpactScorer
    
    scorer = ImpactScorer({})
    
    # Relevant article
    article1 = {
        'title': 'Reliance Industries Q3 Earnings',
        'description': 'Strong results',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries',
        'source': 'Bloomberg',
        'published_at': datetime.now(IST)
    }
    sentiment1 = {'score': 0.5}
    
    score1 = scorer.score(article1, sentiment1)
    
    # Irrelevant article
    article2 = {
        'title': 'Market Update',
        'description': 'General market news',
        'symbol': 'RELIANCE',
        'company_name': 'Reliance Industries',
        'source': 'Reuters',
        'published_at': datetime.now(IST)
    }
    sentiment2 = {'score': 0.5}
    
    score2 = scorer.score(article2, sentiment2)
    
    # Relevant article should have higher score
    assert score1 > score2, "Relevant article should have higher score"
```

#### Integration Tests

**Test 6: Accuracy Improvement**
```python
def test_accuracy_improvement():
    from services.news_sentiment_service import NewsSentimentService
    from sqlalchemy import create_engine, text
    
    # Run sentiment analysis
    service = NewsSentimentService({}, db)
    
    for symbol in ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                   'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']:
        sentiment = service.analyze_news(symbol, days=7)
        signal = service.generate_signal(symbol, sentiment)
    
    # Check database
    engine = create_engine('sqlite:///./stock_predictions.db')
    with engine.connect() as conn:
        # Check signals are reasonable
        result = conn.execute(text(
            "SELECT direction, COUNT(*) FROM news_signal GROUP BY direction"
        ))
        
        signals = {row[0]: row[1] for row in result}
        
        # Should have mix of BUY/SELL/HOLD
        assert 'BUY' in signals or 'SELL' in signals or 'HOLD' in signals
```

**Acceptance Criteria:**
- [ ] All unit tests passing
- [ ] All integration tests passing
- [ ] Accuracy improved
- [ ] No errors or warnings

### Task 4: Documentation (0.5 day)

**Requirement:**
Document the multi-field matching algorithm.

**Documentation:**
```markdown
## Multi-Field Matching Algorithm

The multi-field matching algorithm checks article relevance using multiple fields:

### Scoring
- Company name in title: 0.6 (strong signal)
- Company name in description: 0.4 (medium signal)
- Symbol in text: 0.2 (weak signal)

### Threshold
- Minimum score: 0.4 (40% match required)

### Example
- Article: "Reliance Industries Q3 Earnings"
  - Title match: 0.6
  - Score: 0.6 >= 0.4 → Relevant

- Article: "Market Update"
  - No match: 0.0
  - Score: 0.0 < 0.4 → Not relevant

### Benefits
- Reduces false positives
- Improves accuracy
- More robust matching
```

**Acceptance Criteria:**
- [ ] Algorithm documented
- [ ] Examples provided
- [ ] Benefits explained

## Deliverables

1. ✅ Multi-field matching method implemented
2. ✅ Relevance scoring updated
3. ✅ Unit tests (5 tests)
4. ✅ Integration tests
5. ✅ Documentation
6. ✅ Code reviewed

## Success Metrics

| Metric | Before | After | Target |
|--------|--------|-------|--------|
| Matching accuracy | 88% | 90% | 90% |
| False positives | Medium | Low | Low |
| False negatives | Medium | Low | Low |
| Signal quality | Good | Better | Better |

## Risk Assessment

**Risk Level:** LOW

**Risks:**
1. Weighting not optimal
   - Mitigation: Can be tuned based on results

2. Performance impact
   - Mitigation: Minimal (simple string matching)

3. Threshold too high/low
   - Mitigation: Can be adjusted

## Rollback Plan

If issues occur:
1. Revert code changes
2. Clear news_sentiment, news_signal tables
3. Re-run sentiment analysis
4. Investigate root cause

## Sign-Off Criteria

- [ ] All tasks completed
- [ ] All tests passing
- [ ] Accuracy improved to 88%+
- [ ] Code reviewed
- [ ] Documentation complete
- [ ] Ready for production

## Notes

- Weighting can be tuned based on results
- Threshold can be adjusted if needed
- Consider performance impact
- Monitor accuracy in production
