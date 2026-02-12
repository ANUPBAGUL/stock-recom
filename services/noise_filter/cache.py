"""Caching layer for noise filter service."""

import json
from datetime import datetime, timedelta
from typing import Optional
import redis
from ..config import NoiseFilterConfig


class NoiseFilterCache:
    """Redis-based caching for noise filter results."""
    
    def __init__(self, config: NoiseFilterConfig, redis_client: Optional[redis.Redis] = None):
        """Initialize cache.
        
        Args:
            config: Noise filter configuration
            redis_client: Redis client instance (optional)
        """
        self.config = config
        self.redis = redis_client
        self.ttl = config.cache_ttl
        self.prefix = "noise_filter:"
    
    def get_filtered_moves(self, symbol: str, date: str) -> Optional[list]:
        """Get cached filtered moves for symbol and date.
        
        Args:
            symbol: Stock symbol
            date: Date in YYYY-MM-DD format
            
        Returns:
            List of filtered moves or None if not cached
        """
        if not self.redis:
            return None
        
        key = f"{self.prefix}moves:{symbol}:{date}"
        try:
            cached = self.redis.get(key)
            if cached:
                return json.loads(cached)
        except Exception:
            pass
        
        return None
    
    def set_filtered_moves(self, symbol: str, date: str, moves: list) -> bool:
        """Cache filtered moves for symbol and date.
        
        Args:
            symbol: Stock symbol
            date: Date in YYYY-MM-DD format
            moves: List of filtered moves
            
        Returns:
            True if cached successfully
        """
        if not self.redis:
            return False
        
        key = f"{self.prefix}moves:{symbol}:{date}"
        try:
            self.redis.setex(
                key,
                self.ttl,
                json.dumps(moves, default=str)
            )
            return True
        except Exception:
            return False
    
    def get_adaptive_threshold(self, symbol: str) -> Optional[float]:
        """Get cached adaptive threshold for symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Cached threshold or None
        """
        if not self.redis:
            return None
        
        key = f"{self.prefix}threshold:{symbol}"
        try:
            cached = self.redis.get(key)
            if cached:
                return float(cached)
        except Exception:
            pass
        
        return None
    
    def set_adaptive_threshold(self, symbol: str, threshold: float) -> bool:
        """Cache adaptive threshold for symbol.
        
        Args:
            symbol: Stock symbol
            threshold: Adaptive threshold value
            
        Returns:
            True if cached successfully
        """
        if not self.redis:
            return False
        
        key = f"{self.prefix}threshold:{symbol}"
        try:
            self.redis.setex(
                key,
                self.ttl,
                str(threshold)
            )
            return True
        except Exception:
            return False
    
    def invalidate_symbol(self, symbol: str) -> bool:
        """Invalidate all cache for a symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            True if invalidated successfully
        """
        if not self.redis:
            return False
        
        try:
            pattern = f"{self.prefix}*:{symbol}:*"
            keys = self.redis.keys(pattern)
            if keys:
                self.redis.delete(*keys)
            return True
        except Exception:
            return False
    
    def clear_all(self) -> bool:
        """Clear all noise filter cache.
        
        Returns:
            True if cleared successfully
        """
        if not self.redis:
            return False
        
        try:
            pattern = f"{self.prefix}*"
            keys = self.redis.keys(pattern)
            if keys:
                self.redis.delete(*keys)
            return True
        except Exception:
            return False
    
    def get_stats(self) -> dict:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        if not self.redis:
            return {"enabled": False}
        
        try:
            pattern = f"{self.prefix}*"
            keys = self.redis.keys(pattern)
            return {
                "enabled": True,
                "total_keys": len(keys),
                "ttl": self.ttl,
                "prefix": self.prefix
            }
        except Exception:
            return {"enabled": False, "error": "Cache unavailable"}
