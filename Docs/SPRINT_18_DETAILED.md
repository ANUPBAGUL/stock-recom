SPRINT 18: NEWS SENTIMENT MATCHING - PHASE 3 (DEBUG IMPACT SCORES)
==================================================================

## Sprint Overview

**Duration:** 5 days
**Priority:** CRITICAL
**Goal:** Fix impact score calculation (all currently 0.500)
**Expected Accuracy Improvement:** 88% (maintained)
**Depends On:** Sprint 17 completion

## Current State

### Problem
- All news_sentiment records show avg_impact = 0.500 (exactly)
- Should vary based on article quality, source, recency
- Affects signal strength calculation

### Root Cause
- Unknown: Could be calculation, persistence, or aggregation issue

## Sprint Goals

1. Investigate why all impact scores are 0.500
2. Identify root cause
3. Fix the issue
4. Verify impact scores vary

## Tasks

### Task 1: Add Debug Logging (1 day)

**File:** services/news_sentiment_extractors_impact.py

**Requirement:**
Add comprehensive logging to track impact score calculation.

**Code:**
```python
import logging

logger = logging.getLogger(__name__)

class ImpactScorer:
    def score(self, article: dict, sentiment: dict) -> float:
        """Score impact of news article (0-1)."""
        scores = []
        
        # Sentiment strength (0-0.4)
        sentiment_strength = abs(sentiment['score']) * 0.4
        scores.append(sentiment_strength)
        logger.debug(f"Sentiment strength: {sentiment_strength:.3f}")
        
        # Source credibility (0-0.3)
        source = article.get('source', '').lower()
        source_score = 0.3 if any(s in source for s in self.credible_sources) else 0.1
        scores.append(source_score)
        logger.debug(f"Source score: {source_score:.3f} (source: {source})")
        
        # Recency (0-0.2)
        pub_time = article['published_at']
        if pub_time.tzinfo is None:
            pub_time = pub_time.replace(tzinfo=IST)
        age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
        recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
        scores.append(recency_score)
        logger.debug(f"Recency score: {recency_score:.3f} (age: {age_hours:.1f} hours)")
        
        # Relevance (0-0.1)
        text = (article.get('title', '') + article.get('description', '')).lower()
        company_name = article.get('company_name', '').lower()
        if company_name and company_name in text:
            relevance_score = 0.1
        elif article.get('symbol', '').lower() in text:
            relevance_score = 0.1
        else:
            relevance_score = 0.05
        scores.append(relevance_score)
        logger.debug(f"Relevance score: {relevance_score:.3f}")
        
        total = min(sum(scores), 1.0)
        logger.debug(f"Total impact score: {total:.3f} (components: {scores})")
        
        return total
```

**Acceptance Criteria:**
- [ ] Debug logging added
- [ ] All components logged
- [ ] Total score logged
- [ ] Logs verified in testing

### Task 2: Run Sentiment Analysis with Logging (1 day)

**Requirement:**
Run sentiment analysis and capture logs to identify issue.

**Steps:**
1. Enable debug logging
2. Run sentiment analysis for one stock
3. Capture logs
4. Analyze log output
5. Identify pattern

**Test Script:**
```python
import logging
logging.basicConfig(level=logging.DEBUG)

from services.news_sentiment_service import NewsSentimentService
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('sqlite:///./stock_predictions.db')
Session = sessionmaker(bind=engine)
db = Session()

service = NewsSentimentService({}, db)
sentiment = service.analyze_news('RELIANCE', days=7)

print(f"Sentiment: {sentiment}")
print(f"Avg Impact: {sentiment.avg_impact}")
```

**Expected Output:**
- Logs showing impact score calculation for each article
- Logs showing aggregation
- Identify if all scores are 0.500 or if aggregation is wrong

**Acceptance Criteria:**
- [ ] Logs captured
- [ ] Pattern identified
- [ ] Root cause identified

### Task 3: Investigate Root Cause (1.5 days)

**Possible Causes:**

**Cause 1: Impact scorer not called**
- Check if impact_scorer.score() is being called
- Add logging to verify

