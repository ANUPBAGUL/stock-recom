"""Error handling utilities for edge cases."""

from enum import Enum
from typing import Optional, Any
from common.logging import get_logger

logger = get_logger(__name__)

class ErrorSeverity(Enum):
    """Error severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class StockPredictionError(Exception):
    """Base exception for stock prediction system."""
    
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.ERROR, code: str = None):
        self.message = message
        self.severity = severity
        self.code = code or "UNKNOWN_ERROR"
        super().__init__(self.message)

class DataValidationError(StockPredictionError):
    """Raised when data validation fails."""
    
    def __init__(self, message: str):
        super().__init__(message, ErrorSeverity.WARNING, "DATA_VALIDATION_ERROR")

class APIError(StockPredictionError):
    """Raised when API call fails."""
    
    def __init__(self, message: str, source: str = None):
        self.source = source
        super().__init__(message, ErrorSeverity.ERROR, "API_ERROR")

class TimeoutError(StockPredictionError):
    """Raised when operation times out."""
    
    def __init__(self, message: str):
        super().__init__(message, ErrorSeverity.WARNING, "TIMEOUT_ERROR")

class CircuitBreakerOpenError(StockPredictionError):
    """Raised when circuit breaker is open."""
    
    def __init__(self, source: str):
        message = f"Circuit breaker open for {source}"
        super().__init__(message, ErrorSeverity.WARNING, "CIRCUIT_BREAKER_OPEN")

class RateLimitError(StockPredictionError):
    """Raised when rate limit exceeded."""
    
    def __init__(self, source: str):
        message = f"Rate limit exceeded for {source}"
        super().__init__(message, ErrorSeverity.WARNING, "RATE_LIMIT_EXCEEDED")

class ErrorHandler:
    """Centralized error handling."""
    
    @staticmethod
    def handle_error(error: Exception, context: dict = None) -> dict:
        """Handle error and return structured response."""
        context = context or {}
        
        if isinstance(error, StockPredictionError):
            return {
                'error': True,
                'code': error.code,
                'message': error.message,
                'severity': error.severity.value,
                'context': context
            }
        
        logger.error(f"Unhandled error: {str(error)}", extra=context)
        
        return {
            'error': True,
            'code': 'INTERNAL_ERROR',
            'message': 'Internal server error',
            'severity': 'critical',
            'context': context
        }
    
    @staticmethod
    def validate_symbol(symbol: str) -> bool:
        """Validate stock symbol."""
        if not symbol or not isinstance(symbol, str):
            raise DataValidationError("Invalid symbol")
        
        if len(symbol) < 1 or len(symbol) > 20:
            raise DataValidationError("Symbol length must be 1-20 characters")
        
        if not symbol.replace('.', '').replace('-', '').isalnum():
            raise DataValidationError("Symbol contains invalid characters")
        
        return True
    
    @staticmethod
    def validate_confidence(confidence: float) -> bool:
        """Validate confidence score."""
        if not isinstance(confidence, (int, float)):
            raise DataValidationError("Confidence must be numeric")
        
        if not (0 <= confidence <= 1):
            raise DataValidationError("Confidence must be between 0 and 1")
        
        return True
    
    @staticmethod
    def validate_action(action: str) -> bool:
        """Validate trading action."""
        valid_actions = ['BUY', 'SELL', 'HOLD']
        
        if action not in valid_actions:
            raise DataValidationError(f"Action must be one of {valid_actions}")
        
        return True

class GracefulDegradation:
    """Graceful degradation strategies."""
    
    @staticmethod
    def get_fallback_prediction(symbol: str) -> dict:
        """Get fallback prediction when services fail."""
        return {
            'symbol': symbol,
            'action': 'HOLD',
            'confidence': 0.0,
            'timestamp': None,
            'fallback': True,
            'message': 'Using fallback prediction due to service unavailability'
        }
    
    @staticmethod
    def get_fallback_signal(signal_type: str) -> float:
        """Get fallback signal strength."""
        return 0.5  # Neutral signal
    
    @staticmethod
    def get_fallback_confidence() -> float:
        """Get fallback confidence."""
        return 0.5  # Neutral confidence

class EdgeCaseHandler:
    """Handle edge cases."""
    
    @staticmethod
    def handle_empty_data(symbol: str) -> dict:
        """Handle empty data response."""
        logger.warning(f"Empty data for {symbol}")
        return GracefulDegradation.get_fallback_prediction(symbol)
    
    @staticmethod
    def handle_invalid_data(symbol: str, error: str) -> dict:
        """Handle invalid data."""
        logger.warning(f"Invalid data for {symbol}: {error}")
        return GracefulDegradation.get_fallback_prediction(symbol)
    
    @staticmethod
    def handle_missing_symbol(symbol: str) -> dict:
        """Handle missing symbol."""
        logger.warning(f"Symbol not found: {symbol}")
        return GracefulDegradation.get_fallback_prediction(symbol)
    
    @staticmethod
    def handle_api_timeout(source: str) -> dict:
        """Handle API timeout."""
        logger.warning(f"API timeout from {source}")
        raise TimeoutError(f"Timeout from {source}")
    
    @staticmethod
    def handle_circuit_breaker_open(source: str) -> dict:
        """Handle circuit breaker open."""
        logger.warning(f"Circuit breaker open for {source}")
        raise CircuitBreakerOpenError(source)
    
    @staticmethod
    def handle_rate_limit(source: str) -> dict:
        """Handle rate limit."""
        logger.warning(f"Rate limit exceeded for {source}")
        raise RateLimitError(source)
