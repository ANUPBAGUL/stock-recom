from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class PriceCandle(BaseModel):
    symbol: str
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)
    source: str

class FilteredMoveModel(BaseModel):
    symbol: str
    timestamp: datetime
    pct_change: float
    confidence: float = Field(ge=0, le=1)
    volume_confirmed: bool
    trend_confirmed: bool

class SignalModel(BaseModel):
    symbol: str
    signal_type: str
    direction: str
    strength: float = Field(ge=0, le=1)
    reason: str
    metadata: Optional[dict] = None

class MarketRegimeModel(BaseModel):
    symbol: str
    regime: str
    trend_strength: float = Field(ge=0, le=1)
    volatility_percentile: float = Field(ge=0, le=100)
    confidence: float = Field(ge=0, le=1)

class PredictionModel(BaseModel):
    symbol: str
    action: str
    confidence: float = Field(ge=0, le=1)
    reason: str
    predicted_at: datetime

class HealthCheckResponse(BaseModel):
    status: str
    environment: str
    version: str

class MetricsResponse(BaseModel):
    service: str
    metrics: dict
