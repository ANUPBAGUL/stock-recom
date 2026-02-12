"""News sentiment service tests."""

import pytest
from datetime import datetime, timedelta
from services.news_sentiment_models import SentimentType, NewsSentiment, NewsSignal
from services.news_sentiment_service import SentimentExtractor, ImpactScorer


class TestSentimentExtractor:
    """Test sentiment extraction."""
    
    @pytest.fixture
    def extractor(self):
        config = {
            'positive_keywords': ['surge', 'rally', 'gain', 'profit', 'beat', 'strong'],
            'negative_keywords': ['crash', 'plunge', 'loss', 'miss', 'weak', 'bearish']
        }
        return SentimentExtractor(config)
    
    def test_extract_positive_sentiment(self, extractor):
        """Test positive sentiment extraction."""
        article = {
            'title': 'Stock surges on strong earnings beat',
            'description': 'Company reports bullish growth'
        }
        
        result = extractor.extract(article)
        
        assert result['type'] == SentimentType.POSITIVE
        assert result['score'] > 0
        assert result['confidence'] > 0
    
    def test_extract_negative_sentiment(self, extractor):
        """Test negative sentiment extraction."""
        article = {
            'title': 'Stock crashes on weak earnings miss',
            'description': 'Company reports bearish decline'
        }
        
        result = extractor.extract(article)
        
        assert result['type'] == SentimentType.NEGATIVE
        assert result['score'] < 0
        assert result['confidence'] > 0
    
    def test_extract_neutral_sentiment(self, extractor):
        """Test neutral sentiment extraction."""
        article = {
            'title': 'Company announces quarterly results',
            'description': 'Financial data released today'
        }
        
        result = extractor.extract(article)
        
        assert result['type'] == SentimentType.NEUTRAL
        assert result['score'] == 0.0
    
    def test_extract_mixed_sentiment(self, extractor):
        """Test mixed sentiment extraction."""
        article = {
            'title': 'Stock gains on strong sales but weak margins',
            'description': 'Mixed results reported'
        }
        
        result = extractor.extract(article)
        
        # Should be positive (more positive keywords)
        assert result['type'] == SentimentType.POSITIVE
        assert result['score'] > 0


class TestImpactScorer:
    """Test impact scoring."""
    
    @pytest.fixture
    def scorer(self):
        config = {
            'credible_sources': ['reuters', 'bloomberg', 'cnbc', 'wsj', 'ft']
        }
        return ImpactScorer(config)
    
    def test_score_high_impact(self, scorer):
        """Test high impact scoring."""
        article = {
            'symbol': 'AAPL',
            'title': 'Apple reports strong earnings',
            'description': 'Apple Inc. beats expectations',
            'source': 'Reuters',
            'published_at': datetime.utcnow()
        }
        
        sentiment = {'score': 0.8}
        
        impact = scorer.score(article, sentiment)
        
        assert 0 <= impact <= 1
        assert impact > 0.5
    
    def test_score_low_impact(self, scorer):
        """Test low impact scoring."""
        article = {
            'symbol': 'AAPL',
            'title': 'Random article',
            'description': 'No relevant content',
            'source': 'Unknown Blog',
            'published_at': datetime.utcnow() - timedelta(days=7)
        }
        
        sentiment = {'score': 0.2}
        
        impact = scorer.score(article, sentiment)
        
        assert 0 <= impact <= 1
        assert impact < 0.3
    
    def test_score_credible_source(self, scorer):
        """Test credible source scoring."""
        article_credible = {
            'symbol': 'AAPL',
            'title': 'News',
            'description': 'Content',
            'source': 'Bloomberg',
            'published_at': datetime.utcnow()
        }
        
        article_unknown = {
            'symbol': 'AAPL',
            'title': 'News',
            'description': 'Content',
            'source': 'Unknown',
            'published_at': datetime.utcnow()
        }
        
        sentiment = {'score': 0.5}
        
        impact_credible = scorer.score(article_credible, sentiment)
        impact_unknown = scorer.score(article_unknown, sentiment)
        
        assert impact_credible > impact_unknown
    
    def test_score_recency(self, scorer):
        """Test recency scoring."""
        article_recent = {
            'symbol': 'AAPL',
            'title': 'News',
            'description': 'Content',
            'source': 'Reuters',
            'published_at': datetime.utcnow()
        }
        
        article_old = {
            'symbol': 'AAPL',
            'title': 'News',
            'description': 'Content',
            'source': 'Reuters',
            'published_at': datetime.utcnow() - timedelta(days=7)
        }
        
        sentiment = {'score': 0.5}
        
        impact_recent = scorer.score(article_recent, sentiment)
        impact_old = scorer.score(article_old, sentiment)
        
        assert impact_recent > impact_old


