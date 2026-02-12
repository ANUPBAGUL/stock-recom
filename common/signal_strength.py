"""Configurable signal strength calculation."""

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class SignalStrengthWeights:
    """Configurable weights for signal strength calculation."""
    
    # Breakout weights
    breakout_magnitude: float = 0.30
    breakout_touches: float = 0.40
    breakout_age: float = 0.30
    
    # Momentum weights
    momentum_rsi: float = 0.33
    momentum_macd: float = 0.33
    momentum_adx: float = 0.34
    
    # Volume weights
    volume_ratio: float = 1.0
    
    def validate(self) -> bool:
        """Validate weights sum to 1.0."""
        breakout_sum = self.breakout_magnitude + self.breakout_touches + self.breakout_age
        momentum_sum = self.momentum_rsi + self.momentum_macd + self.momentum_adx
        
        return (
            abs(breakout_sum - 1.0) < 0.01 and
            abs(momentum_sum - 1.0) < 0.01
        )
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            'breakout': {
                'magnitude': self.breakout_magnitude,
                'touches': self.breakout_touches,
                'age': self.breakout_age
            },
            'momentum': {
                'rsi': self.momentum_rsi,
                'macd': self.momentum_macd,
                'adx': self.momentum_adx
            },
            'volume': {
                'ratio': self.volume_ratio
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'SignalStrengthWeights':
        """Create from dictionary."""
        return cls(
            breakout_magnitude=data.get('breakout', {}).get('magnitude', 0.30),
            breakout_touches=data.get('breakout', {}).get('touches', 0.40),
            breakout_age=data.get('breakout', {}).get('age', 0.30),
            momentum_rsi=data.get('momentum', {}).get('rsi', 0.33),
            momentum_macd=data.get('momentum', {}).get('macd', 0.33),
            momentum_adx=data.get('momentum', {}).get('adx', 0.34),
            volume_ratio=data.get('volume', {}).get('ratio', 1.0)
        )


class BreakoutStrengthCalculator:
    """Calculate breakout signal strength with configurable weights."""
    
    def __init__(self, weights: SignalStrengthWeights):
        self.weights = weights
    
    def calculate(
        self,
        break_magnitude: float,
        touches: int,
        age_candles: int
    ) -> float:
        """Calculate breakout strength (0.0-1.0)."""
        # Magnitude score (0-1)
        magnitude_score = min(break_magnitude * 10, 1.0)
        
        # Touches score (0-1)
        touches_score = min(touches / 10, 1.0)
        
        # Age score (0-1)
        age_score = min(age_candles / 150, 1.0)
        
        # Weighted sum
        total = (
            magnitude_score * self.weights.breakout_magnitude +
            touches_score * self.weights.breakout_touches +
            age_score * self.weights.breakout_age
        )
        
        return max(0.0, min(1.0, total))


class MomentumStrengthCalculator:
    """Calculate momentum signal strength with configurable weights."""
    
    def __init__(self, weights: SignalStrengthWeights):
        self.weights = weights
    
    def calculate(
        self,
        rsi_value: float,
        macd_histogram: float,
        adx_value: float,
        direction: str  # 'BUY' or 'SELL'
    ) -> float:
        """Calculate momentum strength (0.0-1.0)."""
        # RSI score (0-1)
        if direction == 'BUY':
            rsi_score = max(0, (rsi_value - 50) / 50)  # 50-100 -> 0-1
        else:
            rsi_score = max(0, (50 - rsi_value) / 50)  # 0-50 -> 0-1
        
        # MACD score (0-1)
        macd_score = min(abs(macd_histogram) / 0.5, 1.0)
        
        # ADX score (0-1)
        adx_score = min(adx_value / 50, 1.0)
        
        # Weighted sum
        total = (
            rsi_score * self.weights.momentum_rsi +
            macd_score * self.weights.momentum_macd +
            adx_score * self.weights.momentum_adx
        )
        
        return max(0.0, min(1.0, total))


class VolumeStrengthCalculator:
    """Calculate volume anomaly strength with configurable weights."""
    
    def __init__(self, weights: SignalStrengthWeights):
        self.weights = weights
    
    def calculate(self, volume_ratio: float) -> float:
        """Calculate volume strength (0.0-1.0)."""
        # Normalize volume ratio (2x = 0.5, 5x = 1.0)
        ratio_score = min((volume_ratio - 1) / 4, 1.0)
        
        return max(0.0, min(1.0, ratio_score * self.weights.volume_ratio))


class SignalStrengthCalculator:
    """Main calculator for all signal types."""
    
    def __init__(self, weights: SignalStrengthWeights = None):
        if weights is None:
            weights = SignalStrengthWeights()
        
        if not weights.validate():
            raise ValueError("Signal strength weights do not sum to 1.0")
        
        self.weights = weights
        self.breakout = BreakoutStrengthCalculator(weights)
        self.momentum = MomentumStrengthCalculator(weights)
        self.volume = VolumeStrengthCalculator(weights)
    
    def update_weights(self, new_weights: SignalStrengthWeights):
        """Update weights (for learning engine)."""
        if not new_weights.validate():
            raise ValueError("Signal strength weights do not sum to 1.0")
        
        self.weights = new_weights
        self.breakout = BreakoutStrengthCalculator(new_weights)
        self.momentum = MomentumStrengthCalculator(new_weights)
        self.volume = VolumeStrengthCalculator(new_weights)
    
    def get_weights(self) -> Dict:
        """Get current weights."""
        return self.weights.to_dict()
