"""Confidence engine models."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class PredictionAction(str, Enum):
    """Prediction action."""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class Prediction(BaseModel):
    """Trading prediction."""
    id: int | None = None
    symbol: str
    action: PredictionAction
    confidence: float = Field(ge=0.0, le=1.0)
    
    breakout_signal: float | None = None
    momentum_signal: float | None = None
    volume_signal: float | None = None
    
    regime: str | None = None
    regime_multiplier: float = 1.0
    
    reason: str
    signal_breakdown: dict = Field(default_factory=dict)
    
    predicted_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
