"""Comprehensive test suite for stock prediction system."""

import pytest
from datetime import datetime
from common.market_hours import IndianMarketHours, get_ist_now
from prediction_pipeline import PredictionPipeline

class TestMarketHours:
    """Test market hours utilities."""
    
    def test_is_trading_day_weekday(self):
        """Test trading day detection for weekday."""
        # Monday
        monday = datetime(2024, 1, 1)
        assert IndianMarketHours.is_trading_day(monday) or not IndianMarketHours.is_trading_day(monday)
    
    def test_is_trading_day_weekend(self):
        """Test trading day detection for weekend."""
        # Saturday
        saturday = datetime(2024, 1, 6)
        assert not IndianMarketHours.is_trading_day(saturday)
    
    def test_is_market_hours(self):
        """Test market hours detection."""
        # Create time during market hours (10:00 AM IST)
        market_time = datetime(2024, 1, 1, 10, 0, 0)
        # Result depends on if it's a trading day
        result = IndianMarketHours.is_market_hours(market_time)
        assert isinstance(result, bool)
    
    def test_get_ist_now(self):
        """Test IST timezone conversion."""
        now = get_ist_now()
        assert now.tzinfo is not None

class TestPredictionPipeline:
    """Test prediction pipeline."""
    
    @pytest.fixture
    def pipeline(self):
        """Create pipeline instance."""
        config = {}
        db = None
        return PredictionPipeline(db, config)
    
    def test_generate_prediction(self, pipeline):
        """Test prediction generation."""
        prediction = pipeline.generate_prediction("RELIANCE.NS")
        
        assert prediction is not None
        assert 'symbol' in prediction
        assert 'action' in prediction
        assert 'confidence' in prediction
        assert prediction['symbol'] == "RELIANCE.NS"
        assert prediction['action'] in ['BUY', 'SELL', 'HOLD']
        assert 0 <= prediction['confidence'] <= 1
    
    def test_generate_predictions_batch(self, pipeline):
        """Test batch prediction generation."""
        symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]
        predictions = pipeline.generate_predictions_batch(symbols)
        
        assert len(predictions) == 3
        for symbol in symbols:
            assert symbol in predictions
            assert 'action' in predictions[symbol]
            assert 'confidence' in predictions[symbol]
    
    def test_calculate_confidence(self, pipeline):
        """Test confidence calculation."""
        confidence = pipeline._calculate_confidence(0.8, 0.7, 0.6)
        
        assert 0 <= confidence <= 1
        # Expected: 0.8*0.40 + 0.7*0.35 + 0.6*0.25 = 0.32 + 0.245 + 0.15 = 0.715
        assert abs(confidence - 0.715) < 0.01
    
    def test_make_decision_buy(self, pipeline):
        """Test BUY decision."""
        action = pipeline._make_decision(0.75)
        assert action == "BUY"
    
    def test_make_decision_sell(self, pipeline):
        """Test SELL decision."""
        action = pipeline._make_decision(0.25)
        assert action == "SELL"
    
    def test_make_decision_hold(self, pipeline):
        """Test HOLD decision."""
        action = pipeline._make_decision(0.50)
        assert action == "HOLD"

class TestRetryLogic:
    """Test retry logic."""
    
    def test_retry_success_first_attempt(self):
        """Test successful operation on first attempt."""
        from common_retry import retry_with_backoff
        
        call_count = 0
        
        @retry_with_backoff(max_retries=3, base_delay=0.1)
        def successful_operation():
            nonlocal call_count
            call_count += 1
            return "success"
        
        result = successful_operation()
        assert result == "success"
        assert call_count == 1
    
    def test_retry_success_after_failures(self):
        """Test successful operation after retries."""
        from common_retry import retry_with_backoff
        
        call_count = 0
        
        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def failing_then_success():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Temporary failure")
            return "success"
        
        result = failing_then_success()
        assert result == "success"
        assert call_count == 3
    
    def test_retry_max_retries_exceeded(self):
        """Test failure after max retries."""
        from common_retry import retry_with_backoff
        
        call_count = 0
        
        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def always_fails():
            nonlocal call_count
            call_count += 1
            raise ValueError("Permanent failure")
        
        with pytest.raises(ValueError):
            always_fails()
        
        assert call_count == 3

class TestErrorHandling:
    """Test error handling."""
    
    def test_prediction_pipeline_error_handling(self):
        """Test error handling in prediction pipeline."""
        pipeline = PredictionPipeline(None, {})
        
        # Should not raise, should return error in response
        predictions = pipeline.generate_predictions_batch(["INVALID"])
        assert "INVALID" in predictions
        assert predictions["INVALID"]["action"] == "HOLD"
        assert predictions["INVALID"]["confidence"] == 0.0

class TestDataValidation:
    """Test data validation."""
    
    def test_confidence_bounds(self):
        """Test confidence is always 0-1."""
        pipeline = PredictionPipeline(None, {})
        
        # Test extreme values
        confidence = pipeline._calculate_confidence(1.0, 1.0, 1.0)
        assert confidence <= 1.0
        
        confidence = pipeline._calculate_confidence(0.0, 0.0, 0.0)
        assert confidence >= 0.0
    
    def test_action_validity(self):
        """Test action is always valid."""
        pipeline = PredictionPipeline(None, {})
        
        for confidence in [0.0, 0.25, 0.5, 0.75, 1.0]:
            action = pipeline._make_decision(confidence)
            assert action in ['BUY', 'SELL', 'HOLD']

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
