"""Custom exceptions for stock prediction system."""


class StockPredictionError(Exception):
    """Base exception for all stock prediction errors."""
    pass


class InsufficientDataError(StockPredictionError):
    """Raised when insufficient data available."""
    pass


class ValidationError(StockPredictionError):
    """Raised when validation fails."""
    pass


class APIError(StockPredictionError):
    """Raised when external API fails."""
    pass


class DatabaseError(StockPredictionError):
    """Raised when database operation fails."""
    pass


class ConfigurationError(StockPredictionError):
    """Raised when configuration is invalid."""
    pass


class RateLimitError(StockPredictionError):
    """Raised when rate limit exceeded."""
    pass


class CircuitBreakerOpenError(StockPredictionError):
    """Raised when circuit breaker is open."""
    pass


class TimeoutError(StockPredictionError):
    """Raised when operation times out."""
    pass


class DataValidationError(StockPredictionError):
    """Raised when data validation fails."""
    pass


class NoDataError(StockPredictionError):
    """Raised when no data available."""
    pass


class ConfigError(StockPredictionError):
    """Raised when configuration error."""
    pass


class ServiceError(StockPredictionError):
    """Raised when service error."""
    pass


class CircuitBreakerOpen(StockPredictionError):
    """Raised when circuit breaker is open."""
    pass
