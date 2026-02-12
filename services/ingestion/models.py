"""Pydantic models for data ingestion service."""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


class DataSource(str, Enum):
    """Data source types."""
    ALPHA_VANTAGE = "alpha_vantage"
    YAHOO_FINANCE = "yahoo_finance"
    POLYGON = "polygon"


class PriceCandle(BaseModel):
    """Single price candle."""
    symbol: str
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)
    source: DataSource
    idempotency_key: str | None = None
    
    @validator('high')
    def high_gte_low(cls, v, values):
        if 'low' in values and v < values['low']:
            raise ValueError('high must be >= low')
        return v
    
    @validator('close')
    def close_in_range(cls, v, values):
        if 'low' in values and 'high' in values:
            if not (values['low'] <= v <= values['high']):
                raise ValueError('close must be between low and high')
        return v


class PriceData(BaseModel):
    """Collection of price candles."""
    symbol: str
    candles: list[PriceCandle]
    source: DataSource
    fetched_at: datetime


class IngestionResult(BaseModel):
    """Result of ingestion operation."""
    total_symbols: int
    success_count: int
    failed_count: int
    total_candles: int
    duplicates: int
    duration_seconds: float
    failed_symbols: list[str] = []


class ValidationResult(BaseModel):
    """Data validation result."""
    is_valid: bool
    issues: list[str] = []
    candles_validated: int = 0
