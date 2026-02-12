"""Retry logic with exponential backoff."""

import time
from functools import wraps
from common.logging import get_logger

logger = get_logger(__name__)

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
    """Decorator for retry logic with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    
                    if attempt == max_retries - 1:
                        logger.error(
                            f"All {max_retries} retries failed for {func.__name__}",
                            extra={"error": str(e)}
                        )
                        raise
                    
                    delay = min(base_delay * (2 ** attempt), max_delay)
                    logger.warning(
                        f"Retry {attempt + 1}/{max_retries} for {func.__name__} after {delay}s",
                        extra={"error": str(e), "delay": delay}
                    )
                    time.sleep(delay)
            
            raise last_exception
        
        return wrapper
    return decorator

class RetryableOperation:
    """Context manager for retryable operations."""
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.attempt = 0
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            return False
        
        self.attempt += 1
        
        if self.attempt >= self.max_retries:
            return False
        
        delay = self.base_delay * (2 ** (self.attempt - 1))
        logger.warning(
            f"Retry {self.attempt}/{self.max_retries} after {delay}s",
            extra={"error": str(exc_val), "delay": delay}
        )
        time.sleep(delay)
        return True
