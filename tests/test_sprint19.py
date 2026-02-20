"""Sprint 19 Unit Tests: Multi-Field Matching"""

import pytest
from datetime import datetime, timezone, timedelta
from services.news_sentiment_extractors_impact import ImpactScorer

IST = timezone(timedelta(hours=5, minutes=30))


class TestMultiFieldMatching:
    """Test multi-field matching algorithm"""
    
    def test_title_match(self):
        """Test matching when company name is in title"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Strong results',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        
        result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
        assert result == True
    
    def test_description_match(self):
        """Test matching when company name is in description"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'Reliance Industries reported strong Q3 results',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        
        result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
        assert result == True
    
    def test_symbol_match(self):
        """Test matching when symbol is in text"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'RELIANCE stock up 5%',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        
        result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
        assert result == True
    
    def test_no_match(self):
        """Test when no match found"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'General Market News',
            'description': 'Market trends and analysis',
            'source': 'Reuters',
            'published_at': datetime.now(IST)
        }
        
        result = scorer.is_relevant_to_stock(article, 'RELIANCE', 'Reliance Industries')
        assert result == False
    
    def test_relevance_score_with_match(self):
        """Test relevance score when match found"""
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
        
        # Should have 0.1 relevance score
        assert score > 0.5
    
    def test_relevance_score_without_match(self):
        """Test relevance score when no match found"""
        scorer = ImpactScorer({})
        
        article = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'General Market News',
            'description': 'Market trends',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        sentiment = {'score': 0.5}
        
        score = scorer.score(article, sentiment)
        
        # Should have 0.05 relevance score
        assert score < 0.5


class TestWeightingLogic:
    """Test weighting logic for multi-field matching"""
    
    def test_title_weight_higher_than_description(self):
        """Test that title match has higher weight than description"""
        scorer = ImpactScorer({})
        
        # Title match
        article_title = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Results',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        
        # Description match
        article_desc = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'Reliance Industries reported results',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        
        sentiment = {'score': 0.5}
        
        score_title = scorer.score(article_title, sentiment)
        score_desc = scorer.score(article_desc, sentiment)
        
        # Title match should have higher score
        assert score_title > score_desc
    
    def test_description_weight_higher_than_symbol(self):
        """Test that description match has higher weight than symbol"""
        scorer = ImpactScorer({})
        
        # Description match
        article_desc = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'Reliance Industries reported results',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        
        # Symbol match
        article_symbol = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'RELIANCE stock up',
            'source': 'Unknown',
            'published_at': datetime.now(IST)
        }
        
        sentiment = {'score': 0.5}
        
        score_desc = scorer.score(article_desc, sentiment)
        score_symbol = scorer.score(article_symbol, sentiment)
        
        # Description match should have higher score
        assert score_desc > score_symbol


class TestAccuracyImprovement:
    """Test accuracy improvement with multi-field matching"""
    
    def test_different_articles_different_scores(self):
        """Test that different articles produce different scores"""
        scorer = ImpactScorer({})
        
        sentiment = {'score': 0.5}
        
        # Good match, credible source, fresh
        article_good = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Industries Q3 Earnings',
            'description': 'Strong results',
            'source': 'Bloomberg',
            'published_at': datetime.now(IST)
        }
        score_good = scorer.score(article_good, sentiment)
        
        # No match, non-credible source, old
        article_bad = {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Market Update',
            'description': 'General news',
            'source': 'Unknown Blog',
            'published_at': datetime.now(IST) - timedelta(days=2)
        }
        score_bad = scorer.score(article_bad, sentiment)
        
        # Good article should have higher score
        assert score_good > score_bad
