"""Explainability layer models."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List, Tuple


class IndicatorBreakdown(BaseModel):
    """Indicator breakdown."""
    name: str
    value: float
    threshold: float
    status: str


class SignalContribution(BaseModel):
    """Signal contribution to decision."""
    signal_type: str
    raw_strength: float
    weight: float
    weighted_contribution: float
    reasoning: str
    indicators_used: List[IndicatorBreakdown] = []


class CurrentWeights(BaseModel):
    """Current signal weights."""
    breakout_weight: float
    momentum_weight: float
    volume_weight: float
    timestamp: datetime
    version: int


class WeightSnapshot(BaseModel):
    """Historical weight snapshot."""
    timestamp: datetime
    breakout_weight: float
    momentum_weight: float
    volume_weight: float
    version: int


class WeightChangeExplanation(BaseModel):
    """Weight change explanation."""
    signal_type: str
    old_weight: float
    new_weight: float
    change_reason: str
    performance_trigger: str
    learning_engine_version: int


class WeightConfidence(BaseModel):
    """Weight confidence score."""
    signal_type: str
    weight: float
    confidence_score: float
    samples_used: int
    last_update: datetime


class ThresholdExplanation(BaseModel):
    """Decision threshold explanation."""
    final_score: float
    buy_threshold: float
    sell_threshold: float
    hold_zone: Tuple[float, float]
    decision_margin: float


class DecisionExplanation(BaseModel):
    """Decision explanation."""
    decision: str
    confidence: float
    reasoning: str
    signal_summary: str
    risk_factors: List[str]
    market_context: str


class AuditEntry(BaseModel):
    """Audit trail entry."""
    id: int | None = None
    prediction_id: str
    symbol: str
    timestamp: datetime
    decision: str
    confidence: float
    signals: Dict[str, SignalContribution]
    weights: CurrentWeights
    weight_version: int
    risk_validation: dict
    position_size: float
    market_regime: str
    regime_multiplier: float
    outcome: Optional[str] = None
    outcome_timestamp: Optional[datetime] = None
    actual_return: Optional[float] = None


class FullExplanation(BaseModel):
    """Complete explanation for prediction."""
    decision: str
    confidence: float
    signal_contributions: List[SignalContribution]
    weights_used: CurrentWeights
    decision_reasoning: str
    plain_english: str
    audit_entry: AuditEntry


class UIExplanation(BaseModel):
    """UI-formatted explanation."""
    decision: str
    confidence: float
    confidence_bar: float
    signal_breakdown: List[dict]
    reasoning_summary: str
    detailed_reasoning: str
    risk_summary: str
    market_context: str
    timestamp: datetime
