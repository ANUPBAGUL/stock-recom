"""Configuration for ingestion service."""

from dataclasses import dataclass, field


@dataclass
class IngestionConfig:
    """Configuration for ingestion service."""
    
    # Alpha Vantage
    alpha_vantage: dict = field(default_factory=lambda: {
        'api_key': '',
        'timeout': 10,
    })
    
    # Yahoo Finance
    yahoo: dict = field(default_factory=lambda: {
        'timeout': 10,
    })
    
    # Parallel processing
    parallel_workers: int = 4
    
    # Batch settings
    batch_size: int = 10
    
    # Retry settings
    max_retry_attempts: int = 3
    retry_backoff_multiplier: float = 2.0
    
    # Circuit breaker
    circuit_breaker_threshold: int = 5
    circuit_breaker_timeout: int = 60
    
    # Rate limiting
    rate_limit_calls: dict = field(default_factory=lambda: {
        'alpha_vantage': 5,
        'yahoo_finance': 2000,
    })
    rate_limit_period: dict = field(default_factory=lambda: {
        'alpha_vantage': 60,
        'yahoo_finance': 3600,
    })
    
    # Data validation
    max_price: float = 1000000.0
    min_price: float = 0.01
    max_time_gap_hours: int = 1
    
    # Freshness
    max_age_minutes: int = 30
    alert_threshold_minutes: int = 60
