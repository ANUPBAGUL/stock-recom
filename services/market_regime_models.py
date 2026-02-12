"""Market regime models."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class RegimeType(str, Enum):
    """Market regime classification."""
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"


class MarketRegime(BaseModel):
    """Market regime classification."""
    id: int | None = None
    symbol: str
    regime: RegimeType
    
    trend_strength: float = Field(ge=0.0, le=1.0)
    trend_direction: float = Field(ge=-1.0, le=1.0)
    
    volatility: float = Field(ge=0.0)
    volatility_percentile: float = Field(ge=0.0, le=100.0)
    
    support_level: float
    resistance_level: float
    
    confidence: float = Field(ge=0.0, le=1.0)
    
    sma_short: float
    sma_long: float
    atr: float
    adx: float
    
    detected_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
