"""Learning engine models."""

from pydantic import BaseModel, Field
from datetime import datetime


class SignalWeights(BaseModel):
    """Current signal weights."""
    id: int | None = None
    version: int
    
    breakout_weight: float = Field(ge=0.0, le=1.0)
    momentum_weight: float = Field(ge=0.0, le=1.0)
    volume_weight: float = Field(ge=0.0, le=1.0)
    
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    @property
    def total_weight(self) -> float:
        """Verify weights sum to 1.0."""
        return self.breakout_weight + self.momentum_weight + self.volume_weight


class WeightUpdate(BaseModel):
    """Record of weight update."""
    id: int | None = None
    from_version: int
    to_version: int
    
    breakout_change: float
    momentum_change: float
    volume_change: float
    
    reason: str
    
    performance_before: float
    performance_after: float
    
    created_at: datetime = Field(default_factory=datetime.utcnow)


class WeightRollback(BaseModel):
    """Record of weight rollback."""
    id: int | None = None
    from_version: int
    to_version: int
    
    reason: str
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
