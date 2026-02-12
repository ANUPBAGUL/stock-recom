"""Stale data detection."""

from datetime import datetime, timedelta
from pydantic import BaseModel


class FreshnessResult(BaseModel):
    """Data freshness check result."""
    symbol: str
    is_stale: bool
    age_minutes: float | None = None
    latest_timestamp: datetime | None = None
    message: str


class StaleDataDetector:
    """Detects when data becomes stale."""
    
    def __init__(self, max_age_minutes: int = 30):
        self.max_age_minutes = max_age_minutes
    
    def check_freshness(
        self,
        symbol: str,
        latest_timestamp: datetime | None
    ) -> FreshnessResult:
        """Check if data is fresh enough."""
        
        if latest_timestamp is None:
            return FreshnessResult(
                symbol=symbol,
                is_stale=True,
                age_minutes=None,
                message="No data found"
            )
        
        age = datetime.utcnow() - latest_timestamp
        age_minutes = age.total_seconds() / 60
        
        is_stale = age_minutes > self.max_age_minutes
        
        return FreshnessResult(
            symbol=symbol,
            is_stale=is_stale,
            age_minutes=age_minutes,
            latest_timestamp=latest_timestamp,
            message=f"Data is {age_minutes:.1f} minutes old"
        )
    
    def get_stale_symbols(
        self,
        symbols: list[str],
        get_latest_timestamp_fn
    ) -> list[str]:
        """Get list of symbols with stale data."""
        stale = []
        
        for symbol in symbols:
            latest = get_latest_timestamp_fn(symbol)
            result = self.check_freshness(symbol, latest)
            if result.is_stale:
                stale.append(symbol)
        
        return stale
