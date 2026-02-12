"""Market Regime Service Configuration."""

# Technical indicator periods
ADX_PERIOD = 14
ATR_PERIOD = 14

# SMA periods for trend detection
SMA_SHORT_PERIOD = 20
SMA_LONG_PERIOD = 50

# Lookback candles for analysis
LOOKBACK_CANDLES = 100

# ADX thresholds
ADX_STRONG_TREND_THRESHOLD = 25  # ADX > 25 indicates strong trend
ADX_WEAK_TREND_THRESHOLD = 20

# Volatility thresholds (as percentage)
VOLATILITY_HIGH = 5.0
VOLATILITY_MEDIUM = 2.0
VOLATILITY_LOW = 1.0

# Regime multipliers for confidence adjustment
REGIME_MULTIPLIERS = {
    'bullish_buy': 1.25,      # Boost aligned signals
    'bullish_sell': 0.65,     # Reduce misaligned signals
    'bearish_buy': 0.65,      # Reduce misaligned signals
    'bearish_sell': 1.25,     # Boost aligned signals
    'sideways': 0.80           # Neutral for sideways
}

# Default configuration
DEFAULT_CONFIG = {
    'adx_period': ADX_PERIOD,
    'atr_period': ATR_PERIOD,
    'sma_short_period': SMA_SHORT_PERIOD,
    'sma_long_period': SMA_LONG_PERIOD,
    'lookback_candles': LOOKBACK_CANDLES,
    'adx_strong_trend_threshold': ADX_STRONG_TREND_THRESHOLD,
    'adx_weak_trend_threshold': ADX_WEAK_TREND_THRESHOLD,
    'volatility_high': VOLATILITY_HIGH,
    'volatility_medium': VOLATILITY_MEDIUM,
    'volatility_low': VOLATILITY_LOW,
    'regime_multipliers': REGIME_MULTIPLIERS
}
