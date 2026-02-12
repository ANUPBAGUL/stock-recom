"""Performance tracking models."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class OutcomeType(str, Enum):
    """Outcome classification."""
    WIN = "win"
    LOSS = "loss"
    BREAKEVEN = "breakeven"


class PredictionOutcome(BaseModel):
    """Outcome of a prediction."""
    id: int | None = None
    prediction_id: int
    symbol: str
    action: str
    confidence: float
    
    entry_price: float
    entry_time: datetime
    exit_price: float | None = None
    exit_time: datetime | None = None
    
    outcome: OutcomeType
    pnl: float
    pnl_pct: float
    holding_minutes: int | None = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)


class SignalMetrics(BaseModel):
    """Performance metrics for a signal type."""
    signal_type: str
    
    total_signals: int
    winning_signals: int
    losing_signals: int
    breakeven_signals: int
    
    win_rate: float = Field(ge=0.0, le=1.0)
    loss_rate: float = Field(ge=0.0, le=1.0)
    
    total_pnl: float
    avg_win: float
    avg_loss: float
    profit_factor: float
    
    max_drawdown: float
    sharpe_ratio: float | None = None
    
    avg_confidence_winners: float
    avg_confidence_losers: float
    
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class OverallPerformance(BaseModel):
    """Overall system performance."""
    total_predictions: int
    total_outcomes: int
    
    total_wins: int
    total_losses: int
    total_breakeven: int
    
    win_rate: float = Field(ge=0.0, le=1.0)
    loss_rate: float = Field(ge=0.0, le=1.0)
    
    total_pnl: float
    avg_pnl_per_trade: float
    profit_factor: float
    
    max_drawdown: float
    max_consecutive_losses: int
    
    signal_metrics: dict[str, SignalMetrics] = Field(default_factory=dict)
    
    period_start: datetime
    period_end: datetime
    
    updated_at: datetime = Field(default_factory=datetime.utcnow)
