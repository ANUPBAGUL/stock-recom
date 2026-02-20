## 🏃 Sprint 16: News Sentiment Matching - Phase 1 (Expand Company Name Mapping)

**Duration:** 3 days
**Priority:** CRITICAL (fixes data coverage)
**Service Type:** Data ingestion enhancement
**Execution:** Immediate
**Reference:** [NEWS_SENTIMENT_MATCHING_SPEC.md](./NEWS_SENTIMENT_MATCHING_SPEC.md)

### Objectives
- Expand company name mapping for all stocks
- Fix uneven article distribution (SBIN: 3→40, BAJAJFINSV: 0→40)
- Ensure all stocks have equal news coverage
- Verify ingestion list matches mapping

### Deliverables
- ✅ **Expanded company_names dictionary** in newsapi_adapter.py
  - Add SBIN: 'State Bank of India'
  - Add BAJAJFINSV: 'Bajaj Finserv'
  - Fix ICICIBANK: 'ICICI Bank'
  - Verify all 10 stocks mapped

- ✅ **Verification script** to check mapping completeness
  - Verify ingestion list matches mapping
  - Check for missing stocks
  - Generate mapping report

- ✅ **Re-ingestion of news** for all stocks
  - Clear news_raw table
  - Re-run ingestion with expanded mapping
  - Verify even article distribution

- ✅ **Testing**
  - Unit tests for company_names dictionary
  - Integration tests for ingestion
  - Verification queries

### Success Criteria
- All 10 stocks have company name mappings
- SBIN has ~40 articles (not 3)
- BAJAJFINSV has ~40 articles (not 0)
- Article distribution is even (±5 articles)
- All tests passing
- Ingestion list matches mapping

### Files to Modify
1. `services/ingestion/sources/newsapi_adapter.py`
   - Expand company_names dictionary
   - Add missing stocks

2. `main.py`
   - Verify ingestion list matches mapping

### Testing Plan
- Unit test: Verify all stocks in ingestion list have mappings
- Integration test: Ingest news for all stocks
- Validation: Check article distribution

### Acceptance Criteria
- [ ] SBIN mapping added
- [ ] BAJAJFINSV mapping added
- [ ] ICICIBANK mapping verified
- [ ] All 10 stocks have mappings
- [ ] News re-ingested for all stocks
- [ ] Article distribution even
- [ ] All tests passing

---

## 🏃 Sprint 17: News Sentiment Matching - Phase 2 (Fix Symbol Matching)

**Duration:** 4 days
**Priority:** CRITICAL (improves accuracy)
**Service Type:** Data processing enhancement
**Execution:** After Sprint 16
**Reference:** [NEWS_SENTIMENT_MATCHING_SPEC.md](./NEWS_SENTIMENT_MATCHING_SPEC.md)

### Objectives
- Store company_name in article dict during ingestion
- Update impact scorer to use company_name for matching
- Add fallback to symbol matching
- Improve relevance scoring accuracy

### Deliverables
- ✅ **Enhanced article dict** in newsapi_adapter.py
  - Add company_name field to article
  - Populate from company_names mapping
  - Verify in ingestion

- ✅ **Updated impact scorer** in impact_scorer.py
  - Search for company_name in article text
  - Add fallback to symbol matching
  - Improve relevance scoring logic

- ✅ **Logging and debugging**
  - Add debug logging to impact_scorer
  - Log relevance score calculation
  - Verify scores are calculated

- ✅ **Testing**
  - Unit tests for company_name matching
  - Unit tests for relevance scoring
  - Integration tests for impact calculation

### Success Criteria
- company_name field added to article dict
- Impact scorer uses company_name for matching
- Fallback to symbol matching works
- Relevance scores calculated correctly
- All tests passing
- Impact scores vary (not all 0.500)

### Files to Modify
1. `services/ingestion/sources/newsapi_adapter.py`
   - Add company_name to article dict

2. `services/news_sentiment_extractors_impact.py`
   - Update relevance scoring logic
   - Add company_name matching
   - Add fallback to symbol

### Testing Plan
- Unit test: Verify company_name in article dict
- Unit test: Verify relevance scoring logic
- Integration test: Verify impact scores vary

### Acceptance Criteria
- [ ] company_name added to article dict
- [ ] Impact scorer updated
- [ ] Relevance scoring improved
- [ ] Fallback logic works
- [ ] Impact scores vary
- [ ] All tests passing

---

## 🏃 Sprint 18: News Sentiment Matching - Phase 3 (Debug Impact Scores)

**Duration:** 5 days
**Priority:** CRITICAL (fixes calculation)
**Service Type:** Debugging and fixing
**Execution:** After Sprint 17
**Reference:** [NEWS_SENTIMENT_MATCHING_SPEC.md](./NEWS_SENTIMENT_MATCHING_SPEC.md)

### Objectives
- Investigate why all impact scores are 0.500
- Fix impact score calculation
- Verify scores vary based on article quality
- Ensure aggregation is correct

### Deliverables
- ✅ **Debug logging** in impact_scorer.py
  - Log each component (sentiment, source, recency, relevance)
  - Log total impact score
  - Identify calculation issues

