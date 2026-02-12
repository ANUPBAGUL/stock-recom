"""NSE circuit breaker rules."""

from enum import Enum
from common.logging import get_logger

logger = get_logger(__name__)

class CircuitBreakerLevel(Enum):
    """NSE circuit breaker levels."""
    LEVEL_1 = (0.10, "45_MIN")
    LEVEL_2 = (0.15, "90_MIN")
    LEVEL_3 = (0.20, "CLOSE")
    
    def __init__(self, threshold: float, action: str):
        self.threshold = threshold
        self.action = action

class CircuitBreakerRules:
    """NSE circuit breaker implementation."""
    
    @staticmethod
    def check_circuit_breaker(price_change: float) -> dict:
        """Check if circuit breaker is triggered."""
        abs_change = abs(price_change)
        
        if abs_change >= CircuitBreakerLevel.LEVEL_3.threshold:
            return {
                'triggered': True,
                'level': 3,
                'action': 'MARKET_CLOSED',
                'duration': 'Until next day',
                'reason': f'Price moved {abs_change:.2%}'
            }
        elif abs_change >= CircuitBreakerLevel.LEVEL_2.threshold:
            return {
                'triggered': True,
                'level': 2,
                'action': 'HALT_90_MIN',
                'duration': '90 minutes',
                'reason': f'Price moved {abs_change:.2%}'
            }
        elif abs_change >= CircuitBreakerLevel.LEVEL_1.threshold:
            return {
                'triggered': True,
                'level': 1,
                'action': 'HALT_45_MIN',
                'duration': '45 minutes',
                'reason': f'Price moved {abs_change:.2%}'
            }
        
        return {
            'triggered': False,
            'level': 0,
            'action': 'TRADING',
            'duration': None,
            'reason': 'Normal trading'
        }

    @staticmethod
    def should_trade(price_change: float) -> bool:
        """Check if trading is allowed."""
        cb_status = CircuitBreakerRules.check_circuit_breaker(price_change)
        return not cb_status['triggered']
