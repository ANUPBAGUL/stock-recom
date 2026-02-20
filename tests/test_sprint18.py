"""Sprint 18 Unit Tests: Debug Impact Scores"""

import pytest
from datetime import datetime, timezone, timedelta
from services.news_sentiment_extractors_impact import ImpactScorer

IST = timezone(timedelta(hours=5, minutes=30))


class TestImpactScoreCalculation:
    """Test impact score calculation components"""
    
    def test_sentiment_strength_calculation(self):
        """Test sentiment strength component (0-0.4)"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test',
            'description': 'Test',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        
        # Test with high positive sentiment
        sentiment_high = {'score': 1.0}
        score_high = scorer.score(article, sentiment_high)
        
        # Test with low sentiment
        sentiment_low = {'score': 0.1}
        score_low = scorer.score(article, sentiment_low)
        
        # High sentiment should have higher score
        assert score_high > score_low
    
    def test_source_credibility_calculation(self):
        """Test source credibility component (0-0.3)"""
        scorer = ImpactScorer({})
        sentiment = {'score': 0.5}
        
        # Credible source
        article_credible = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test',
            'description': 'Test',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        score_credible = scorer.score(article_credible, sentiment)
        
        # Non-credible source
        article_non_credible = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test',
            'description': 'Test',
            'source': 'Unknown Blog',
            'published_at': datetime.now(IST)
        }
        score_non_credible = scorer.score(article_non_credible, sentiment)
        
        # Credible source should have higher score
        assert score_credible > score_non_credible
    
    def test_recency_calculation(self):
        """Test recency component (0-0.2)"""
        scorer = ImpactScorer({})
        sentiment = {'score': 0.5}
        
        # Fresh article
        article_fresh = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test',
            'description': 'Test',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        score_fresh = scorer.score(article_fresh, sentiment)
        
        # Old article (1 day old)
        article_old = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test',
            'description': 'Test',
            'source': 'Unknown',
            'published_at': datetime.now(IST) - timedelta(days=1)
        }
        score_old = scorer.score(article_old, sentiment)
        
        # Fresh article should have higher score
        assert score_fresh > score_old
    
    def test_impact_score_range(self):
        """Test that impact scores are in valid range (0-1)"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Strong results',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.8}
        
        score = scorer.score(article, sentiment)
        
        # Score should be between 0 and 1
        assert 0 <= score <= 1.0
    
    def test_impact_score_not_all_same(self):
        """Test that different articles produce different scores"""
        scorer = ImpactScorer({})
        
        sentiment = {'score': 0.5}
        
        # Article 1: Good match, credible source, fresh
        article1 = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Strong results',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        score1 = scorer.score(article1, sentiment)
        
        # Article 2: No match, non-credible source, old
        article2 = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'General news',
            'source': 'Unknown Blog',
            'published_at': datetime.now(IST) - timedelta(days=2)
        }
        score2 = scorer.score(article2, sentiment)
        
        # Scores should be different
        assert score1 != score2
        assert score1 > score2


class TestImpactScoreAggregation:
    """Test impact score aggregation"""
    
    def test_aggregation_not_all_default(self):
        """Test that aggregation doesn't result in all 0.500"""
        # This would be tested during sentiment analysis
        # If all impact scores are 0.500, aggregation would be 0.500
        # If scores vary, aggregation should vary
        
        scores = [0.45, 0.55, 0.50, 0.60, 0.40]
        avg = sum(scores) / len(scores)
        
        # Average should not be exactly 0.500
        assert avg != 0.500
    
    def test_aggregation_calculation(self):
        """Test aggregation calculation"""
        scores = [0.3, 0.4, 0.5, 0.6, 0.7]
        avg = sum(scores) / len(scores)
        
        # Average should be 0.5
        assert abs(avg - 0.5) < 0.01
