"""News sentiment service."""

from datetime import datetime, timedelta, timezone
from common.base_service import BaseService
from services.news_sentiment_models import NewsItem, NewsSentiment, NewsSignal, SentimentType
from services.news_sentiment_repository import NewsRepository
from services.news_sentiment_extractors_sentiment import SentimentExtractor
from services.news_sentiment_extractors_impact import ImpactScorer
from services.news_sentiment_extractors_signal_generator import SignalGenerator

IST = timezone(timedelta(hours=5, minutes=30))


class NewsSentimentService(BaseService):
    """Analyzes news sentiment and generates signals."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = NewsRepository(db)
        
        self.sentiment_extractor = SentimentExtractor(config.get('sentiment_extraction', {}))
        self.impact_scorer = ImpactScorer(config.get('impact_scoring', {}))
        self.signal_generator = SignalGenerator(config.get('signal_generation', {}))
        
        self.positive_threshold = config.get('signal_generation', {}).get('positive_threshold', 0.3)
        self.negative_threshold = config.get('signal_generation', {}).get('negative_threshold', -0.3)
        self.min_articles = config.get('signal_generation', {}).get('min_articles_for_signal', 3)
    
    def extract_sentiment(self, news_item: dict) -> dict:
        """Extract sentiment from news item."""
        return self.sentiment_extractor.extract(news_item)
    
    def calculate_impact(self, sentiment: dict, article: dict | None = None, credibility: float = 0.5) -> float:
        """Calculate impact score from sentiment and article."""
        if article:
            return self.impact_scorer.score(article, sentiment)
        return min(abs(sentiment['score']) * credibility, 1.0)
    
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
                try:
                    sentiment = self.sentiment_extractor.extract(item)
                    sentiments.append(sentiment)
                except Exception as e:
                    self.logger.error(f"Sentiment extraction failed for {item.get('title', '')}: {e}")
                    continue
            
            if not sentiments:
                return None
            
            # Score impact
            for i, item in enumerate(news_items[:len(sentiments)]):
                try:
                    impact = self.impact_scorer.score(item, sentiments[i])
                    news_items[i]['impact_score'] = impact
                    self.logger.debug(f"Impact score for {item.get('title', '')[:50]}: {impact:.3f}")
                except Exception as e:
                    news_items[i]['impact_score'] = 0.5
                    self.logger.error(f"Impact scoring failed: {e}")
            
            # Aggregate metrics
            positive = sum(1 for s in sentiments if s.get('type') == SentimentType.POSITIVE or str(s.get('type')) == 'SentimentType.POSITIVE')
            negative = sum(1 for s in sentiments if s.get('type') == SentimentType.NEGATIVE or str(s.get('type')) == 'SentimentType.NEGATIVE')
            neutral = len(sentiments) - positive - negative
            
            avg_sentiment = sum(s.get('score', 0) for s in sentiments) / len(sentiments) if sentiments else 0
            impact_scores = [item.get('impact_score', 0.5) for item in news_items]
            avg_impact = sum(impact_scores) / len(impact_scores) if impact_scores else 0.5
            self.logger.debug(f"Aggregated avg_impact: {avg_impact:.3f} from {len(impact_scores)} scores")
            
            # Detect trend
            trend = self._detect_sentiment_trend(sentiments)
            
            # Create sentiment object
            sentiment_obj = NewsSentiment(
                symbol=symbol,
                period_start=datetime.now(IST) - timedelta(days=days),
                period_end=datetime.now(IST),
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
    
    def generate_signal(self, symbol: str, sentiment: NewsSentiment | None = None) -> NewsSignal | None:
        """Generate trading signal based on news sentiment."""
        try:
            self.metrics.increment("signal_attempts")
            
            # Get latest sentiment if not provided
            if sentiment is None:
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
            
            # Generate signal with all fields
            signal = NewsSignal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                news_count=sentiment.total_articles,
                avg_sentiment=sentiment.avg_sentiment,
                positive_count=sentiment.positive_count,
                negative_count=sentiment.negative_count,
                neutral_count=sentiment.neutral_count,
                avg_impact=sentiment.avg_impact,
                sentiment_trend=sentiment.sentiment_trend,
                reason=self._generate_reason(sentiment),
                detected_at=datetime.now(IST)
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
        if mid == 0:
            return 'stable'
        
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
