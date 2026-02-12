"""Risk management models."""

from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class RiskLevel(str, Enum):
    """Risk level classification."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskValidation(BaseModel):
    """Risk validation result."""
    is_valid: bool
    risk_level: RiskLevel
    reasons: list[str] = Field(default_factory=list)
    
    position_size: float = 0.0
    stop_loss_price: float | None = None
    take_profit_price: float | None = None
    reward_to_risk_ratio: float | None = None
    
    daily_loss_so_far: float = 0.0
    max_daily_loss: float = 0.0
    daily_loss_remaining: float = 0.0


class TradeLog(BaseModel):
    """Trade execution log."""
    id: int | None = None
    symbol: str
    prediction_id: int | None = None
    action: str
    confidence: float
    
    position_size: float
    stop_loss: float | None = None
    take_profit: float | None = None
    reward_to_risk: float | None = None
    
    is_approved: bool
    rejection_reason: str | None = None
    
    executed_at: datetime | None = None
    entry_price: float | None = None
    exit_price: float | None = None
    pnl: float | None = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