- ✅ **Root cause analysis**
  - Check if impact_scorer.score() is called
  - Check if result is persisted
  - Check aggregation logic
  - Verify database updates

- ✅ **Fix implementation**
  - Fix calculation if needed
  - Fix persistence if needed
  - Fix aggregation if needed

- ✅ **Verification**
  - Run sentiment analysis
  - Check database for varied scores
  - Verify aggregation is correct

- ✅ **Testing**
  - Unit tests for impact calculation
  - Integration tests for aggregation
  - Database verification queries

### Success Criteria
- Root cause identified
- Impact scores calculated correctly
- Scores vary (not all 0.500)
- Aggregation is correct
- All tests passing
- Database shows varied avg_impact values

### Files to Modify
1. `services/news_sentiment_extractors_impact.py`
   - Add debug logging
   - Fix calculation if needed

2. `services/news_sentiment_service.py`
   - Verify aggregation logic
   - Fix if needed

### Testing Plan
- Unit test: Verify impact calculation components
- Integration test: Verify aggregation
- Database query: Check avg_impact values

### Acceptance Criteria
- [ ] Root cause identified
- [ ] Impact scores calculated
- [ ] Scores vary by article
- [ ] Aggregation correct
- [ ] Database shows varied values
- [ ] All tests passing

---

## 🏃 Sprint 19: News Sentiment Matching - Phase 4 (Multi-Field Matching)

**Duration:** 4 days
**Priority:** HIGH (improves accuracy)
**Service Type:** Algorithm enhancement
**Execution:** After Sprint 18
**Reference:** [NEWS_SENTIMENT_MATCHING_SPEC.md](./NEWS_SENTIMENT_MATCHING_SPEC.md)

### Objectives
- Add multi-field matching logic
- Weight different fields (title, description, symbol)
- Improve matching accuracy to 88%
- Reduce false positives

### Deliverables
- ✅ **Multi-field matching method** in impact_scorer.py
  - Create is_relevant_to_stock() method
  - Weight title match: 0.6
  - Weight description match: 0.4
  - Weight symbol match: 0.2
  - Set threshold: 0.4

- ✅ **Updated relevance scoring**
  - Use multi-field matching
  - Calculate relevance score (0-0.1)
  - Improve accuracy

- ✅ **Testing**
  - Unit tests for multi-field matching
  - Unit tests for weighting logic
  - Integration tests for accuracy

- ✅ **Documentation**
  - Document matching algorithm
  - Document weighting logic
  - Document accuracy improvement

### Success Criteria
- Multi-field matching implemented
- Weighting logic correct
- Matching accuracy improved to 88%
- False positives reduced
- All tests passing
- Documentation complete

### Files to Modify
1. `services/news_sentiment_extractors_impact.py`
   - Add is_relevant_to_stock() method
   - Update relevance scoring
   - Add documentation

### Testing Plan
- Unit test: Verify multi-field matching
- Unit test: Verify weighting logic
- Integration test: Verify accuracy improvement

### Acceptance Criteria
- [ ] Multi-field matching implemented
- [ ] Weighting logic correct
- [ ] Accuracy improved to 88%
- [ ] False positives reduced
- [ ] All tests passing
- [ ] Documentation complete

---

## 📋 Overall Sprint Summary

| Sprint | Phase | Duration | Priority | Accuracy | Status |
|--------|-------|----------|----------|----------|--------|
| 16 | Expand Mapping | 3 days | CRITICAL | 85%→87% | Planned |
| 17 | Fix Symbol Matching | 4 days | CRITICAL | 87%→88% | Planned |
| 18 | Debug Impact Scores | 5 days | CRITICAL | 88% | Planned |
| 19 | Multi-Field Matching | 4 days | HIGH | 88%→90% | Planned |

**Total Duration:** 16 days (3-4 weeks)
**Total Effort:** ~6 hours coding + 2 hours testing per sprint
**Expected Final Accuracy:** 88-90%

---

## 🎯 Key Milestones

- **End of Sprint 16:** Even article distribution (SBIN/BAJAJFINSV fixed)
- **End of Sprint 17:** Company name matching working
- **End of Sprint 18:** Impact scores calculated correctly
- **End of Sprint 19:** Multi-field matching implemented, 88% accuracy achieved

---

## 📊 Success Metrics

### Sprint 16
- SBIN: 3 → 40 articles
- BAJAJFINSV: 0 → 40 articles
- Article distribution: ±5 articles per stock

### Sprint 17
- company_name in article dict: ✓
- Relevance scores calculated: ✓
- Impact scores vary: ✓

### Sprint 18
- avg_impact values varied: ✓
- Aggregation correct: ✓
- Database shows correct values: ✓

### Sprint 19
- Matching accuracy: 88%
- False positives reduced: ✓
- All tests passing: ✓

---

## 🔄 Dependencies

- Sprint 17 depends on Sprint 16 completion
- Sprint 18 depends on Sprint 17 completion
- Sprint 19 depends on Sprint 18 completion

---

## 📝 Documentation

- NEWS_SENTIMENT_MATCHING_SPEC.md (main specification)
- IMPLEMENTATION_GUIDE.md (step-by-step)
- CODE_LOCATIONS_REFERENCE.md (file locations)
- Testing guides for each sprint
