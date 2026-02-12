"""Adaptive threshold calculator for noise filtering."""

import pandas as pd
from ..config import NoiseFilterConfig


class AdaptiveThresholdCalculator:
    """Calculates adaptive thresholds based on stock characteristics."""
    
    def __init__(self, config: NoiseFilterConfig):
        self.config = config
    
    def calculate(self, data: pd.DataFrame) -> float:
        """Calculate adaptive percentage threshold."""
        if len(data) < 2:
            return self.config.default_pct
        
        # Base threshold
        base_threshold = self.config.default_pct
        
        # Adjust for price range
        avg_price = data['close'].mean()
        if avg_price < 5:
            price_multiplier = 2.0
        elif avg_price < 50:
            price_multiplier = 1.0
        else:
            price_multiplier = 0.7
        
        # Adjust for volatility
        atr = self._calculate_atr(data)
        volatility_pct = (atr / avg_price) * 100 if avg_price > 0 else 0
        
        if volatility_pct > 5:
            volatility_multiplier = 1.5
        elif volatility_pct > 2:
            volatility_multiplier = 1.0
        else:
            volatility_multiplier = 0.8
        
        # Calculate final threshold
        adaptive_threshold = (
            base_threshold *
            price_multiplier *
            volatility_multiplier
        )
        
        # Clamp to reasonable range
        return max(
            self.config.min_threshold,
            min(self.config.max_threshold, adaptive_threshold)
        )
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> float:
        """Calculate Average True Range."""
        if len(data) < period:
            return 0.0
        
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        
        true_range = pd.concat(
            [high_low, high_close, low_close],
            axis=1
        ).max(axis=1)
        
        atr = true_range.rolling(window=period).mean().iloc[-1]
        return atr if pd.notna(atr) else 0.0