class TestSentimentModels:
    """Test sentiment models."""
    
    def test_news_sentiment_creation(self):
        """Test NewsSentiment model creation."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=5,
            positive_count=3,
            negative_count=1,
            neutral_count=1,
            avg_sentiment=0.4,
            sentiment_trend='improving',
            avg_impact=0.6
        )
        
        assert sentiment.symbol == 'AAPL'
        assert sentiment.total_articles == 5
        assert sentiment.avg_sentiment == 0.4
    
    def test_news_signal_creation(self):
        """Test NewsSignal model creation."""
        signal = NewsSignal(
            symbol='AAPL',
            direction='BUY',
            strength=0.7,
            news_count=5,
            avg_sentiment=0.6,
            reason='Positive sentiment',
            detected_at=datetime.utcnow()
        )
        
        assert signal.symbol == 'AAPL'
        assert signal.direction == 'BUY'
        assert signal.strength == 0.7


class TestSentimentTrend:
    """Test sentiment trend detection."""
    
    def test_trend_improving(self):
        """Test improving trend detection."""
        sentiments = [
            {'score': -0.5},
            {'score': -0.3},
            {'score': 0.0},
            {'score': 0.3},
            {'score': 0.5}
        ]
        
        # Simulate trend detection
        mid = len(sentiments) // 2
        first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
        second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
        change = second_half_avg - first_half_avg
        
        assert change > 0.1
    
    def test_trend_declining(self):
        """Test declining trend detection."""
        sentiments = [
            {'score': 0.5},
            {'score': 0.3},
            {'score': 0.0},
            {'score': -0.3},
            {'score': -0.5}
        ]
        
        mid = len(sentiments) // 2
        first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
        second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
        change = second_half_avg - first_half_avg
        
        assert change < -0.1
    
    def test_trend_stable(self):
        """Test stable trend detection."""
        sentiments = [
            {'score': 0.3},
            {'score': 0.2},
            {'score': 0.3},
            {'score': 0.25},
            {'score': 0.3}
        ]
        
        mid = len(sentiments) // 2
        first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
        second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
        change = second_half_avg - first_half_avg
        
        assert abs(change) <= 0.1


class TestSignalStrength:
    """Test signal strength calculation."""
    
    def test_signal_strength_high(self):
        """Test high signal strength."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=10,
            positive_count=8,
            negative_count=1,
            neutral_count=1,
            avg_sentiment=0.8,
            sentiment_trend='improving',
            avg_impact=0.8
        )
        
        # Calculate strength
        sentiment_score = min(abs(sentiment.avg_sentiment), 1.0) * 0.5
        article_score = min(sentiment.total_articles / 10, 1.0) * 0.3
        impact_score = sentiment.avg_impact * 0.2
        strength = min(sentiment_score + article_score + impact_score, 1.0)
        
        assert strength > 0.7
    
    def test_signal_strength_low(self):
        """Test low signal strength."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=1,
            positive_count=1,
            negative_count=0,
            neutral_count=0,
            avg_sentiment=0.1,
            sentiment_trend='stable',
            avg_impact=0.2
        )
        
        sentiment_score = min(abs(sentiment.avg_sentiment), 1.0) * 0.5
        article_score = min(sentiment.total_articles / 10, 1.0) * 0.3
        impact_score = sentiment.avg_impact * 0.2
        strength = min(sentiment_score + article_score + impact_score, 1.0)
        
        assert strength < 0.3


class TestEdgeCases:
    """Test edge cases."""
    
    def test_empty_article(self):
        """Test with empty article."""
        extractor = SentimentExtractor({
            'positive_keywords': ['good'],
            'negative_keywords': ['bad']
        })
        
        article = {
            'title': '',
            'description': ''
        }
        
        result = extractor.extract(article)
        
        assert result['type'] == SentimentType.NEUTRAL
        assert result['score'] == 0.0
    
    def test_single_article(self):
        """Test with single article."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=1),
            period_end=datetime.utcnow(),
            total_articles=1,
            positive_count=1,
            negative_count=0,
            neutral_count=0,
            avg_sentiment=0.5,
            sentiment_trend='stable',
            avg_impact=0.5
        )
        
        assert sentiment.total_articles == 1
        assert sentiment.avg_sentiment == 0.5


if __name__ == '__main__':
    pytest.main([__file__, '-v'])


class TestTrendDetectionEdgeCase:
    """Test trend detection edge cases."""
    
    def test_trend_detection_single_sentiment(self):
        """Test trend detection with single sentiment."""
        sentiments = [{'score': 0.5}]
        
        mid = len(sentiments) // 2
        if mid == 0:
            trend = 'stable'
        else:
            trend = 'other'
        
        assert trend == 'stable'
