"""Tests for timezone and rate limit utilities."""

import pytest
from datetime import datetime, timedelta
import pytz
import time

from common.timezone import (
    get_ist_now, get_utc_now, to_ist, to_utc,
    is_market_hours, get_next_market_open, get_market_close,
    format_ist, parse_ist
)
from common.rate_limit import (
    TokenBucket, SymbolBatcher, RateLimitedQueue,
    APIRateLimitOptimizer, RateLimitConfig, get_config
)
from common.cache import (
    InMemoryCache, PriceDataCache, SmartRefreshStrategy,
    CacheEntry, CacheStats
)


# TIMEZONE TESTS
# ==============

class TestTimezone:
    """Test timezone utilities."""
    
    def test_ist_now(self):
        """Test getting current IST time."""
        now = get_ist_now()
        assert now.tzinfo.zone == 'Asia/Kolkata'
    
    def test_utc_now(self):
        """Test getting current UTC time."""
        now = get_utc_now()
        assert now.tzinfo.zone == 'UTC'
    
    def test_to_ist_conversion(self):
        """Test UTC to IST conversion."""
        utc_time = datetime(2024, 1, 15, 9, 0, 0, tzinfo=pytz.UTC)
        ist_time = to_ist(utc_time)
        
        assert ist_time.hour == 14
        assert ist_time.minute == 30
        assert ist_time.tzinfo.zone == 'Asia/Kolkata'
    
    def test_to_utc_conversion(self):
        """Test IST to UTC conversion."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        ist_time = ist_tz.localize(datetime(2024, 1, 15, 14, 30, 0))
        utc_time = to_utc(ist_time)
        
        assert utc_time.hour == 9
        assert utc_time.minute == 0
        assert utc_time.tzinfo.zone == 'UTC'
    
    def test_market_hours_during_trading(self):
        """Test market hours detection during trading."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        trading_time = ist_tz.localize(datetime(2024, 1, 15, 14, 0, 0))
        assert is_market_hours(trading_time) == True
    
    def test_market_hours_before_open(self):
        """Test market hours detection before market open."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        before_open = ist_tz.localize(datetime(2024, 1, 15, 8, 0, 0))
        assert is_market_hours(before_open) == False
    
    def test_market_hours_after_close(self):
        """Test market hours detection after market close."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        after_close = ist_tz.localize(datetime(2024, 1, 15, 16, 0, 0))
        assert is_market_hours(after_close) == False
    
    def test_market_hours_weekend(self):
        """Test market hours detection on weekend."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        weekend = ist_tz.localize(datetime(2024, 1, 13, 14, 0, 0))
        assert is_market_hours(weekend) == False


class TestRateLimit:
    """Test rate limiting utilities."""
    
    def test_token_bucket_allow(self):
        """Test token bucket allows requests."""
        config = RateLimitConfig(
            calls_per_minute=5,
            calls_per_hour=300,
            calls_per_day=5000,
            batch_size=1
        )
        bucket = TokenBucket(config)
        
        for _ in range(5):
            assert bucket.allow() == True
        
        assert bucket.allow() == False
    
    def test_symbol_batcher(self):
        """Test symbol batching."""
        batcher = SymbolBatcher(batch_size=10)
        symbols = [f'SYM{i}' for i in range(25)]
        
        batches = batcher.batch(symbols)
        
        assert len(batches) == 3
        assert len(batches[0]) == 10
        assert len(batches[1]) == 10
        assert len(batches[2]) == 5
    
    def test_api_rate_limit_optimizer(self):
        """Test API rate limit optimizer."""
        config = get_config('yahoo_finance')
        optimizer = APIRateLimitOptimizer(config)
        
        strategy = optimizer.calculate_fetch_strategy(
            total_symbols=1000,
            interval_minutes=5
        )
        
        assert strategy['total_symbols'] == 1000
        assert strategy['feasible'] == True


class TestCache:
    """Test caching utilities."""
    
    def test_cache_entry_not_expired(self):
        """Test cache entry not expired."""
        entry = CacheEntry(
            data={'price': 100},
            timestamp=datetime.utcnow(),
            ttl_seconds=300,
            source='api'
        )
        
        assert entry.is_expired() == False
    
    def test_in_memory_cache_set_get(self):
        """Test in-memory cache set and get."""
        cache = InMemoryCache(max_entries=100)
        
        cache.set('key1', {'price': 100}, ttl_seconds=300)
        value = cache.get('key1')
        
        assert value == {'price': 100}
    
    def test_price_data_cache(self):
        """Test price data cache."""
        cache = InMemoryCache(max_entries=100)
        price_cache = PriceDataCache(cache)
        
        data = {'open': 100, 'high': 105, 'low': 95, 'close': 102}
        price_cache.set_prices('AAPL', data, ttl_seconds=300)
        
        cached = price_cache.get_prices('AAPL')
        assert cached == data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
