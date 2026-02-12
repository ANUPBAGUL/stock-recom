"""Signal generation from sentiment analysis."""


class SignalGenerator:
    """Generates trading signals from sentiment."""
    
    def __init__(self, config: dict):
        self.positive_threshold = config.get('positive_threshold', 0.3)
        self.negative_threshold = config.get('negative_threshold', -0.3)
    
    def generate(self, sentiment: dict) -> dict:
        """Generate signal from sentiment."""
        if sentiment['avg_sentiment'] > self.positive_threshold:
            direction = 'BUY'
        elif sentiment['avg_sentiment'] < self.negative_threshold:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        strength = abs(sentiment['avg_sentiment'])
        
        return {
            'direction': direction,
            'strength': strength
        }
