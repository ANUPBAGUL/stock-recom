"""Sentiment extraction from news articles."""

from services.news_sentiment_models import SentimentType
from services.news_sentiment_extractors_ml import MLSentimentExtractor
import logging

logger = logging.getLogger(__name__)


class SentimentExtractor:
    """Extracts sentiment from news articles using rule-based or ML methods."""
    
    def __init__(self, config: dict):
        self.config = config
        self.method = config.get('method', 'rule_based')  # 'rule_based' or 'ml'
        
        # Initialize ML extractor if needed
        if self.method == 'ml':
            try:
                self.ml_extractor = MLSentimentExtractor(config.get('ml_config', {}))
            except Exception as e:
                logger.warning(f"ML extractor failed to initialize: {e}, falling back to rule-based")
                self.ml_extractor = None
                self.method = 'rule_based'
        else:
            self.ml_extractor = None
        
        self.positive_keywords = config.get('positive_keywords', [
            'surge', 'rally', 'gain', 'profit', 'beat', 'strong',
            'bullish', 'upgrade', 'outperform', 'growth', 'success'
        ])
        self.negative_keywords = config.get('negative_keywords', [
            'crash', 'plunge', 'loss', 'miss', 'weak', 'bearish',
            'downgrade', 'underperform', 'decline', 'failure', 'risk'
        ])
    
    def extract(self, article: dict) -> dict:
        """Extract sentiment from article using configured method."""
        if self.method == 'ml' and self.ml_extractor:
            result = self.ml_extractor.extract(article)
            # Convert string type to enum if needed
            if isinstance(result['type'], str):
                result['type'] = SentimentType(result['type'])
            return result
        else:
            return self._extract_rule_based(article)
    
    def _extract_rule_based(self, article: dict) -> dict:
        """Extract sentiment using rule-based method."""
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
