"""News sentiment service."""

from datetime import datetime, timedelta
from common.base_service import BaseService
from services.news_sentiment_models import NewsItem, NewsSentiment, NewsSignal, SentimentType
from services.news_sentiment_repository import NewsRepository


class SentimentExtractor:
    """Extracts sentiment from news articles."""
    
    def __init__(self, config: dict):
        self.positive_keywords = config.get('positive_keywords', [
            'surge', 'rally', 'gain', 'profit', 'beat', 'strong',
            'bullish', 'upgrade', 'outperform', 'growth', 'success'
        ])
        self.negative_keywords = config.get('negative_keywords', [
            'crash', 'plunge', 'loss', 'miss', 'weak', 'bearish',
            'downgrade', 'underperform', 'decline', 'failure', 'risk'
        ])
    
    def extract(self, article: dict) -> dict:
        """Extract sentiment from article."""
        text = (article.get('title', '') + ' ' + article.get('description', '')).lower()
        
        positive_count = sum(1 for kw in self.positive_keywords if kw in text)
        negative_count = sum(1 for kw in self.negative_keywords if kw in text)
        
        if positive_count > negative_count:
            sentiment_type = SentimentType.POSITIVE
            score = min(positive_count / 5, 1.0)
        elif negative_count > positive_count:
            sentiment_type = SentimentType.NEGATIVE
            score = -min(negative_count / 5, 1.0)
        else:
            sentiment_type = SentimentType.NEUTRAL
            score = 0.0
        
        total_keywords = positive_count + negative_count
        confidence = min(total_keywords / 3, 1.0)
        
        return {
            'type': sentiment_type,
            'score': score,
            'confidence': confidence
        }


class ImpactScorer:
    """Scores impact of news on stock."""
    
    def __init__(self, config: dict):
        self.credible_sources = config.get('credible_sources', [
            'reuters', 'bloomberg', 'cnbc', 'wsj', 'ft'
        ])
    
    def score(self, article: dict, sentiment: dict) -> float:
        """Score impact of news article (0-1)."""
        scores = []
        
        # Sentiment strength (0-0.4)
        sentiment_strength = abs(sentiment['score']) * 0.4
        scores.append(sentiment_strength)
        
        # Source credibility (0-0.3)
        source = article.get('source', '').lower()
        source_score = 0.3 if any(s in source for s in self.credible_sources) else 0.1
        scores.append(source_score)
        
        # Recency (0-0.2)
        age_hours = (datetime.utcnow() - article['published_at']).total_seconds() / 3600
        recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
        scores.append(recency_score)
        
        # Relevance (0-0.1)
        text = (article.get('title', '') + article.get('description', '')).lower()
        symbol = article.get('symbol', '').lower()
        relevance_score = 0.1 if symbol in text else 0.05
        scores.append(relevance_score)
        
        return min(sum(scores), 1.0)


