"""Simple in-memory cache for frequently accessed data."""

from datetime import datetime, timedelta
from typing import Any, Callable


class SimpleCache:
    """Simple in-memory cache with TTL support."""
    
    def __init__(self, ttl_seconds: int = 300):
        self.ttl_seconds = ttl_seconds
        self.cache = {}
    
    def get(self, key: str) -> Any | None:
        """Get value from cache if not expired."""
        if key not in self.cache:
            return None
        
        value, expiry = self.cache[key]
        if datetime.utcnow() > expiry:
            del self.cache[key]
            return None
        
        return value
    
    def set(self, key: str, value: Any):
        """Set value in cache with TTL."""
        expiry = datetime.utcnow() + timedelta(seconds=self.ttl_seconds)
        self.cache[key] = (value, expiry)
    
    def get_or_fetch(
        self,
        key: str,
        fetch_fn: Callable
    ) -> Any:
        """Get from cache or fetch and cache."""
        cached = self.get(key)
        if cached is not None:
            return cached
        
        value = fetch_fn()
        self.set(key, value)
        return value
    
    def clear(self):
        """Clear all cache."""
        self.cache.clear()
    
    def cleanup_expired(self):
        """Remove expired entries."""
        now = datetime.utcnow()
        expired_keys = [
            k for k, (_, expiry) in self.cache.items()
            if now > expiry
        ]
        for k in expired_keys:
            del self.cache[k]
