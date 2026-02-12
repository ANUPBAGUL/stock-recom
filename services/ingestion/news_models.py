"""News data models and adapter."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class NewsItem(BaseModel):
    """News article."""
    symbol: str
    title: str
    description: str | None = None
    url: str
    published_at: datetime
    source: str
    sentiment: float | None = Field(None, ge=-1, le=1)
    idempotency_key: str | None = None


class NewsData(BaseModel):
    """Collection of news items."""
    symbol: str
    items: list[NewsItem]
    fetched_at: datetime


class BaseNewsAdapter:
    """Base interface for news source adapters."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def fetch_news(self, symbol: str, limit: int = 10) -> NewsData:
        """Fetch news for symbol."""
        raise NotImplementedError
    
    def test_connection(self) -> bool:
        """Test if API is accessible."""
        raise NotImplementedError
