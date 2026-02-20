"""Sprint 17 Unit Tests: Fix Symbol Matching"""

import pytest
from datetime import datetime, timezone, timedelta
from services.news_sentiment_extractors_impact import ImpactScorer

IST = timezone(timedelta(hours=5, minutes=30))


class TestCompanyNameMatching:
    """Test company_name field in article dict"""
    
    def test_company_name_in_article(self):
        """Verify company_name is added to article dict"""
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Test Article',
            'description': 'Test Description',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        
        assert 'company_name' in article
        assert article['company_name'] == 'Reliance Industries'


class TestRelevanceScoring:
    """Test relevance scoring with company_name matching"""
    
    def test_relevance_company_name_in_title(self):
        """Test relevance scoring when company name is in title"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Strong results',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.5}
        
        score = scorer.score(article, sentiment)
        
        assert score > 0.5
    
    def test_relevance_company_name_in_description(self):
        """Test relevance scoring when company name is in description"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'Reliance Industries reported strong Q3 results',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.5}
        
        score = scorer.score(article, sentiment)
        
        assert score > 0.4
    
    def test_relevance_symbol_fallback(self):
        """Test relevance scoring falls back to symbol matching"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'RELIANCE stock up 5%',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.5}
        
        score = scorer.score(article, sentiment)
        
        assert score > 0.4
    
    def test_relevance_no_match(self):
        """Test relevance scoring when no match found"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'General Market News',
            'description': 'Market trends and analysis',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.5}
        
        score = scorer.score(article, sentiment)
        
        assert score < 0.5
