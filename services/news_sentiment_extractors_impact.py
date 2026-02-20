"""Impact scoring for news articles."""

from datetime import datetime, timedelta, timezone
import logging

logger = logging.getLogger(__name__)
IST = timezone(timedelta(hours=5, minutes=30))


class ImpactScorer:
    """Scores impact of news on stock."""
    
    def __init__(self, config: dict):
        self.credible_sources = config.get('credible_sources', [
            'reuters', 'bloomberg', 'cnbc', 'wsj', 'ft'
        ])
    
    def is_relevant_to_stock(self, article: dict, symbol: str, company_name: str) -> bool:
        """Check if article is relevant to stock using multi-field matching.
        
        Scoring:
        - Company name in title: 0.6 (strong signal)
        - Company name in description: 0.4 (medium signal)
        - Symbol in text: 0.2 (weak signal)
        - Threshold: 0.4 (40% match required)
        """
        score = 0
        text = (article.get('title', '') + article.get('description', '')).lower()
        
        # Company name in title (strong signal: 0.6)
        if company_name.lower() in article.get('title', '').lower():
            score += 0.6
            logger.debug(f"Title match: +0.6 (total: {score})")
        # Company name in description (medium signal: 0.4)
        elif company_name.lower() in article.get('description', '').lower():
            score += 0.4
            logger.debug(f"Description match: +0.4 (total: {score})")
        # Symbol in text (weak signal: 0.2)
        elif symbol.lower() in text:
            score += 0.2
            logger.debug(f"Symbol match: +0.2 (total: {score})")
        
        # Threshold: 0.4 (40% match required)
        is_relevant = score >= 0.4
        logger.debug(f"Relevance check: score={score}, threshold=0.4, relevant={is_relevant}")
        
        return is_relevant
    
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
        if isinstance(pub_time, str):
            pub_time = datetime.fromisoformat(pub_time.replace('Z', '+00:00'))
        if pub_time.tzinfo is None:
            pub_time = pub_time.replace(tzinfo=IST)
        age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
        recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
        scores.append(recency_score)
        logger.debug(f"Recency score: {recency_score:.3f} (age: {age_hours:.1f} hours)")
        
        # Relevance (0-0.1) - Using multi-field matching
        company_name = article.get('company_name') or ''
        symbol = article.get('symbol', '')
        
        if company_name and self.is_relevant_to_stock(article, symbol, company_name):
            relevance_score = 0.1
        else:
            relevance_score = 0.05
        scores.append(relevance_score)
        logger.debug(f"Relevance score: {relevance_score:.3f}")
        
        total = min(sum(scores), 1.0)
        logger.debug(f"Total impact score: {total:.3f} (components: {[f'{s:.3f}' for s in scores]})")
        
        return total
