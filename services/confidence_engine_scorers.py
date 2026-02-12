"""Confidence engine scorers."""


class SignalScorer:
    """Scores individual signals."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def score_signals(self, signals: dict) -> dict:
        """Score each signal."""
        scores = {}
        
        for signal_type, signal in signals.items():
            strength = signal.get('strength', 0)
            
            if signal_type == 'breakout':
                score = strength * 1.0
            elif signal_type == 'momentum':
                score = strength * 0.9
            elif signal_type == 'volume_anomaly':
                score = strength * 0.8
            else:
                score = strength
            
            scores[signal_type] = min(score, 1.0)
        
        return scores


class EnsembleScorer:
    """Combines multiple signals into single score."""
    
    def __init__(self, config: dict):
        self.config = config
        self.weights = config.get('signal_weights', {
            'breakout': 0.40,
            'momentum': 0.35,
            'volume_anomaly': 0.25
        })
    
    def combine(self, signal_scores: dict) -> dict:
        """Combine signals using weighted average."""
        buy_signals = sum(1 for s in signal_scores.values() if s > 0.5)
        sell_signals = len(signal_scores) - buy_signals
        
        if buy_signals > sell_signals:
            direction = 'BUY'
        elif sell_signals > buy_signals:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        total_weight = 0
        weighted_sum = 0
        
        for signal_type, score in signal_scores.items():
            weight = self.weights.get(signal_type, 0.33)
            weighted_sum += score * weight
            total_weight += weight
        
        confidence = weighted_sum / total_weight if total_weight > 0 else 0
        
        min_threshold = self.config.get('min_confidence', 0.3)
        if confidence < min_threshold:
            direction = 'HOLD'
        
        return {
            'direction': direction,
            'confidence': min(confidence, 1.0),
            'signal_count': len(signal_scores)
        }


class DecisionMaker:
    """Makes final BUY/SELL/HOLD decision."""
    
    def __init__(self, config: dict):
        self.config = config
        self.buy_threshold = config.get('buy_threshold', 0.6)
        self.sell_threshold = config.get('sell_threshold', 0.6)
    
    def decide(self, confidence: float, direction: str, regime: dict) -> str:
        """Make final decision."""
        if regime.get('regime') == 'sideways':
            buy_threshold = self.buy_threshold + 0.1
            sell_threshold = self.sell_threshold + 0.1
        else:
            buy_threshold = self.buy_threshold
            sell_threshold = self.sell_threshold
        
        if direction == 'BUY' and confidence >= buy_threshold:
            return 'BUY'
        elif direction == 'SELL' and confidence >= sell_threshold:
            return 'SELL'
        else:
            return 'HOLD'
