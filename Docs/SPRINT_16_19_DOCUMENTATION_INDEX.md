SPRINT 16-19: NEWS SENTIMENT MATCHING - COMPLETE DOCUMENTATION
==============================================================

## Overview

This document provides an index of all sprint documentation for the News Sentiment Matching improvement initiative (Sprints 16-19).

## Sprint Summary

| Sprint | Phase | Duration | Priority | Accuracy | Status |
|--------|-------|----------|----------|----------|--------|
| 16 | Expand Company Name Mapping | 3 days | CRITICAL | 85%→87% | Planned |
| 17 | Fix Symbol Matching | 4 days | CRITICAL | 87%→88% | Planned |
| 18 | Debug Impact Scores | 5 days | CRITICAL | 88% | Planned |
| 19 | Multi-Field Matching | 4 days | HIGH | 88%→90% | Planned |

**Total Duration:** 16 days (3-4 weeks)
**Total Effort:** ~6 hours coding + 2 hours testing per sprint
**Expected Final Accuracy:** 88-90%

## Documentation Files

### 1. Main Sprint Plan
**File:** SPRINT_16_17_18_19_PLAN.md
**Contents:**
- Overview of all 4 sprints
- Objectives and deliverables for each sprint
- Success criteria
- Files to modify
- Testing plans
- Overall summary table
- Key milestones
- Success metrics
- Dependencies

**Use When:** Need overview of entire initiative

### 2. Specification Document
**File:** NEWS_SENTIMENT_MATCHING_SPEC.md
**Contents:**
- Problem statement
- Solution architecture (4 phases)
- Detailed requirements for each sprint
- Testing requirements
- Success criteria
- Acceptance criteria
- Timeline
- Risk assessment
- Rollback plan

**Use When:** Need detailed requirements and specifications

### 3. Sprint 16 Detailed Document
**File:** SPRINT_16_DETAILED.md
**Contents:**
- Sprint overview
- Current state and problems
- Sprint goals
- 4 tasks with detailed instructions
- Unit tests
- Integration tests
- Deliverables
- Success metrics
- Risk assessment
- Rollback plan
- Sign-off criteria

**Use When:** Implementing Sprint 16

### 4. Sprint 17 Detailed Document
**File:** SPRINT_17_DETAILED.md
**Contents:**
- Sprint overview
- Current state and problems
- Sprint goals
- 4 tasks with detailed instructions
- Code examples
- Unit tests
- Integration tests
- Deliverables
- Success metrics
- Risk assessment
- Rollback plan
- Sign-off criteria

**Use When:** Implementing Sprint 17

### 5. Sprint 18 Detailed Document
**File:** SPRINT_18_DETAILED.md
**Contents:**
- Sprint overview
- Current state and problems
- Sprint goals
- 5 tasks with detailed instructions
- Debug logging code
- Investigation steps
- Root cause analysis
- Fix implementation
- Verification steps
- Deliverables
- Success metrics
- Risk assessment
- Rollback plan
- Sign-off criteria

**Use When:** Implementing Sprint 18

### 6. Sprint 19 Detailed Document
**File:** SPRINT_19_DETAILED.md
**Contents:**
- Sprint overview
- Current state and problems
- Sprint goals
- 4 tasks with detailed instructions
- Multi-field matching algorithm
- Code examples
- 6 unit tests
- Integration tests
- Documentation
- Deliverables
- Success metrics
- Risk assessment
- Rollback plan
- Sign-off criteria

**Use When:** Implementing Sprint 19

## Quick Navigation

### For Project Managers
1. Read: SPRINT_16_17_18_19_PLAN.md (overview)
2. Reference: NEWS_SENTIMENT_MATCHING_SPEC.md (requirements)
3. Track: Success metrics in each sprint document

### For Developers
1. Read: NEWS_SENTIMENT_MATCHING_SPEC.md (requirements)
2. Read: Relevant sprint detailed document (SPRINT_16/17/18/19_DETAILED.md)
3. Follow: Step-by-step tasks
4. Run: Unit and integration tests
5. Verify: Success criteria

### For QA/Testing
1. Read: NEWS_SENTIMENT_MATCHING_SPEC.md (testing requirements)
2. Read: Relevant sprint detailed document (testing section)
3. Execute: Unit tests
4. Execute: Integration tests
5. Verify: Success metrics

### For DevOps/Deployment
1. Read: SPRINT_16_17_18_19_PLAN.md (timeline)
2. Reference: Rollback plan in each sprint document
3. Monitor: Success metrics
4. Prepare: Deployment steps

## Key Milestones

### Sprint 16 (3 days)
- **Goal:** Fix uneven article distribution
- **Deliverable:** Expanded company_names mapping
- **Success:** SBIN: 3→40, BAJAJFINSV: 0→40 articles
- **Accuracy:** 85% → 87%

### Sprint 17 (4 days)
- **Goal:** Improve relevance scoring
- **Deliverable:** company_name field in article dict
- **Success:** Relevance scores calculated correctly
- **Accuracy:** 87% → 88%

