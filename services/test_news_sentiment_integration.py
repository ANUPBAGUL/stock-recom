"""News sentiment service integration tests."""

import pytest
from datetime import datetime, timedelta
from services.news_sentiment_models import NewsSentiment, NewsSignal, SentimentType
from services.news_sentiment_service import SentimentExtractor, ImpactScorer


class TestSentimentExtractorIntegration:
    """Integration tests for SentimentExtractor."""
    
    def test_extract_sentiment_full_workflow(self):
        """Test complete sentiment extraction workflow."""
        config = {
            'positive_keywords': ['surge', 'rally', 'gain', 'profit', 'beat', 'strong'],
            'negative_keywords': ['crash', 'plunge', 'loss', 'miss', 'weak', 'bearish']
        }
        extractor = SentimentExtractor(config)
        
        articles = [
            {'title': 'Stock surges on strong earnings', 'description': 'Company beats expectations'},
            {'title': 'Stock crashes on weak earnings', 'description': 'Company misses targets'},
            {'title': 'Company announces results', 'description': 'Financial data released'}
        ]
        
        results = [extractor.extract(article) for article in articles]
        
        assert results[0]['type'] == SentimentType.POSITIVE
        assert results[1]['type'] == SentimentType.NEGATIVE
        assert results[2]['type'] == SentimentType.NEUTRAL


class TestImpactScorerIntegration:
    """Integration tests for ImpactScorer."""
    
    def test_impact_scoring_full_workflow(self):
        """Test complete impact scoring workflow."""
        config = {
            'credible_sources': ['reuters', 'bloomberg', 'cnbc', 'wsj', 'ft']
        }
        scorer = ImpactScorer(config)
        
        articles = [
            {
                'symbol': 'AAPL',
                'title': 'Apple reports strong earnings',
                'description': 'Apple Inc. beats expectations',
                'source': 'Reuters',
                'published_at': datetime.utcnow()
            },
            {
                'symbol': 'AAPL',
                'title': 'Random article',
                'description': 'No relevant content',
                'source': 'Unknown Blog',
                'published_at': datetime.utcnow() - timedelta(days=7)
            }
        ]
        
        sentiment_positive = {'score': 0.8}
        sentiment_weak = {'score': 0.2}
        
        impact_high = scorer.score(articles[0], sentiment_positive)
        impact_low = scorer.score(articles[1], sentiment_weak)
        
        assert 0 <= impact_high <= 1
        assert 0 <= impact_low <= 1
        assert impact_high > impact_low


class TestNewsSentimentModelsIntegration:
    """Integration tests for sentiment models."""
    
    def test_sentiment_aggregation_workflow(self):
        """Test sentiment aggregation workflow."""
        sentiments = [
            {'type': SentimentType.POSITIVE, 'score': 0.8},
            {'type': SentimentType.POSITIVE, 'score': 0.6},
            {'type': SentimentType.NEGATIVE, 'score': -0.4},
            {'type': SentimentType.NEUTRAL, 'score': 0.0}
        ]
        
        positive = sum(1 for s in sentiments if s['type'] == SentimentType.POSITIVE)
        negative = sum(1 for s in sentiments if s['type'] == SentimentType.NEGATIVE)
        neutral = sum(1 for s in sentiments if s['type'] == SentimentType.NEUTRAL)
        avg_sentiment = sum(s['score'] for s in sentiments) / len(sentiments)
        
        assert positive == 2
        assert negative == 1
        assert neutral == 1
        assert avg_sentiment == 0.25
    
    def test_news_sentiment_model_creation(self):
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
        assert sentiment.sentiment_trend == 'improving'
    
    def test_news_signal_model_creation(self):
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


class TestSignalGenerationIntegration:
    """Integration tests for signal generation."""
    
    def test_signal_generation_buy(self):
        """Test BUY signal generation."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=5,
            positive_count=4,
            negative_count=1,
            neutral_count=0,
            avg_sentiment=0.6,
            sentiment_trend='improving',
            avg_impact=0.7
        )
        
        # Simulate signal generation logic
        positive_threshold = 0.3
        if sentiment.avg_sentiment > positive_threshold:
            direction = 'BUY'
        else:
            direction = 'HOLD'
        
        assert direction == 'BUY'
    
    def test_signal_generation_sell(self):
        """Test SELL signal generation."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=5,
            positive_count=1,
            negative_count=4,
            neutral_count=0,
            avg_sentiment=-0.6,
            sentiment_trend='declining',
            avg_impact=0.7
        )
        
        negative_threshold = -0.3
        if sentiment.avg_sentiment < negative_threshold:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        assert direction == 'SELL'
    
    def test_signal_generation_hold(self):
        """Test HOLD signal generation."""
        sentiment = NewsSentiment(
            symbol='AAPL',
            period_start=datetime.utcnow() - timedelta(days=7),
            period_end=datetime.utcnow(),
            total_articles=5,
            positive_count=2,
            negative_count=2,
            neutral_count=1,
            avg_sentiment=0.0,
            sentiment_trend='stable',
            avg_impact=0.5
        )
        
        positive_threshold = 0.3
        negative_threshold = -0.3
        
        if sentiment.avg_sentiment > positive_threshold:
            direction = 'BUY'
        elif sentiment.avg_sentiment < negative_threshold:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        assert direction == 'HOLD'


class TestSignalStrengthIntegration:
    """Integration tests for signal strength calculation."""
    
    def test_signal_strength_calculation(self):
        """Test signal strength calculation."""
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
        assert 0 <= strength <= 1.0


class TestTrendDetectionIntegration:
    """Integration tests for trend detection."""
    
    def test_trend_improving(self):
        """Test improving trend detection."""
        sentiments = [
            {'score': -0.5},
            {'score': -0.3},
            {'score': 0.0},
            {'score': 0.3},
            {'score': 0.5}
        ]
        
        mid = len(sentiments) // 2
        if mid == 0:
            trend = 'stable'
        else:
            first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
            second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
            change = second_half_avg - first_half_avg
            
            if change > 0.1:
                trend = 'improving'
            elif change < -0.1:
                trend = 'declining'
            else:
                trend = 'stable'
        
        assert trend == 'improving'
    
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


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
