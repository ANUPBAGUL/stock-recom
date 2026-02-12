"""Base adapter interface for data sources."""

from abc import ABC, abstractmethod
from datetime import datetime
from pydantic import BaseModel
from typing import Optional
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
from common.logging import get_logger


class PriceCandle(BaseModel):
    """Single price candle."""
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    source: str
    idempotency_key: Optional[str] = None


class PriceData(BaseModel):
    """Collection of price candles."""
    symbol: str
    candles: list[PriceCandle]
    source: str
    fetched_at: datetime


class BaseDataSourceAdapter(ABC):
    """Base interface for all data source adapters."""
    
    def __init__(self, config: dict):
        """Initialize adapter.
        
        Args:
            config: Configuration dictionary for the adapter
        """
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch price data.
        
        Args:
            symbol: Stock symbol
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """Test if API is accessible.
        
        Returns:
            True if connection successful
        """
        pass
    
    def _make_request(
        self,
        url: str,
        params: dict,
        timeout: int = 10
    ) -> dict:
        """Make HTTP request with retry logic.
        
        Args:
            url: Request URL
            params: Query parameters
            timeout: Request timeout in seconds
            
        Returns:
            JSON response
        """
        @retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=2, max=10)
        )
        def _request():
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        
        return _request()
