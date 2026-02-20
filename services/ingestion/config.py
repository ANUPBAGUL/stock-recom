"""Configuration for ingestion service."""

from dataclasses import dataclass, field


@dataclass
class IngestionConfig:
    """Configuration for ingestion service."""
    
    # Primary source
    zerodha_kite: dict = field(default_factory=lambda: {
        'api_key': '',
        'access_token': '',
        'timeout': 10,
    })
    
    # Fallback source
    yahoo: dict = field(default_factory=lambda: {
        'timeout': 10,
    })
    
    # Parallel processing
    parallel_workers: int = 2
    
    # Batch settings
    batch_size: int = 10
    
    # Retry settings
    max_retry_attempts: int = 3
    retry_backoff_multiplier: float = 2.0
    
    # Circuit breaker per source
    circuit_breaker_config: dict = field(default_factory=lambda: {
        'zerodha_kite': {'failure_threshold': 5, 'timeout': 60},
        'yahoo_finance': {'failure_threshold': 5, 'timeout': 60},
    })
    
    # Rate limiter per source
    rate_limiter_config: dict = field(default_factory=lambda: {
        'zerodha_kite': {'calls': 180, 'period': 60},
        'yahoo_finance': {'calls': 2000, 'period': 3600},
    })
    
    # Data validation
    max_price: float = 1000000.0
    min_price: float = 0.01
    max_time_gap_hours: int = 1
    
    # Freshness
    max_age_minutes: int = 30
    alert_threshold_minutes: int = 60
