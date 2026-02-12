"""Configuration for noise filter service."""

from dataclasses import dataclass


@dataclass
class NoiseFilterConfig:
    """Configuration for noise filter service."""
    
    # Percentage thresholds
    default_pct: float = 0.5
    penny_stock_pct: float = 1.0
    large_cap_pct: float = 0.3
    min_threshold: float = 0.3
    max_threshold: float = 2.0
    
    # Volume settings
    min_volume_ratio: float = 1.2
    spike_threshold: float = 2.0
    volume_lookback_period: int = 20
    
    # Trend settings
    sma_short: int = 5
    sma_long: int = 20
    sma_very_long: int = 50
    min_trend_strength: float = 0.02
    
    # Outlier detection
    z_score_threshold: float = 2.5
    iqr_multiplier: float = 1.5
    outlier_method: str = "z_score"
    
    # Time windows
    opening_minutes: int = 30
    closing_minutes: int = 30
    ignore_opening: bool = True
    ignore_closing: bool = False
    
    # Processing
    batch_size: int = 100
    lookback_candles: int = 100
    parallel_workers: int = 4
    cache_ttl: int = 3600
    
    # Confidence weights
    magnitude_weight: float = 0.30
    volume_weight: float = 0.25
    trend_weight: float = 0.25
    outlier_weight: float = 0.20
