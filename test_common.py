import pytest
from common.exceptions import ValidationError
from common.validators import (
    validate_symbol,
    validate_price,
    validate_volume,
    validate_confidence,
    validate_ohlc
)
from common.retry import retry
import time

class TestValidators:
    def test_validate_symbol_valid(self):
        assert validate_symbol("AAPL") == True
    
    def test_validate_symbol_invalid_empty(self):
        with pytest.raises(ValidationError):
            validate_symbol("")
    
    def test_validate_symbol_too_long(self):
        with pytest.raises(ValidationError):
            validate_symbol("VERYLONGSYMBOL")
    
    def test_validate_price_valid(self):
        assert validate_price(150.50) == True
    
    def test_validate_price_negative(self):
        with pytest.raises(ValidationError):
            validate_price(-10.0)
    
    def test_validate_price_too_high(self):
        with pytest.raises(ValidationError):
            validate_price(2000000.0)
    
    def test_validate_volume_valid(self):
        assert validate_volume(1000000) == True
    
    def test_validate_volume_negative(self):
        with pytest.raises(ValidationError):
            validate_volume(-100)
    
    def test_validate_confidence_valid(self):
        assert validate_confidence(0.75) == True
    
    def test_validate_confidence_invalid(self):
        with pytest.raises(ValidationError):
            validate_confidence(1.5)
    
    def test_validate_ohlc_valid(self):
        assert validate_ohlc(100, 105, 95, 102) == True
    
    def test_validate_ohlc_invalid_high_low(self):
        with pytest.raises(ValidationError):
            validate_ohlc(100, 95, 105, 102)
    
    def test_validate_ohlc_close_out_of_range(self):
        with pytest.raises(ValidationError):
            validate_ohlc(100, 105, 95, 110)

class TestRetry:
    def test_retry_success_first_attempt(self):
        call_count = 0
        
        @retry(max_attempts=3)
        def success_func():
            nonlocal call_count
            call_count += 1
            return "success"
        
        result = success_func()
        assert result == "success"
        assert call_count == 1
    
    def test_retry_success_after_failures(self):
        call_count = 0
        
        @retry(max_attempts=3, initial_delay=0.01)
        def eventually_succeeds():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Not yet")
            return "success"
        
        result = eventually_succeeds()
        assert result == "success"
        assert call_count == 3
    
    def test_retry_max_attempts_exceeded(self):
        @retry(max_attempts=2, initial_delay=0.01)
        def always_fails():
            raise ValueError("Always fails")
        
        with pytest.raises(ValueError):
            always_fails()
    
    def test_retry_backoff(self):
        call_times = []
        
        @retry(max_attempts=3, initial_delay=0.01, backoff_multiplier=2.0)
        def track_calls():
            call_times.append(time.time())
            if len(call_times) < 3:
                raise ValueError("Retry")
            return "success"
        
        result = track_calls()
        assert result == "success"
        assert len(call_times) == 3
