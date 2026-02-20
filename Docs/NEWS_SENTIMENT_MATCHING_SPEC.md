NEWS SENTIMENT MATCHING SPECIFICATION
=====================================

## Overview

This specification defines the requirements for improving stock-to-news matching accuracy in the News Sentiment & Impact Service. The solution is implemented across 4 sprints (16-19) with incremental improvements.

## Problem Statement

Current Issues:
1. Incomplete company name mapping (SBIN: 3 articles, BAJAJFINSV: 0 articles)
2. Impact scores not calculated (all 0.500)
3. Symbol matching fragile (searches for symbol instead of company name)

Current Accuracy: 85%
Target Accuracy: 88-90%

## Solution Architecture

### Phase 1: Expand Company Name Mapping (Sprint 16)
**Objective:** Fix uneven article distribution

**Changes:**
- Expand company_names dictionary in newsapi_adapter.py
- Add missing stocks: SBIN, BAJAJFINSV, ICICIBANK
- Verify ingestion list matches mapping

**Expected Result:**
- SBIN: 3 → 40 articles
- BAJAJFINSV: 0 → 40 articles
- Even distribution across all stocks

**Accuracy Improvement:** 85% → 87%

### Phase 2: Fix Symbol Matching (Sprint 17)
**Objective:** Improve relevance scoring

**Changes:**
- Add company_name field to article dict
- Update impact scorer to use company_name
- Add fallback to symbol matching

**Expected Result:**
- Company name matching works
- Relevance scores calculated correctly
- Impact scores vary

**Accuracy Improvement:** 87% → 88%

### Phase 3: Debug Impact Scores (Sprint 18)
**Objective:** Fix impact score calculation

**Changes:**
- Add debug logging to impact_scorer
- Investigate why all scores are 0.500
- Fix calculation/persistence/aggregation

**Expected Result:**
- Impact scores vary (0.25-0.95)
- Aggregation correct
- Database shows varied values

**Accuracy Improvement:** 88% (maintained)

### Phase 4: Multi-Field Matching (Sprint 19)
**Objective:** Improve matching accuracy

**Changes:**
- Add multi-field matching logic
- Weight title, description, symbol
- Improve relevance scoring

**Expected Result:**
- Matching accuracy: 88%
- False positives reduced
- Better signal quality

**Accuracy Improvement:** 88% → 90%

## Detailed Requirements

### Sprint 16: Expand Company Name Mapping

#### Requirement 16.1: Expand company_names Dictionary
**File:** services/ingestion/sources/newsapi_adapter.py

**Current:**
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

**Required:**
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

**Acceptance Criteria:**
- [ ] All 10 stocks have mappings
- [ ] SBIN mapping added
- [ ] BAJAJFINSV mapping added
- [ ] ICICIBANK mapping verified

#### Requirement 16.2: Verify Ingestion List
**File:** main.py

**Requirement:**
- Verify ingestion list matches company_names mapping
- All stocks in ingestion list have mappings
- No unmapped stocks in ingestion

**Acceptance Criteria:**
- [ ] Ingestion list matches mapping
- [ ] No unmapped stocks
- [ ] All 10 stocks present

#### Requirement 16.3: Re-ingest News
**Requirement:**
- Clear news_raw table
- Re-run ingestion with expanded mapping
- Verify even article distribution

**Acceptance Criteria:**
- [ ] SBIN has ~40 articles
- [ ] BAJAJFINSV has ~40 articles
- [ ] Distribution even (±5 articles)

### Sprint 17: Fix Symbol Matching

#### Requirement 17.1: Add company_name to Article Dict
**File:** services/ingestion/sources/newsapi_adapter.py

**Current:**
```python
articles.append({
    'symbol': symbol,
    'title': article.get('title', ''),
    'description': article.get('description', ''),
    ...
})
```

**Required:**
```python
articles.append({
    'symbol': symbol,
    'company_name': company_names.get(symbol, symbol),
    'title': article.get('title', ''),
    'description': article.get('description', ''),
    ...
})
```

**Acceptance Criteria:**
- [ ] company_name field added
- [ ] Populated from mapping
- [ ] Verified in ingestion

#### Requirement 17.2: Update Impact Scorer
**File:** services/news_sentiment_extractors_impact.py

**Current:**
```python
symbol = article.get('symbol', '').lower()
relevance_score = 0.1 if symbol in text else 0.05
```

**Required:**
```python
company_name = article.get('company_name', '').lower()
if company_name and company_name in text:
    relevance_score = 0.1
elif article.get('symbol', '').lower() in text:
    relevance_score = 0.1
else:
    relevance_score = 0.05
```

**Acceptance Criteria:**
- [ ] Company name matching works
- [ ] Fallback to symbol works
- [ ] Relevance scores calculated

### Sprint 18: Debug Impact Scores

