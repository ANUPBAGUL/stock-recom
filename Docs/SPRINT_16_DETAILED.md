SPRINT 16: NEWS SENTIMENT MATCHING - PHASE 1 (EXPAND COMPANY NAME MAPPING)
==========================================================================

## Sprint Overview

**Duration:** 3 days
**Priority:** CRITICAL
**Goal:** Fix uneven article distribution by expanding company name mapping
**Expected Accuracy Improvement:** 85% → 87%

## Current State

### Problem
- SBIN: only 3 articles (vs 50 for others)
- BAJAJFINSV: 0 articles
- Uneven news coverage across stocks

### Root Cause
- Incomplete company_names mapping in newsapi_adapter.py
- Missing stocks: SBIN, BAJAJFINSV, ICICIBANK

## Sprint Goals

1. Expand company_names dictionary with all 10 stocks
2. Verify ingestion list matches mapping
3. Re-ingest news for all stocks
4. Achieve even article distribution (±5 articles per stock)

## Tasks

### Task 1: Expand company_names Dictionary (1 day)

**File:** services/ingestion/sources/newsapi_adapter.py

**Current Code:**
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

**Required Changes:**
1. Add SBIN: 'State Bank of India'
2. Add BAJAJFINSV: 'Bajaj Finserv'
3. Fix ICICIBANK: 'ICICI Bank' (verify mapping name)

**New Code:**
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
- [ ] Code reviewed and approved

### Task 2: Verify Ingestion List (0.5 day)

**File:** main.py

**Requirement:**
Verify that the ingestion list matches the company_names mapping.

**Current Ingestion List:**
```python
indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']
```

**Verification Steps:**
1. Check all stocks in ingestion list have mappings
2. Check no unmapped stocks in ingestion list
3. Check all 10 stocks present

**Acceptance Criteria:**
- [ ] Ingestion list matches mapping
- [ ] No unmapped stocks
- [ ] All 10 stocks present
- [ ] Verified and documented

### Task 3: Re-ingest News (1 day)

**Requirement:**
Clear news_raw table and re-run ingestion with expanded mapping.

**Steps:**
1. Backup current database
2. Clear news_raw table
3. Clear news_sentiment table
4. Clear news_signal table
5. Re-run ingestion for all stocks
6. Verify article distribution

**Verification Queries:**
```sql
SELECT symbol, COUNT(*) as count FROM news_raw GROUP BY symbol ORDER BY count DESC;
```

**Expected Result:**
- WIPRO: ~40 articles
- RELIANCE: ~40 articles
- INFY: ~40 articles
- HDFC: ~40 articles
- MARUTI: ~40 articles
- TCS: ~40 articles
- LT: ~40 articles
- SBIN: ~40 articles (was 3)
- BAJAJFINSV: ~40 articles (was 0)
- ICICIBANK: ~40 articles

**Acceptance Criteria:**
- [ ] SBIN has ~40 articles
- [ ] BAJAJFINSV has ~40 articles
- [ ] Distribution even (±5 articles)
- [ ] All stocks have articles
- [ ] Database verified

### Task 4: Testing (0.5 day)

#### Unit Tests

**Test 1: Verify company_names Dictionary**
```python
def test_company_names_complete():
    from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter
    adapter = NewsAPIAdapter({})
    
    required_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                       'ICICIBANK', 'AXIS', 'MARUTI', 'BAJAJFINSV', 'SBIN', 'LT']
    
    for stock in required_stocks:
        assert stock in adapter.company_names, f"Missing mapping for {stock}"
```

**Test 2: Verify Ingestion List Matches Mapping**
```python
def test_ingestion_list_matches_mapping():
    from main import start_indian_market_ingestion
    from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter
    
    adapter = NewsAPIAdapter({})
    ingestion_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                        'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']
    
    for stock in ingestion_stocks:
        assert stock in adapter.company_names, f"Stock {stock} not in mapping"
```

#### Integration Tests

**Test 3: Verify Even Article Distribution**
```python
def test_even_article_distribution():
    from sqlalchemy import create_engine, text
    
    engine = create_engine('sqlite:///./stock_predictions.db')
    
    with engine.connect() as conn:
        result = conn.execute(text(
            "SELECT symbol, COUNT(*) as count FROM news_raw GROUP BY symbol"
        ))
        
        counts = {row[0]: row[1] for row in result}
        
        # Check all stocks have articles
        assert len(counts) == 10, f"Expected 10 stocks, got {len(counts)}"
        
        # Check distribution is even (±5 articles)
        avg_count = sum(counts.values()) / len(counts)
        for symbol, count in counts.items():
            assert abs(count - avg_count) <= 5, \
                f"Stock {symbol} has {count} articles, expected ~{avg_count}"
```

**Acceptance Criteria:**
- [ ] All unit tests passing
- [ ] All integration tests passing
- [ ] Article distribution verified
- [ ] No errors or warnings

## Deliverables

1. ✅ Expanded company_names dictionary
2. ✅ Verified ingestion list
3. ✅ Re-ingested news for all stocks
4. ✅ Unit tests
5. ✅ Integration tests
6. ✅ Verification queries
7. ✅ Documentation

## Success Metrics

| Metric | Before | After | Target |
|--------|--------|-------|--------|
| SBIN articles | 3 | 40 | 40 |
| BAJAJFINSV articles | 0 | 40 | 40 |
| Total articles | 308 | 400 | 400 |
| Distribution variance | High | Low | ±5 |
| Accuracy | 85% | 87% | 87% |

## Risk Assessment

**Risk Level:** LOW

**Risks:**
1. Mapping names incorrect
   - Mitigation: Verify with NewsAPI documentation

2. Ingestion fails for new stocks
   - Mitigation: Test with each stock individually

3. Database issues
   - Mitigation: Backup before clearing

## Rollback Plan

If issues occur:
1. Restore database backup
2. Revert code changes
3. Investigate root cause
4. Re-plan sprint

## Sign-Off Criteria

- [ ] All tasks completed
- [ ] All tests passing
- [ ] Article distribution even
- [ ] Code reviewed
- [ ] Documentation complete
- [ ] Ready for Sprint 17

## Notes

- ICICIBANK vs ICICI: Verify which symbol is used in ingestion list
- NewsAPI may have rate limits: Consider batch ingestion
- Database backup recommended before clearing tables