### Sprint 18 (5 days)
- **Goal:** Fix impact score calculation
- **Deliverable:** Debug and fix impact scores
- **Success:** Impact scores vary (not all 0.500)
- **Accuracy:** 88% (maintained)

### Sprint 19 (4 days)
- **Goal:** Improve matching accuracy
- **Deliverable:** Multi-field matching algorithm
- **Success:** Accuracy improved to 88%+
- **Accuracy:** 88% → 90%

## Files to Modify

### Sprint 16
- `services/ingestion/sources/newsapi_adapter.py` (expand mapping)
- `main.py` (verify ingestion list)

### Sprint 17
- `services/ingestion/sources/newsapi_adapter.py` (add company_name)
- `services/news_sentiment_extractors_impact.py` (update relevance scoring)

### Sprint 18
- `services/news_sentiment_extractors_impact.py` (add debug logging)
- `services/news_sentiment_service.py` (verify aggregation)

### Sprint 19
- `services/news_sentiment_extractors_impact.py` (add multi-field matching)

## Testing Strategy

### Unit Tests
- Sprint 16: 2 tests (mapping completeness, ingestion list)
- Sprint 17: 2 tests (company_name, relevance scoring)
- Sprint 18: 1 test (impact calculation)
- Sprint 19: 5 tests (multi-field matching, relevance scoring)

### Integration Tests
- Sprint 16: 1 test (even distribution)
- Sprint 17: 1 test (impact scores vary)
- Sprint 18: 1 test (aggregation)
- Sprint 19: 1 test (accuracy improvement)

**Total Tests:** 14 unit tests + 4 integration tests

## Success Criteria

### Overall
- [ ] All 4 sprints completed
- [ ] All requirements met
- [ ] All tests passing (18 total)
- [ ] Accuracy improved to 88%+
- [ ] Documentation complete
- [ ] Code reviewed
- [ ] Ready for production

### Per Sprint
- Sprint 16: Even article distribution
- Sprint 17: Relevance scores calculated
- Sprint 18: Impact scores vary
- Sprint 19: Accuracy improved to 88%+

## Risk Assessment

| Sprint | Risk Level | Mitigation |
|--------|-----------|-----------|
| 16 | LOW | Simple mapping addition |
| 17 | LOW | Backward compatible changes |
| 18 | MEDIUM | Debug logging, careful investigation |
| 19 | LOW | Well-defined algorithm |

## Timeline

```
Week 1:
  Day 1-3: Sprint 16 (Expand Mapping)
  Day 4-7: Sprint 17 (Fix Symbol Matching)

Week 2:
  Day 8-12: Sprint 18 (Debug Impact Scores)
  Day 13-16: Sprint 19 (Multi-Field Matching)
```

**Total Duration:** 16 days (3-4 weeks)

## Effort Breakdown

| Sprint | Coding | Testing | Debugging | Documentation | Total |
|--------|--------|---------|-----------|----------------|-------|
| 16 | 1.5 hrs | 1 hr | 0.5 hrs | 0.5 hrs | 3.5 hrs |
| 17 | 1.5 hrs | 1 hr | 0.5 hrs | 0.5 hrs | 3.5 hrs |
| 18 | 1 hr | 1 hr | 2 hrs | 0.5 hrs | 4.5 hrs |
| 19 | 1.5 hrs | 1.5 hrs | 0.5 hrs | 0.5 hrs | 4 hrs |
| **Total** | **5.5 hrs** | **4.5 hrs** | **3.5 hrs** | **2 hrs** | **15.5 hrs** |

## Expected Results

### Before Implementation
- SBIN: 3 articles
- BAJAJFINSV: 0 articles
- Impact scores: all 0.500
- Matching accuracy: 85%

### After Implementation
- SBIN: ~40 articles
- BAJAJFINSV: ~40 articles
- Impact scores: varied (0.25-0.95)
- Matching accuracy: 88-90%

## Rollback Plan

If critical issues occur:
1. Revert code changes
2. Clear affected database tables
3. Re-run ingestion/analysis
4. Investigate root cause
5. Plan corrective action

## Next Steps

1. **Review:** Read SPRINT_16_17_18_19_PLAN.md
2. **Approve:** Get stakeholder approval
3. **Plan:** Schedule sprints
4. **Execute:** Start Sprint 16
5. **Monitor:** Track progress and metrics
6. **Verify:** Confirm success criteria met
7. **Deploy:** Release to production

## Contact & Support

For questions or issues:
1. Refer to relevant sprint detailed document
2. Check NEWS_SENTIMENT_MATCHING_SPEC.md
3. Review code examples in sprint documents
4. Check testing section for validation

## Document Versions

- Version 1.0: Initial creation
- Last Updated: [Current Date]
- Status: Ready for implementation

## Appendix

### A. Company Name Mapping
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

### B. Multi-Field Matching Weights
- Title match: 0.6 (strong signal)
- Description match: 0.4 (medium signal)
- Symbol match: 0.2 (weak signal)
- Threshold: 0.4 (40% match required)

### C. Impact Score Components
- Sentiment strength: 0-0.4
- Source credibility: 0-0.3
- Recency: 0-0.2
- Relevance: 0-0.1
- Total: 0-1.0
