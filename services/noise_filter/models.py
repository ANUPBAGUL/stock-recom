"""Pydantic models for noise filter service."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class TrendType(str, Enum):
    """Trend direction."""
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"


class FilteredMove(BaseModel):
    """Represents a filtered price move."""
    id: int | None = None
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    pct_change: float
    volume_ratio: float
    trend: TrendType
    trend_strength: float
    is_outlier: bool
    confidence: float = Field(ge=0.0, le=1.0)
    volume_confirmed: bool
    trend_confirmed: bool
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class ValidationResult(BaseModel):
    """Data validation result."""
    is_valid: bool
    issues: list[str] = []
    rows_validated: int = 0
    rows_failed: int = 0


class FilteringResult(BaseModel):
    """Result of filtering operation."""
    symbol: str
    total_moves: int
    filtered_moves: int
    filter_rate: float
    avg_confidence: float
    outliers_detected: int
    volume_confirmed: int
    trend_confirmed: int
    processing_time_ms: float