#### Requirement 18.1: Add Debug Logging
**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
- Log each component (sentiment, source, recency, relevance)
- Log total impact score
- Identify calculation issues

**Acceptance Criteria:**
- [ ] Debug logging added
- [ ] Components logged
- [ ] Total score logged

#### Requirement 18.2: Fix Impact Calculation
**Requirement:**
- Verify impact_scorer.score() is called
- Verify result is persisted
- Verify aggregation is correct
- Fix any issues found

**Acceptance Criteria:**
- [ ] Root cause identified
- [ ] Calculation fixed
- [ ] Persistence verified
- [ ] Aggregation correct

#### Requirement 18.3: Verify Results
**Requirement:**
- Run sentiment analysis
- Check database for varied scores
- Verify avg_impact values vary

**Acceptance Criteria:**
- [ ] Impact scores vary
- [ ] Not all 0.500
- [ ] Database shows varied values

### Sprint 19: Multi-Field Matching

#### Requirement 19.1: Add Multi-Field Matching Method
**File:** services/news_sentiment_extractors_impact.py

**Required:**
```python
def is_relevant_to_stock(self, article, symbol, company_name):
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

**Acceptance Criteria:**
- [ ] Method implemented
- [ ] Weighting correct
- [ ] Threshold set to 0.4

#### Requirement 19.2: Update Relevance Scoring
**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
- Use multi-field matching for relevance
- Calculate relevance score (0-0.1)
- Improve accuracy

**Acceptance Criteria:**
- [ ] Multi-field matching used
- [ ] Relevance score calculated
- [ ] Accuracy improved to 88%

## Testing Requirements

### Unit Tests

#### Sprint 16
- Test company_names dictionary completeness
- Test all stocks have mappings
- Test ingestion list matches mapping

#### Sprint 17
- Test company_name in article dict
- Test relevance scoring logic
- Test fallback to symbol

#### Sprint 18
- Test impact calculation components
- Test aggregation logic
- Test database persistence

#### Sprint 19
- Test multi-field matching
- Test weighting logic
- Test accuracy improvement

### Integration Tests

#### Sprint 16
- Ingest news for all stocks
- Verify even distribution
- Check database

#### Sprint 17
- Verify company_name matching
- Verify impact scores vary
- Check sentiment analysis

#### Sprint 18
- Verify aggregation
- Check database values
- Verify signal generation

#### Sprint 19
- Verify accuracy improvement
- Check false positives
- Verify signal quality

## Success Criteria

### Sprint 16
- [ ] All 10 stocks have mappings
- [ ] SBIN: 3 → 40 articles
- [ ] BAJAJFINSV: 0 → 40 articles
- [ ] Distribution even (±5 articles)
- [ ] All tests passing

### Sprint 17
- [ ] company_name in article dict
- [ ] Impact scorer updated
- [ ] Relevance scores calculated
- [ ] Fallback logic works
- [ ] All tests passing

### Sprint 18
- [ ] Root cause identified
- [ ] Impact scores calculated
- [ ] Scores vary (not all 0.500)
- [ ] Aggregation correct
- [ ] All tests passing

### Sprint 19
- [ ] Multi-field matching implemented
- [ ] Weighting logic correct
- [ ] Accuracy improved to 88%
- [ ] False positives reduced
- [ ] All tests passing

## Acceptance Criteria

### Overall
- [ ] All 4 sprints completed
- [ ] All requirements met
- [ ] All tests passing
- [ ] Accuracy improved to 88%
- [ ] Documentation complete

## Timeline

| Sprint | Phase | Duration | Start | End |
|--------|-------|----------|-------|-----|
| 16 | Expand Mapping | 3 days | Day 1 | Day 3 |
| 17 | Fix Symbol Matching | 4 days | Day 4 | Day 7 |
| 18 | Debug Impact Scores | 5 days | Day 8 | Day 12 |
| 19 | Multi-Field Matching | 4 days | Day 13 | Day 16 |

**Total Duration:** 16 days (3-4 weeks)

## Risk Assessment

### Sprint 16
- Risk: LOW
- Mitigation: Simple mapping addition

### Sprint 17
- Risk: LOW
- Mitigation: Backward compatible changes

### Sprint 18
- Risk: MEDIUM
- Mitigation: Debug logging, careful investigation

### Sprint 19
- Risk: LOW
- Mitigation: Well-defined algorithm

## Rollback Plan

If issues occur:
1. Revert modified files
2. Clear news_raw, news_sentiment, news_signal tables
3. Re-run ingestion
4. Investigate root cause

## Documentation

- SPRINT_16_17_18_19_PLAN.md (this file)
- IMPLEMENTATION_GUIDE.md (step-by-step)
- CODE_LOCATIONS_REFERENCE.md (file locations)
- Testing guides for each sprint
