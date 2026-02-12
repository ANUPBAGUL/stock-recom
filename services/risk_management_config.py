"""Risk management service configuration."""

from pydantic import BaseModel, Field


class RiskConfig(BaseModel):
    """Risk management configuration."""
    
    # Stop loss
    atr_multiplier: float = Field(default=2.0, ge=1.0, le=5.0)
    default_stop_loss_pct: float = Field(default=2.0, ge=0.5, le=10.0)
    min_stop_loss_pct: float = Field(default=0.5, ge=0.1, le=2.0)
    max_stop_loss_pct: float = Field(default=5.0, ge=2.0, le=20.0)
    
    # Reward-to-risk
    min_reward_to_risk: float = Field(default=1.5, ge=1.0, le=3.0)
    target_reward_to_risk: float = Field(default=2.0, ge=1.5, le=4.0)
    
    # Position sizing
    risk_per_trade_pct: float = Field(default=1.0, ge=0.1, le=5.0)
    max_position_pct: float = Field(default=5.0, ge=1.0, le=20.0)
    
    # Daily limits
    max_daily_loss_pct: float = Field(default=2.0, ge=0.5, le=10.0)
    
    # No-trade zones
    market_open_hour: int = Field(default=9, ge=0, le=23)
    market_close_hour: int = Field(default=16, ge=0, le=23)
    opening_minutes: int = Field(default=30, ge=0, le=120)
    closing_minutes: int = Field(default=30, ge=0, le=120)
    max_vix: float = Field(default=30.0, ge=10.0, le=100.0)
    
    # Trade restrictions
    min_confidence: float = Field(default=0.60, ge=0.0, le=1.0)
    max_trades_per_day: int = Field(default=10, ge=1, le=100)
    min_time_between_trades: int = Field(default=5, ge=0, le=60)
