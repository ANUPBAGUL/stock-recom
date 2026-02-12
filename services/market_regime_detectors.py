"""Market regime detectors."""

import pandas as pd
import numpy as np


class TrendDetector:
    """Detects trend direction using moving averages."""
    
    def __init__(self, config: dict):
        self.sma_short = config.get('sma_short', 20)
        self.sma_long = config.get('sma_long', 50)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """Calculate trend metrics."""
        sma_short = data['close'].rolling(window=self.sma_short).mean()
        sma_long = data['close'].rolling(window=self.sma_long).mean()
        
        current_short = sma_short.iloc[-1]
        current_long = sma_long.iloc[-1]
        prev_short = sma_short.iloc[-2]
        prev_long = sma_long.iloc[-2]
        
        gap = current_short - current_long
        max_gap = current_long * 0.1
        direction = max(-1.0, min(1.0, gap / max_gap if max_gap != 0 else 0))
        
        crossover = (
            (prev_short <= prev_long and current_short > current_long) or
            (prev_short >= prev_long and current_short < current_long)
        )
        
        return {
            'sma_short': float(current_short),
            'sma_long': float(current_long),
            'direction': direction,
            'crossover': crossover
        }


class VolatilityDetector:
    """Calculates volatility metrics."""
    
    def __init__(self, config: dict):
        self.atr_period = config.get('atr_period', 14)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """Calculate volatility metrics."""
        atr = self._calculate_atr(data)
        atr_history = self._calculate_atr_history(data, periods=100)
        percentile = self._calculate_percentile(atr, atr_history)
        
        return {
            'atr': float(atr),
            'percentile': float(percentile),
            'is_high': percentile > 75
        }
    
    def _calculate_atr(self, data: pd.DataFrame) -> float:
        """Calculate Average True Range."""
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=self.atr_period).mean().iloc[-1]
        
        return atr if not pd.isna(atr) else 0.0
    
    def _calculate_atr_history(self, data: pd.DataFrame, periods: int) -> list:
        """Calculate ATR for last N periods."""
        atr_values = []
        
        for i in range(max(0, len(data) - periods), len(data)):
            subset = data.iloc[max(0, i - self.atr_period):i]
            if len(subset) >= self.atr_period:
                atr = self._calculate_atr(subset)
                atr_values.append(atr)
        
        return atr_values
    
    def _calculate_percentile(self, value: float, history: list) -> float:
        """Calculate percentile rank."""
        if not history or value == 0:
            return 50.0
        
        count = sum(1 for h in history if h < value)
        return (count / len(history)) * 100


class StrengthDetector:
    """Calculates trend strength using ADX."""
    
    def __init__(self, config: dict):
        self.adx_period = config.get('adx_period', 14)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """Calculate trend strength using ADX."""
        adx = self._calculate_adx(data)
        adx_normalized = min(adx / 50, 1.0)
        
        if adx < 25:
            strength_level = 'weak'
        elif adx < 50:
            strength_level = 'moderate'
        else:
            strength_level = 'strong'
        
        return {
            'adx': float(adx),
            'adx_normalized': float(adx_normalized),
            'strength_level': strength_level
        }
    
    def _calculate_adx(self, data: pd.DataFrame) -> float:
        """Calculate Average Directional Index."""
        high_diff = data['high'].diff()
        low_diff = -data['low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        
        atr = tr.rolling(window=self.adx_period).mean()
        plus_di = 100 * (plus_dm.rolling(window=self.adx_period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=self.adx_period).mean() / atr)
        
        di_diff = abs(plus_di - minus_di)
        di_sum = plus_di + minus_di
        di_ratio = di_diff / di_sum.replace(0, np.nan)
        
        adx = di_ratio.rolling(window=self.adx_period).mean().iloc[-1]
        
        return adx if not pd.isna(adx) else 0.0


class SupportResistanceDetector:
    """Detects support and resistance levels."""
    
    def __init__(self, config: dict):
        self.lookback = config.get('lookback_candles', 100)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """Calculate support and resistance levels."""
        recent = data.iloc[-self.lookback:]
        
        support = float(recent['low'].min())
        resistance = float(recent['high'].max())
        
        return {
            'support': support,
            'resistance': resistance,
            'range': resistance - support
        }
