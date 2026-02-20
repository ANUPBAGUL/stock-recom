"""Base class for all signal detection services."""

from abc import ABC, abstractmethod
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
from common.base_service import BaseService
from common.timezone import get_ist_now


class SignalDirection(str, Enum):
    """Signal direction."""
    BUY = "BUY"
    SELL = "SELL"


class Signal(BaseModel):
    """Trading signal."""
    id: int | None = None
    symbol: str
    signal_type: str
    direction: SignalDirection
    strength: float = Field(ge=0.0, le=1.0)
    reason: str
    metadata: dict = Field(default_factory=dict)
    detected_at: datetime = Field(default_factory=get_ist_now)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    model_config = {"use_enum_values": True}


class BaseSignalService(BaseService):
    """Base class for signal detection services."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.signal_type = self.__class__.__name__
    
    @abstractmethod
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect signal for symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            timeframe: Candle timeframe ('5m', '15m', '1h', '1d')
        
        Returns:
            Signal object or None if no signal detected
        """
        pass
    
    def _normalize_strength(self, value: float) -> float:
        """Normalize strength to 0.0-1.0 range."""
        return max(0.0, min(1.0, value))
    
    def _create_signal(
        self,
        symbol: str,
        direction: str,
        strength: float,
        reason: str,
        metadata: dict = None
    ) -> Signal:
        """Create signal object."""
        return Signal(
            symbol=symbol,
            signal_type=self.signal_type,
            direction=direction,
            strength=self._normalize_strength(strength),
            reason=reason,
            metadata=metadata or {},
            detected_at=datetime.utcnow()
        )
