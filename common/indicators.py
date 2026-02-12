"""Technical indicator utilities with edge case handling."""

from dataclasses import dataclass
from typing import Optional
import pandas as pd
import numpy as np


@dataclass
class IndicatorConfig:
    """Configuration for technical indicators."""
    rsi_period: int = 14
    rsi_min_candles: int = 14
    
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9
    macd_min_candles: int = 26
    
    adx_period: int = 14
    adx_min_candles: int = 14
    
    atr_period: int = 14
    atr_min_candles: int = 14


class IndicatorValidator:
    """Validates data sufficiency for indicators."""
    
    def __init__(self, config: IndicatorConfig):
        self.config = config
    
    def can_calculate_rsi(self, data_length: int) -> bool:
        """Check if enough data for RSI."""
        return data_length >= self.config.rsi_min_candles
    
    def can_calculate_macd(self, data_length: int) -> bool:
        """Check if enough data for MACD."""
        return data_length >= self.config.macd_min_candles
    
    def can_calculate_adx(self, data_length: int) -> bool:
        """Check if enough data for ADX."""
        return data_length >= self.config.adx_min_candles
    
    def can_calculate_atr(self, data_length: int) -> bool:
        """Check if enough data for ATR."""
        return data_length >= self.config.atr_min_candles
    
    def validate_all(self, data_length: int) -> dict:
        """Validate all indicators."""
        return {
            'rsi': self.can_calculate_rsi(data_length),
            'macd': self.can_calculate_macd(data_length),
            'adx': self.can_calculate_adx(data_length),
            'atr': self.can_calculate_atr(data_length),
            'data_length': data_length
        }


class RSICalculator:
    """RSI with edge case handling."""
    
    def __init__(self, config: IndicatorConfig):
        self.config = config
    
    def calculate(self, data: pd.DataFrame) -> Optional[dict]:
        """Calculate RSI safely."""
        if len(data) < self.config.rsi_min_candles:
            return None
        
        delta = data['close'].diff()
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)
        
        avg_gain = gains.rolling(window=self.config.rsi_period).mean()
        avg_loss = losses.rolling(window=self.config.rsi_period).mean()
        
        # Avoid division by zero
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        # Handle NaN
        if pd.isna(current_rsi):
            return None
        
        return {
            'value': float(current_rsi),
            'overbought': current_rsi > 70,
            'oversold': current_rsi < 30,
            'valid': True
        }


class MACDCalculator:
    """MACD with edge case handling."""
    
    def __init__(self, config: IndicatorConfig):
        self.config = config
    
    def calculate(self, data: pd.DataFrame) -> Optional[dict]:
        """Calculate MACD safely."""
        if len(data) < self.config.macd_min_candles:
            return None
        
        ema_fast = data['close'].ewm(span=self.config.macd_fast).mean()
        ema_slow = data['close'].ewm(span=self.config.macd_slow).mean()
        
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=self.config.macd_signal).mean()
        histogram = macd_line - signal_line
        
        current_macd = macd_line.iloc[-1]
        current_signal = signal_line.iloc[-1]
        current_histogram = histogram.iloc[-1]
        
        # Handle NaN
        if pd.isna(current_macd) or pd.isna(current_histogram):
            return None
        
        return {
            'macd': float(current_macd),
            'signal': float(current_signal),
            'histogram': float(current_histogram),
            'positive': current_histogram > 0,
            'valid': True
        }


class ADXCalculator:
    """ADX with edge case handling."""
    
    def __init__(self, config: IndicatorConfig):
        self.config = config
    
    def calculate(self, data: pd.DataFrame) -> Optional[dict]:
        """Calculate ADX safely."""
        if len(data) < self.config.adx_min_candles:
            return None
        
        high = data['high']
        low = data['low']
        close = data['close']
        
        # Calculate true range
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Calculate directional movements
        up = high.diff()
        down = -low.diff()
        
        pos_dm = up.where((up > down) & (up > 0), 0)
        neg_dm = down.where((down > up) & (down > 0), 0)
        
        # Calculate DI
        atr = tr.rolling(window=self.config.adx_period).mean()
        di_plus = 100 * pos_dm.rolling(window=self.config.adx_period).mean() / atr
        di_minus = 100 * neg_dm.rolling(window=self.config.adx_period).mean() / atr
        
        # Calculate ADX
        di_diff = abs(di_plus - di_minus)
        di_sum = di_plus + di_minus
        di_ratio = di_diff / di_sum.replace(0, np.nan)
        
        adx = di_ratio.rolling(window=self.config.adx_period).mean() * 100
        
        current_adx = adx.iloc[-1]
        
        # Handle NaN
        if pd.isna(current_adx):
            return None
        
        return {
            'value': float(current_adx),
            'di_plus': float(di_plus.iloc[-1]) if not pd.isna(di_plus.iloc[-1]) else 0,
            'di_minus': float(di_minus.iloc[-1]) if not pd.isna(di_minus.iloc[-1]) else 0,
            'strong_trend': current_adx > 25,
            'valid': True
        }


class ATRCalculator:
    """ATR with edge case handling."""
    
    def __init__(self, config: IndicatorConfig):
        self.config = config
    
    def calculate(self, data: pd.DataFrame) -> Optional[float]:
        """Calculate ATR safely."""
        if len(data) < self.config.atr_min_candles:
            return None
        
        high = data['high']
        low = data['low']
        close = data['close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        atr = tr.rolling(window=self.config.atr_period).mean()
        current_atr = atr.iloc[-1]
        
        if pd.isna(current_atr):
            return None
        
        return float(current_atr)


class AdaptiveClusteringTolerance:
    """Adaptive tolerance for resistance/support clustering."""
    
    def __init__(self, base_tolerance: float = 0.01):
        self.base_tolerance = base_tolerance
    
    def calculate(self, price: float, volatility_pct: float) -> float:
        """Calculate adaptive tolerance based on price and volatility.
        
        Args:
            price: Current price
            volatility_pct: Volatility as percentage (e.g., 2.5 for 2.5%)
        
        Returns:
            Tolerance as percentage (e.g., 0.015 for 1.5%)
        """
        # Penny stocks (< $5): Higher tolerance
        if price < 5:
            price_multiplier = 2.0
        # Mid-cap ($5-50): Normal tolerance
        elif price < 50:
            price_multiplier = 1.0
        # Large-cap (> $50): Lower tolerance
        else:
            price_multiplier = 0.7
        
        # Adjust for volatility
        if volatility_pct > 5:  # High volatility
            volatility_multiplier = 1.5
        elif volatility_pct > 2:  # Medium volatility
            volatility_multiplier = 1.0
        else:  # Low volatility
            volatility_multiplier = 0.8
        
        tolerance = self.base_tolerance * price_multiplier * volatility_multiplier
        
        # Clamp to reasonable range
        return max(0.005, min(0.05, tolerance))  # 0.5% - 5%
    
    def get_tolerance_for_symbol(self, data: pd.DataFrame) -> float:
        """Get tolerance for symbol based on its data."""
        current_price = data['close'].iloc[-1]
        
        # Calculate volatility
        returns = data['close'].pct_change()
        volatility_pct = returns.std() * 100
        
        return self.calculate(current_price, volatility_pct)
