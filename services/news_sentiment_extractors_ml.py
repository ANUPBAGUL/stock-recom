"""ML-based sentiment extraction using transformers."""

from transformers import pipeline
import logging

logger = logging.getLogger(__name__)


class MLSentimentExtractor:
    """ML-based sentiment extraction using pre-trained models."""
    
    def __init__(self, config: dict):
        """Initialize ML sentiment extractor.
        
        Args:
            config: Configuration dict with model settings
        """
        self.config = config
        self.model_name = config.get('model_name', 'distilbert-base-uncased-finetuned-sst-2-english')
        self.device = config.get('device', -1)  # -1 = CPU, 0+ = GPU
        
        try:
            self.pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                device=self.device
            )
            logger.info(f"ML sentiment model loaded: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            self.pipeline = None
    
    def extract(self, article: dict) -> dict:
        """Extract sentiment using ML model.
        
        Args:
            article: Article dict with title and description
            
        Returns:
            Dict with type, score, confidence
        """
        if not self.pipeline:
            return self._fallback_extraction(article)
        
        try:
            # Combine title and description
            text = (article.get('title', '') + ' ' + article.get('description', '')).strip()
            
            if not text or len(text) < 10:
                return {'type': 'neutral', 'score': 0.0, 'confidence': 0.0}
            
            # Truncate to 512 tokens (model limit)
            text = text[:512]
            
            # Get prediction
            result = self.pipeline(text)[0]
            
            # Map model output to our format
            label = result['label'].lower()  # POSITIVE or NEGATIVE
            score = result['score']  # 0-1 confidence
            
            if label == 'positive':
                sentiment_type = 'positive'
                sentiment_score = score
            elif label == 'negative':
                sentiment_type = 'negative'
                sentiment_score = -score
            else:
                sentiment_type = 'neutral'
                sentiment_score = 0.0
            
            return {
                'type': sentiment_type,
                'score': sentiment_score,
                'confidence': score
            }
            
        except Exception as e:
            logger.error(f"ML extraction failed: {e}")
            return self._fallback_extraction(article)
    
    def _fallback_extraction(self, article: dict) -> dict:
        """Fallback to rule-based extraction if ML fails."""
        text = (article.get('title', '') + ' ' + article.get('description', '')).lower()
        
        positive_keywords = ['surge', 'rally', 'gain', 'profit', 'beat', 'strong', 'bullish', 'upgrade']
        negative_keywords = ['crash', 'plunge', 'loss', 'miss', 'weak', 'bearish', 'downgrade']
        
        positive_count = sum(1 for kw in positive_keywords if kw in text)
        negative_count = sum(1 for kw in negative_keywords if kw in text)
        
        if positive_count > negative_count:
            return {'type': 'positive', 'score': min(positive_count / 5, 1.0), 'confidence': 0.5}
        elif negative_count > positive_count:
            return {'type': 'negative', 'score': -min(negative_count / 5, 1.0), 'confidence': 0.5}
        else:
            return {'type': 'neutral', 'score': 0.0, 'confidence': 0.0}
