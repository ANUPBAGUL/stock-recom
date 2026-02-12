"""Rate limit optimization for tight API constraints."""

import time
import threading
from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import deque


@dataclass
class RateLimitConfig:
    """Rate limit configuration."""
    calls_per_minute: int
    calls_per_hour: int
    calls_per_day: int
    batch_size: int  # Symbols per API call
    retry_after_seconds: int = 60


class TokenBucket:
    """Token bucket rate limiter with multiple time windows."""
    
    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.lock = threading.Lock()
        
        # Tokens for different windows
        self.minute_tokens = config.calls_per_minute
        self.hour_tokens = config.calls_per_hour
        self.day_tokens = config.calls_per_day
        
        # Last refill times
        self.minute_refill = time.time()
        self.hour_refill = time.time()
        self.day_refill = time.time()
    
    def allow(self) -> bool:
        """Check if request is allowed."""
        with self.lock:
            now = time.time()
            
            # Refill minute bucket
            if now - self.minute_refill >= 60:
                self.minute_tokens = self.config.calls_per_minute
                self.minute_refill = now
            
            # Refill hour bucket
            if now - self.hour_refill >= 3600:
                self.hour_tokens = self.config.calls_per_hour
                self.hour_refill = now
            
            # Refill day bucket
            if now - self.day_refill >= 86400:
                self.day_tokens = self.config.calls_per_day
                self.day_refill = now
            
            # Check all buckets
            if (self.minute_tokens > 0 and 
                self.hour_tokens > 0 and 
                self.day_tokens > 0):
                self.minute_tokens -= 1
                self.hour_tokens -= 1
                self.day_tokens -= 1
                return True
            
            return False
    
    def wait_time(self) -> float:
        """Get seconds to wait before next request."""
        with self.lock:
            now = time.time()
            
            # Calculate wait times for each bucket
            waits = []
            
            if self.minute_tokens <= 0:
                waits.append(60 - (now - self.minute_refill))
            
            if self.hour_tokens <= 0:
                waits.append(3600 - (now - self.hour_refill))
            
            if self.day_tokens <= 0:
                waits.append(86400 - (now - self.day_refill))
            
            return max(waits) if waits else 0


class SymbolBatcher:
    """Batches symbols for efficient API calls."""
    
    def __init__(self, batch_size: int = 10):
        self.batch_size = batch_size
    
    def batch(self, symbols: List[str]) -> List[List[str]]:
        """Split symbols into batches."""
        return [
            symbols[i:i + self.batch_size]
            for i in range(0, len(symbols), self.batch_size)
        ]
    
    def get_batches_for_interval(
        self,
        symbols: List[str],
        calls_per_minute: int,
        interval_minutes: int = 5
    ) -> List[List[str]]:
        """Get batches that fit within rate limit for interval.
        
        Example: 1000 symbols, 5 calls/min, 5-min interval
        = 25 calls available in 5 minutes
        = 250 symbols per batch (if batch_size=10)
        """
        calls_available = calls_per_minute * interval_minutes
        symbols_per_call = self.batch_size
        symbols_per_interval = calls_available * symbols_per_call
        
        # Split into interval batches
        interval_batches = [
            symbols[i:i + symbols_per_interval]
            for i in range(0, len(symbols), symbols_per_interval)
        ]
        
        # Split each interval batch into API call batches
        result = []
        for interval_batch in interval_batches:
            result.extend(self.batch(interval_batch))
        
        return result


class RateLimitedQueue:
    """Queue that respects rate limits."""
    
    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.limiter = TokenBucket(config)
        self.queue = deque()
        self.lock = threading.Lock()
    
    def add(self, items: List[str]):
        """Add items to queue."""
        with self.lock:
            self.queue.extend(items)
    
    def get_next_batch(self) -> Optional[List[str]]:
        """Get next batch if rate limit allows."""
        if not self.limiter.allow():
            return None
        
        with self.lock:
            if not self.queue:
                return None
            
            batch = []
            for _ in range(self.config.batch_size):
                if self.queue:
                    batch.append(self.queue.popleft())
            
            return batch if batch else None
    
    def wait_for_next_batch(self) -> List[str]:
        """Wait and get next batch."""
        while True:
            batch = self.get_next_batch()
            if batch:
                return batch
            
            wait_time = self.limiter.wait_time()
            if wait_time > 0:
                time.sleep(min(wait_time, 1))  # Sleep max 1 second at a time


class APIRateLimitOptimizer:
    """Optimizes API calls for tight rate limits."""
    
    def __init__(self, config: RateLimitConfig):
        self.config = config
        self.batcher = SymbolBatcher(config.batch_size)
        self.queue = RateLimitedQueue(config)
    
    def calculate_fetch_strategy(
        self,
        total_symbols: int,
        interval_minutes: int = 5
    ) -> Dict:
        """Calculate optimal fetch strategy.
        
        Returns:
            {
                'total_symbols': 1000,
                'calls_per_interval': 25,
                'symbols_per_call': 10,
                'symbols_per_interval': 250,
                'intervals_needed': 4,
                'total_time_minutes': 20,
                'batches': [['AAPL', 'MSFT', ...], ...]
            }
        """
        calls_available = self.config.calls_per_minute * interval_minutes
        symbols_per_call = self.config.batch_size
        symbols_per_interval = calls_available * symbols_per_call
        
        intervals_needed = (total_symbols + symbols_per_interval - 1) // symbols_per_interval
        total_time = intervals_needed * interval_minutes
        
        return {
            'total_symbols': total_symbols,
            'calls_per_interval': calls_available,
            'symbols_per_call': symbols_per_call,
            'symbols_per_interval': symbols_per_interval,
            'intervals_needed': intervals_needed,
            'total_time_minutes': total_time,
            'feasible': total_time <= 60  # Must complete within 1 hour
        }
    
    def get_fetch_schedule(
        self,
        symbols: List[str],
        interval_minutes: int = 5
    ) -> List[Dict]:
        """Get fetch schedule for symbols.
        
        Returns list of batches with timing info.
        """
        batches = self.batcher.get_batches_for_interval(
            symbols,
            self.config.calls_per_minute,
            interval_minutes
        )
        
        schedule = []
        for i, batch in enumerate(batches):
            schedule.append({
                'batch_number': i + 1,
                'symbols': batch,
                'delay_seconds': (i * 60) // self.config.calls_per_minute,
                'estimated_time': datetime.now() + timedelta(
                    seconds=(i * 60) // self.config.calls_per_minute
                )
            })
        
        return schedule


# Predefined configurations for common APIs
RATE_LIMIT_CONFIGS = {
    'alpha_vantage_free': RateLimitConfig(
        calls_per_minute=5,
        calls_per_hour=300,
        calls_per_day=5000,
        batch_size=1  # 1 symbol per call
    ),
    'yahoo_finance': RateLimitConfig(
        calls_per_minute=120,
        calls_per_hour=2000,
        calls_per_day=50000,
        batch_size=10  # Can batch multiple symbols
    ),
    'polygon_free': RateLimitConfig(
        calls_per_minute=5,
        calls_per_hour=300,
        calls_per_day=5000,
        batch_size=1
    ),
    'nse_india': RateLimitConfig(
        calls_per_minute=60,
        calls_per_hour=3600,
        calls_per_day=86400,
        batch_size=20  # NSE allows batch queries
    ),
}


def get_config(api_name: str) -> RateLimitConfig:
    """Get rate limit config for API."""
    return RATE_LIMIT_CONFIGS.get(api_name, RATE_LIMIT_CONFIGS['yahoo_finance'])
