"""Comprehensive system test suite."""

import pytest
from datetime import datetime, timedelta
import pytz
import pandas as pd
import numpy as np

# Import all modules
from common.timezone import (
    get_ist_now, to_ist, to_utc, is_market_hours,
    get_next_market_open, get_market_close
)
from common.rate_limit import (
    TokenBucket, SymbolBatcher, APIRateLimitOptimizer,
    RateLimitConfig, get_config
)
from common.cache import InMemoryCache, PriceDataCache
from common.indicators import (
    IndicatorValidator, IndicatorConfig,
    RSICalculator, MACDCalculator, ADXCalculator,
    AdaptiveClusteringTolerance
)
from common.signal_strength import (
    SignalStrengthWeights, SignalStrengthCalculator
)


# TEST SUITE 1: TIMEZONE SYSTEM
# =============================

class TestTimezoneSystem:
    """Test IST timezone system."""
    
    def test_market_hours_detection(self):
        """Test market hours detection."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        
        # During market hours (2 PM IST on Monday)
        market_time = ist_tz.localize(datetime(2024, 1, 15, 14, 0, 0))
        assert is_market_hours(market_time) == True
        
        # Before market (8 AM IST)
        before = ist_tz.localize(datetime(2024, 1, 15, 8, 0, 0))
        assert is_market_hours(before) == False
        
        # After market (4 PM IST)
        after = ist_tz.localize(datetime(2024, 1, 15, 16, 0, 0))
        assert is_market_hours(after) == False
        
        # Weekend
        weekend = ist_tz.localize(datetime(2024, 1, 13, 14, 0, 0))
        assert is_market_hours(weekend) == False
    
    def test_timezone_conversions(self):
        """Test UTC <-> IST conversions."""
        utc_time = datetime(2024, 1, 15, 9, 0, 0, tzinfo=pytz.UTC)
        ist_time = to_ist(utc_time)
        
        assert ist_time.hour == 14
        assert ist_time.minute == 30
        
        # Convert back
        back_to_utc = to_utc(ist_time)
        assert back_to_utc.hour == 9
        assert back_to_utc.minute == 0
    
    def test_next_market_open(self):
        """Test next market open calculation."""
        next_open = get_next_market_open()
        assert next_open.hour == 9
        assert next_open.minute == 15


# TEST SUITE 2: RATE LIMIT SYSTEM
# ================================

class TestRateLimitSystem:
    """Test rate limiting system."""
    
    def test_token_bucket(self):
        """Test token bucket rate limiter."""
        config = RateLimitConfig(
            calls_per_minute=5,
            calls_per_hour=300,
            calls_per_day=5000,
            batch_size=1
        )
        bucket = TokenBucket(config)
        
        # First 5 should succeed
        for _ in range(5):
            assert bucket.allow() == True
        
        # 6th should fail
        assert bucket.allow() == False
    
    def test_symbol_batcher(self):
        """Test symbol batching."""
        batcher = SymbolBatcher(batch_size=10)
        symbols = [f'SYM{i}' for i in range(25)]
        
        batches = batcher.batch(symbols)
        assert len(batches) == 3
        assert len(batches[0]) == 10
        assert len(batches[2]) == 5
    
    def test_api_optimizer(self):
        """Test API rate limit optimizer."""
        config = get_config('yahoo_finance')
        optimizer = APIRateLimitOptimizer(config)
        
        strategy = optimizer.calculate_fetch_strategy(1000, 5)
        assert strategy['feasible'] == True
        assert strategy['total_symbols'] == 1000


# TEST SUITE 3: CACHE SYSTEM
# ===========================

class TestCacheSystem:
    """Test caching system."""
    
    def test_in_memory_cache(self):
        """Test in-memory cache."""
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


# TEST SUITE 4: INDICATOR SYSTEM
# ===============================

class TestIndicatorSystem:
    """Test technical indicator system."""
    
    def create_test_data(self, length=50):
        """Create test price data."""
        dates = pd.date_range('2024-01-01', periods=length)
        data = pd.DataFrame({
            'close': np.random.uniform(100, 110, length),
            'high': np.random.uniform(105, 115, length),
            'low': np.random.uniform(95, 105, length),
            'volume': np.random.uniform(1000000, 2000000, length)
        }, index=dates)
        return data
    
    def test_indicator_validation(self):
        """Test indicator validation."""
        config = IndicatorConfig()
        validator = IndicatorValidator(config)
        
        # Insufficient data
        validation = validator.validate_all(10)
        assert validation['rsi'] == False
        assert validation['macd'] == False
        
        # Sufficient data
        validation = validator.validate_all(30)
        assert validation['rsi'] == True
        assert validation['macd'] == True
    
    def test_rsi_calculation(self):
        """Test RSI calculation."""
        config = IndicatorConfig()
        rsi_calc = RSICalculator(config)
        
        data = self.create_test_data(30)
        result = rsi_calc.calculate(data)
        
        assert result is not None
        assert 0 <= result['value'] <= 100
    
    def test_macd_calculation(self):
        """Test MACD calculation."""
        config = IndicatorConfig()
        macd_calc = MACDCalculator(config)
        
        data = self.create_test_data(30)
        result = macd_calc.calculate(data)
        
        assert result is not None
        assert 'macd' in result
        assert 'histogram' in result
    
    def test_adx_calculation(self):
        """Test ADX calculation."""
        config = IndicatorConfig()
        adx_calc = ADXCalculator(config)
        
        data = self.create_test_data(30)
        result = adx_calc.calculate(data)
        
        assert result is not None
        assert 0 <= result['value'] <= 100
    
    def test_adaptive_tolerance(self):
        """Test adaptive clustering tolerance."""
        tolerance_calc = AdaptiveClusteringTolerance()
        
        # Penny stock, low volatility
        tol1 = tolerance_calc.calculate(price=2.0, volatility_pct=1.0)
        
        # Large cap, high volatility
        tol2 = tolerance_calc.calculate(price=150.0, volatility_pct=6.0)
        
        # Penny stock should have higher tolerance
        assert tol1 > tol2
        assert 0.005 <= tol1 <= 0.05
        assert 0.005 <= tol2 <= 0.05


# TEST SUITE 5: SIGNAL STRENGTH SYSTEM
# =====================================

class TestSignalStrengthSystem:
    """Test signal strength system."""
    
    def test_signal_strength_weights(self):
        """Test signal strength weights."""
        weights = SignalStrengthWeights(
            breakout_magnitude=0.30,
            breakout_touches=0.40,
            breakout_age=0.30,
            momentum_rsi=0.33,
            momentum_macd=0.33,
            momentum_adx=0.34
        )
        
        assert weights.validate() == True
    
    def test_invalid_weights(self):
        """Test invalid weights."""
        invalid_weights = SignalStrengthWeights(
            breakout_magnitude=0.50,
            breakout_touches=0.50,
            breakout_age=0.50
        )
        
        assert invalid_weights.validate() == False
    
    def test_signal_strength_calculator(self):
        """Test signal strength calculator."""
        weights = SignalStrengthWeights()
        calc = SignalStrengthCalculator(weights)
        
        # Test momentum strength
        strength = calc.momentum.calculate(
            rsi_value=65,
            macd_histogram=0.15,
            adx_value=30,
            direction='BUY'
        )
        
        assert 0 <= strength <= 1
    
    def test_weight_updates(self):
        """Test weight updates."""
        weights = SignalStrengthWeights()
        calc = SignalStrengthCalculator(weights)
        
        new_weights = SignalStrengthWeights(
            momentum_rsi=0.30,
            momentum_macd=0.35,
            momentum_adx=0.35
        )
        
        calc.update_weights(new_weights)
        assert calc.weights == new_weights


# TEST SUITE 6: INTEGRATION TESTS
# ================================

class TestIntegration:
    """Integration tests."""
    
    def test_timezone_with_market_hours(self):
        """Test timezone with market hours."""
        ist_tz = pytz.timezone('Asia/Kolkata')
        market_time = ist_tz.localize(datetime(2024, 1, 15, 14, 0, 0))
        
        assert is_market_hours(market_time) == True
        
        # Convert to UTC
        utc_time = to_utc(market_time)
        assert utc_time.hour == 8
        assert utc_time.minute == 30
    
    def test_rate_limit_with_cache(self):
        """Test rate limiting with caching."""
        config = get_config('yahoo_finance')
        optimizer = APIRateLimitOptimizer(config)
        cache = InMemoryCache(max_entries=1000)
        
        strategy = optimizer.calculate_fetch_strategy(1000, 5)
        assert strategy['feasible'] == True
        
        # Cache should work
        cache.set('AAPL', {'price': 100})
        assert cache.get('AAPL') == {'price': 100}
    
    def test_indicator_with_strength_calculation(self):
        """Test indicator with strength calculation."""
        config = IndicatorConfig()
        validator = IndicatorValidator(config)
        rsi_calc = RSICalculator(config)
        
        # Create test data
        dates = pd.date_range('2024-01-01', periods=30)
        data = pd.DataFrame({
            'close': np.random.uniform(100, 110, 30)
        }, index=dates)
        
        # Validate
        validation = validator.validate_all(len(data))
        assert validation['rsi'] == True
        
        # Calculate
        rsi = rsi_calc.calculate(data)
        assert rsi is not None
        
        # Calculate strength
        weights = SignalStrengthWeights()
        calc = SignalStrengthCalculator(weights)
        
        strength = calc.momentum.calculate(
            rsi_value=rsi['value'],
            macd_histogram=0.1,
            adx_value=25,
            direction='BUY'
        )
        
        assert 0 <= strength <= 1


# TEST SUITE 7: EDGE CASES
# ========================

class TestEdgeCases:
    """Test edge cases."""
    
    def test_insufficient_data_handling(self):
        """Test handling of insufficient data."""
        config = IndicatorConfig()
        validator = IndicatorValidator(config)
        
        # Very small dataset
        validation = validator.validate_all(5)
        assert validation['rsi'] == False
        assert validation['macd'] == False
        assert validation['adx'] == False
    
    def test_extreme_prices(self):
        """Test extreme price values."""
        tolerance_calc = AdaptiveClusteringTolerance()
        
        # Very low price
        tol_low = tolerance_calc.calculate(price=0.01, volatility_pct=1.0)
        assert 0.005 <= tol_low <= 0.05
        
        # Very high price
        tol_high = tolerance_calc.calculate(price=10000, volatility_pct=1.0)
        assert 0.005 <= tol_high <= 0.05
    
    def test_extreme_volatility(self):
        """Test extreme volatility."""
        tolerance_calc = AdaptiveClusteringTolerance()
        
        # Very low volatility
        tol_low = tolerance_calc.calculate(price=100, volatility_pct=0.1)
        
        # Very high volatility
        tol_high = tolerance_calc.calculate(price=100, volatility_pct=10.0)
        
        # High volatility should have higher tolerance
        assert tol_high > tol_low


# RUN ALL TESTS
# =============

if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
