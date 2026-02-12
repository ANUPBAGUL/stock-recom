"""Trend filters for noise filtering."""

import pandas as pd
from ..config import NoiseFilterConfig


class TrendFilter:
    """Trend-based filtering."""
    
    def __init__(self, config: NoiseFilterConfig):
        self.config = config
    
    def apply_trend_filter(self, data: pd.DataFrame) -> pd.DataFrame:
        """Confirm moves with trend direction."""
        # Calculate SMAs
        data['sma_short'] = data['close'].rolling(
            window=self.config.sma_short
        ).mean()
        data['sma_long'] = data['close'].rolling(
            window=self.config.sma_long
        ).mean()
        
        # Determine trend
        data['trend'] = 'sideways'
        data.loc[data['sma_short'] > data['sma_long'], 'trend'] = 'bullish'
        data.loc[data['sma_short'] < data['sma_long'], 'trend'] = 'bearish'
        
        # Calculate trend strength
        data['trend_strength'] = abs(
            (data['sma_short'] - data['sma_long']) / data['sma_long']
        )
        data['trend_strength'] = data['trend_strength'].fillna(0.0)
        
        # Confirm moves aligned with trend
        data['trend_confirmed'] = (
            ((data['pct_change'] > 0) & (data['trend'] == 'bullish')) |
            ((data['pct_change'] < 0) & (data['trend'] == 'bearish'))
        )
        
        return data
    
    def calculate_price_position(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate price position relative to moving averages."""
        data['sma_50'] = data['close'].rolling(window=50).mean()
        
        data['price_above_sma20'] = data['close'] > data['sma_long']
        data['price_above_sma50'] = data['close'] > data['sma_50']
        
        # Strong position = above both MAs
        data['strong_position'] = (
            data['price_above_sma20'] &
            data['price_above_sma50']
        )
        
        return data
