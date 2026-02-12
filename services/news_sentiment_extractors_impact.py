"""Impact scoring for news articles."""

from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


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
        pub_time = article['published_at']
        if pub_time.tzinfo is None:
            pub_time = pub_time.replace(tzinfo=IST)
        age_hours = (datetime.now(IST) - pub_time).total_seconds() / 3600
        recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
        scores.append(recency_score)
        
        # Relevance (0-0.1)
        text = (article.get('title', '') + article.get('description', '')).lower()
        symbol = article.get('symbol', '').lower()
        relevance_score = 0.1 if symbol in text else 0.05
        scores.append(relevance_score)
        
        return min(sum(scores), 1.0)
