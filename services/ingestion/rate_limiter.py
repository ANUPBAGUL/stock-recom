"""Token bucket rate limiter."""

import time
import threading


class RateLimiter:
    """Token bucket rate limiter.
    
    Prevents exceeding API rate limits.
    """
    
    def __init__(self, calls: int, period: int):
        """Initialize rate limiter.
        
        Args:
            calls: Number of calls allowed
            period: Time period in seconds
        """
        self.calls = calls
        self.period = period
        self.tokens = calls
        self.last_update = time.time()
        self.lock = threading.Lock()
    
    def allow(self) -> bool:
        """Check if request is allowed.
        
        Returns:
            True if request allowed
        """
        with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            
            # Refill tokens
            self.tokens = min(
                self.calls,
                self.tokens + (elapsed * self.calls / self.period)
            )
            self.last_update = now
            
            # Check if we have tokens
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            
            return False
    
    def wait_time(self) -> float:
        """Get time to wait before next request.
        
        Returns:
            Seconds to wait
        """
        with self.lock:
            if self.tokens >= 1:
                return 0
            return (1 - self.tokens) * self.period / self.calls