**Cause 2: Result not persisted**
- Check if impact_score is stored in article dict
- Verify in news_sentiment_service.py

**Cause 3: Aggregation wrong**
- Check aggregation logic
- Verify avg_impact calculation

**Cause 4: Default value used**
- Check if 0.500 is hardcoded somewhere
- Search codebase for 0.500

**Investigation Steps:**

```python
# Step 1: Check if impact_scorer is called
# Add logging in news_sentiment_service.py
def analyze_news(self, symbol: str, days: int = 7):
    news_items = self.repo.get_recent_news(symbol, days=days)
    
    for i, item in enumerate(news_items[:len(sentiments)]):
        impact = self.impact_scorer.score(item, sentiments[i])
        news_items[i]['impact_score'] = impact
        logger.debug(f"Article {i}: impact_score = {impact}")
    
    # Step 2: Check aggregation
    avg_impact = sum(item.get('impact_score', 0.5) for item in news_items) / len(news_items)
    logger.debug(f"Aggregated avg_impact: {avg_impact}")

# Step 3: Check database
# Query: SELECT avg_impact FROM news_sentiment LIMIT 1
```

**Acceptance Criteria:**
- [ ] Root cause identified
- [ ] Issue documented
- [ ] Solution planned

### Task 4: Fix the Issue (1 day)

**Based on root cause, implement fix:**

**If Cause 1 (not called):**
- Verify impact_scorer is instantiated
- Verify score() method is called

**If Cause 2 (not persisted):**
- Ensure impact_score is stored in article dict
- Verify in news_sentiment_service.py

**If Cause 3 (aggregation wrong):**
- Fix aggregation logic
- Verify calculation

**If Cause 4 (default value):**
- Remove hardcoded 0.500
- Use calculated value

**Example Fix (if aggregation issue):**
```python
# Before (wrong)
avg_impact = sum(item.get('impact_score', 0.5) for item in news_items) / len(news_items)

# After (correct)
impact_scores = [item.get('impact_score', 0.5) for item in news_items]
avg_impact = sum(impact_scores) / len(impact_scores) if impact_scores else 0.5
```

**Acceptance Criteria:**
- [ ] Fix implemented
- [ ] Code reviewed
- [ ] Tested locally

### Task 5: Verify Results (0.5 day)

**Requirement:**
Verify that impact scores now vary.

**Verification Steps:**

1. Clear news_sentiment table
2. Run sentiment analysis
3. Check database

**Verification Query:**
```sql
SELECT symbol, avg_impact FROM news_sentiment ORDER BY symbol;
```

**Expected Result:**
- Impact scores vary (not all 0.500)
- Different values for different stocks
- Values between 0.25 and 0.95

**Acceptance Criteria:**
- [ ] Impact scores vary
- [ ] Not all 0.500
- [ ] Database shows varied values
- [ ] Verified and documented

## Deliverables

1. ✅ Debug logging added
2. ✅ Root cause identified
3. ✅ Issue fixed
4. ✅ Verification completed
5. ✅ Documentation

## Success Metrics

| Metric | Before | After | Target |
|--------|--------|-------|--------|
| avg_impact values | all 0.500 | varied | varied |
| Min impact | 0.500 | 0.25 | 0.25+ |
| Max impact | 0.500 | 0.95 | 0.95- |
| Accuracy | 88% | 88% | 88% |

## Risk Assessment

**Risk Level:** MEDIUM

**Risks:**
1. Root cause not found
   - Mitigation: Systematic investigation

2. Fix breaks something
   - Mitigation: Thorough testing

3. Performance impact
   - Mitigation: Monitor performance

## Rollback Plan

If issues occur:
1. Revert code changes
2. Clear news_sentiment, news_signal tables
3. Re-run sentiment analysis
4. Investigate further

## Sign-Off Criteria

- [ ] Root cause identified
- [ ] Issue fixed
- [ ] Impact scores vary
- [ ] Code reviewed
- [ ] Documentation complete
- [ ] Ready for Sprint 19

## Notes

- Debug logging can be disabled after verification
- Consider performance impact of logging
- Document root cause for future reference