class NewsSentimentService(BaseService):
    """Analyzes news sentiment and generates signals."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = NewsRepository(db)
        
        self.sentiment_extractor = SentimentExtractor(config.get('sentiment_extraction', {}))
        self.impact_scorer = ImpactScorer(config.get('impact_scoring', {}))
        
        self.positive_threshold = config.get('signal_generation', {}).get('positive_threshold', 0.3)
        self.negative_threshold = config.get('signal_generation', {}).get('negative_threshold', -0.3)
        self.min_articles = config.get('signal_generation', {}).get('min_articles_for_signal', 3)
    
    def analyze_news(self, symbol: str, days: int = 7) -> NewsSentiment | None:
        """Analyze news sentiment for symbol."""
        try:
            self.metrics.increment("analyze_attempts")
            
            # Fetch recent news
            news_items = self.repo.get_recent_news(symbol, days=days)
            if not news_items:
                self.logger.warning("No news found", extra={"symbol": symbol})
                return None
            
            # Extract sentiment
            sentiments = []
            for item in news_items:
                sentiment = self.sentiment_extractor.extract(item)
                sentiments.append(sentiment)
            
            # Score impact
            for i, item in enumerate(news_items):
                impact = self.impact_scorer.score(item, sentiments[i])
                news_items[i]['impact_score'] = impact
            
            # Aggregate metrics
            positive = sum(1 for s in sentiments if s['type'] == SentimentType.POSITIVE)
            negative = sum(1 for s in sentiments if s['type'] == SentimentType.NEGATIVE)
            neutral = sum(1 for s in sentiments if s['type'] == SentimentType.NEUTRAL)
            
            avg_sentiment = sum(s['score'] for s in sentiments) / len(sentiments)
            avg_impact = sum(item['impact_score'] for item in news_items) / len(news_items)
            
            # Detect trend
            trend = self._detect_sentiment_trend(sentiments)
            
            # Create sentiment object
            sentiment_obj = NewsSentiment(
                symbol=symbol,
                period_start=datetime.utcnow() - timedelta(days=days),
                period_end=datetime.utcnow(),
                total_articles=len(news_items),
                positive_count=positive,
                negative_count=negative,
                neutral_count=neutral,
                avg_sentiment=avg_sentiment,
                sentiment_trend=trend,
                avg_impact=avg_impact
            )
            
            # Persist
            self.repo.insert_sentiment(sentiment_obj)
            
            self.metrics.increment("analyze_success")
            self.logger.info("News analyzed", extra={
                "symbol": symbol,
                "articles": len(news_items),
                "avg_sentiment": f"{avg_sentiment:.3f}",
                "trend": trend
            })
            
            return sentiment_obj
            
        except Exception as e:
            self.logger.error("News analysis failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("analyze_errors")
            return None
    
    def generate_signal(self, symbol: str) -> NewsSignal | None:
        """Generate trading signal based on news sentiment."""
        try:
            self.metrics.increment("signal_attempts")
            
            # Get latest sentiment
            sentiment = self.repo.get_latest_sentiment(symbol)
            if not sentiment:
                return None
            
            # Check if sentiment is strong enough
            if sentiment.total_articles < self.min_articles:
                return None
            
            # Determine direction
            if sentiment.avg_sentiment > self.positive_threshold:
                direction = 'BUY'
            elif sentiment.avg_sentiment < self.negative_threshold:
                direction = 'SELL'
            else:
                direction = 'HOLD'
            
            # Calculate strength
            strength = self._calculate_signal_strength(sentiment)
            
            # Generate signal
            signal = NewsSignal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                news_count=sentiment.total_articles,
                avg_sentiment=sentiment.avg_sentiment,
                reason=self._generate_reason(sentiment),
                detected_at=datetime.utcnow()
            )
            
            # Persist
            self.repo.insert_news_signal(signal)
            
            self.metrics.increment("signal_generated")
            self.logger.info("News signal generated", extra={
                "symbol": symbol,
                "direction": direction,
                "strength": f"{strength:.3f}"
            })
            
            return signal
            
        except Exception as e:
            self.logger.error("Signal generation failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("signal_errors")
            return None
    
    def _detect_sentiment_trend(self, sentiments: list) -> str:
        """Detect if sentiment is improving, declining, or stable."""
        if len(sentiments) < 2:
            return 'stable'
        
        mid = len(sentiments) // 2
        first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
        second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
        
        change = second_half_avg - first_half_avg
        
        if change > 0.1:
            return 'improving'
        elif change < -0.1:
            return 'declining'
        else:
            return 'stable'
    
    def _calculate_signal_strength(self, sentiment: NewsSentiment) -> float:
        """Calculate signal strength (0-1)."""
        sentiment_score = min(abs(sentiment.avg_sentiment), 1.0) * 0.5
        article_score = min(sentiment.total_articles / 10, 1.0) * 0.3
        impact_score = sentiment.avg_impact * 0.2
        
        return min(sentiment_score + article_score + impact_score, 1.0)
    
    def _generate_reason(self, sentiment: NewsSentiment) -> str:
        """Generate human-readable reason."""
        if sentiment.avg_sentiment > self.positive_threshold:
            return f"Positive sentiment ({sentiment.positive_count} positive articles)"
        elif sentiment.avg_sentiment < self.negative_threshold:
            return f"Negative sentiment ({sentiment.negative_count} negative articles)"
        else:
            return f"Mixed sentiment ({sentiment.positive_count} positive, {sentiment.negative_count} negative)"
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'analyze_attempts': self.metrics.get('analyze_attempts', 0),
            'analyze_success': self.metrics.get('analyze_success', 0),
            'analyze_errors': self.metrics.get('analyze_errors', 0),
            'signal_attempts': self.metrics.get('signal_attempts', 0),
            'signal_generated': self.metrics.get('signal_generated', 0),
            'signal_errors': self.metrics.get('signal_errors', 0)
        }
