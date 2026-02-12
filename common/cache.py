"""Intelligent caching to reduce API calls."""

import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
import hashlib


@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    data: Any
    timestamp: datetime
    ttl_seconds: int
    source: str
    
    def is_expired(self) -> bool:
        """Check if cache entry is expired."""
        return datetime.utcnow() - self.timestamp > timedelta(seconds=self.ttl_seconds)
    
    def age_seconds(self) -> int:
        """Get age of cache entry in seconds."""
        return int((datetime.utcnow() - self.timestamp).total_seconds())


class InMemoryCache:
    """In-memory cache for price data."""
    
    def __init__(self, max_entries: int = 10000):
        self.cache: Dict[str, CacheEntry] = {}
        self.max_entries = max_entries
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        if entry.is_expired():
            del self.cache[key]
            return None
        
        return entry.data
    
    def set(self, key: str, data: Any, ttl_seconds: int = 300, source: str = 'api'):
        """Set value in cache."""
        if len(self.cache) >= self.max_entries:
            # Remove oldest entry
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k].timestamp)
            del self.cache[oldest_key]
        
        self.cache[key] = CacheEntry(
            data=data,
            timestamp=datetime.utcnow(),
            ttl_seconds=ttl_seconds,
            source=source
        )
    
    def clear_expired(self):
        """Remove expired entries."""
        expired_keys = [
            key for key, entry in self.cache.items()
            if entry.is_expired()
        ]
        for key in expired_keys:
            del self.cache[key]
    
    def stats(self) -> Dict:
        """Get cache statistics."""
        self.clear_expired()
        return {
            'total_entries': len(self.cache),
            'max_entries': self.max_entries,
            'utilization': len(self.cache) / self.max_entries
        }


class PriceDataCache:
    """Specialized cache for price data."""
    
    def __init__(self, cache: InMemoryCache):
        self.cache = cache
    
    def _make_key(self, symbol: str, timeframe: str = '5m') -> str:
        """Generate cache key."""
        return f"price:{symbol}:{timeframe}"
    
    def get_prices(self, symbol: str, timeframe: str = '5m') -> Optional[Dict]:
        """Get cached prices."""
        key = self._make_key(symbol, timeframe)
        return self.cache.get(key)
    
    def set_prices(
        self,
        symbol: str,
        data: Dict,
        timeframe: str = '5m',
        ttl_seconds: int = 300,
        source: str = 'api'
    ):
        """Cache prices."""
        key = self._make_key(symbol, timeframe)
        self.cache.set(key, data, ttl_seconds, source)
    
    def get_or_fetch(
        self,
        symbol: str,
        fetch_func,
        timeframe: str = '5m',
        ttl_seconds: int = 300
    ) -> Dict:
        """Get from cache or fetch if not cached."""
        cached = self.get_prices(symbol, timeframe)
        if cached:
            return cached
        
        data = fetch_func(symbol)
        self.set_prices(symbol, data, timeframe, ttl_seconds, 'api')
        return data


class SmartRefreshStrategy:
    """Determines which symbols need refresh based on age."""
    
    def __init__(self, max_age_seconds: int = 300):
        self.max_age_seconds = max_age_seconds
    
    def needs_refresh(self, cache_entry: Optional[CacheEntry]) -> bool:
        """Check if data needs refresh."""
        if cache_entry is None:
            return True
        return cache_entry.age_seconds() > self.max_age_seconds
    
    def get_refresh_priority(
        self,
        symbols: list,
        cache: InMemoryCache
    ) -> list:
        """Get symbols sorted by refresh priority (oldest first).
        
        Returns symbols that need refresh, sorted by age.
        """
        refresh_needed = []
        
        for symbol in symbols:
            key = f"price:{symbol}:5m"
            entry = cache.cache.get(key)
            
            if self.needs_refresh(entry):
                age = entry.age_seconds() if entry else float('inf')
                refresh_needed.append((symbol, age))
        
        # Sort by age (oldest first)
        refresh_needed.sort(key=lambda x: x[1], reverse=True)
        return [symbol for symbol, _ in refresh_needed]


class CacheWarmer:
    """Pre-warms cache with frequently accessed data."""
    
    def __init__(self, cache: InMemoryCache):
        self.cache = cache
    
    def warm_symbols(
        self,
        symbols: list,
        fetch_func,
        batch_size: int = 10
    ):
        """Warm cache for symbols."""
        for i in range(0, len(symbols), batch_size):
            batch = symbols[i:i + batch_size]
            for symbol in batch:
                try:
                    data = fetch_func(symbol)
                    key = f"price:{symbol}:5m"
                    self.cache.set(key, data, ttl_seconds=300, source='warmer')
                except Exception as e:
                    # Skip failed symbols
                    pass


class CacheStats:
    """Track cache performance metrics."""
    
    def __init__(self):
        self.hits = 0
        self.misses = 0
        self.evictions = 0
    
    def record_hit(self):
        """Record cache hit."""
        self.hits += 1
    
    def record_miss(self):
        """Record cache miss."""
        self.misses += 1
    
    def record_eviction(self):
        """Record cache eviction."""
        self.evictions += 1
    
    def hit_rate(self) -> float:
        """Get cache hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0
    
    def get_stats(self) -> Dict:
        """Get cache statistics."""
        return {
            'hits': self.hits,
            'misses': self.misses,
            'evictions': self.evictions,
            'hit_rate': self.hit_rate(),
            'total_requests': self.hits + self.misses
        }
