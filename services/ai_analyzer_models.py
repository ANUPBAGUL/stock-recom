"""AI Analyzer models."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class RecommendationType(str, Enum):
    """Recommendation types."""
    INCREASE_WEIGHT = "increase_weight"
    DECREASE_WEIGHT = "decrease_weight"
    INVESTIGATE = "investigate"
    MONITOR = "monitor"
    ALERT = "alert"


class Recommendation(BaseModel):
    """Actionable recommendation."""
    id: int | None = None
    
    type: RecommendationType
    signal_type: str
    current_weight: float
    current_performance: float
    suggested_weight: float | None = None
    reason: str
    confidence: float = Field(ge=0.0, le=1.0)
    estimated_impact: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TrendAnalysis(BaseModel):
    """Trend analysis result."""
    signal_type: str
    trend_direction: str
    trend_strength: float = Field(ge=0.0, le=1.0)
    performance_change: float
    confidence: float = Field(ge=0.0, le=1.0)
    recommendation: str


class AnalyzerReport(BaseModel):
    """Daily analyzer report."""
    id: int | None = None
    
    report_date: datetime
    period_start: datetime
    period_end: datetime
    
    total_trades: int
    win_rate: float
    profit_factor: float
    
    findings: list[str] = []
    recommendations: list[Recommendation] = []
    alerts: list[str] = []
    
    system_health: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
