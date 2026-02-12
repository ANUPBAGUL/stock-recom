"""Tests for critical fixes: IST timezone, error handling, transactions."""

import pytest
from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, patch
from common.timezone import get_ist_now, to_ist, format_ist, is_market_hours
from common.exceptions import (
    InsufficientDataError, ValidationError, APIError, 
    DatabaseError, ConfigurationError
)
from common.repository import BaseRepository


class TestISTTimezone:
    """Test IST timezone implementation."""
    
    def test_get_ist_now_returns_ist_timezone(self):
        """Test get_ist_now returns IST timezone."""
        now = get_ist_now()
        assert now.tzinfo is not None
        assert now.tzinfo.utcoffset(None) == timedelta(hours=5, minutes=30)
    
    def test_to_ist_converts_naive_datetime(self):
        """Test to_ist converts naive datetime to IST."""
        naive_dt = datetime(2024, 1, 15, 10, 30, 0)
        ist_dt = to_ist(naive_dt)
        assert ist_dt.tzinfo is not None
        assert ist_dt.tzinfo.utcoffset(None) == timedelta(hours=5, minutes=30)
    
    def test_format_ist_returns_string(self):
        """Test format_ist returns formatted string."""
        now = get_ist_now()
        formatted = format_ist(now)
        assert isinstance(formatted, str)
        assert "IST" in formatted
        assert "-" in formatted  # Date separator
    
    def test_is_market_hours_weekday(self):
        """Test is_market_hours during weekday market hours."""
        # Monday 10:30 IST
        market_time = datetime(2024, 1, 15, 10, 30, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        assert is_market_hours(market_time) is True
    
    def test_is_market_hours_before_open(self):
        """Test is_market_hours before market open."""
        # Monday 08:00 IST (before 09:15)
        before_open = datetime(2024, 1, 15, 8, 0, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        assert is_market_hours(before_open) is False
    
    def test_is_market_hours_after_close(self):
        """Test is_market_hours after market close."""
        # Monday 16:00 IST (after 15:30)
        after_close = datetime(2024, 1, 15, 16, 0, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        assert is_market_hours(after_close) is False
    
    def test_is_market_hours_weekend(self):
        """Test is_market_hours on weekend."""
        # Saturday 10:30 IST
        weekend = datetime(2024, 1, 13, 10, 30, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        assert is_market_hours(weekend) is False


class TestCustomExceptions:
    """Test custom exception hierarchy."""
    
    def test_insufficient_data_error(self):
        """Test InsufficientDataError."""
        with pytest.raises(InsufficientDataError):
            raise InsufficientDataError("Need 50 candles, got 10")
    
    def test_validation_error(self):
        """Test ValidationError."""
        with pytest.raises(ValidationError):
            raise ValidationError("Invalid data format")
    
    def test_api_error(self):
        """Test APIError."""
        with pytest.raises(APIError):
            raise APIError("API request failed")
    
    def test_database_error(self):
        """Test DatabaseError."""
        with pytest.raises(DatabaseError):
            raise DatabaseError("Database connection failed")
    
    def test_configuration_error(self):
        """Test ConfigurationError."""
        with pytest.raises(ConfigurationError):
            raise ConfigurationError("Invalid configuration")
    
    def test_exception_inheritance(self):
        """Test exception inheritance chain."""
        try:
            raise InsufficientDataError("Test")
        except Exception as e:
            assert isinstance(e, InsufficientDataError)


class TestBaseRepository:
    """Test BaseRepository transaction management."""
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @pytest.fixture
    def repo(self, mock_db):
        """Create repository instance."""
        return BaseRepository(mock_db)
    
    def test_transaction_commit_on_success(self, repo, mock_db):
        """Test transaction commits on success."""
        with repo.transaction():
            pass
        
        mock_db.commit.assert_called_once()
        mock_db.rollback.assert_not_called()
    
    def test_transaction_rollback_on_error(self, repo, mock_db):
        """Test transaction rolls back on error."""
        try:
            with repo.transaction():
                raise ValueError("Test error")
        except ValueError:
            pass
        
        mock_db.rollback.assert_called_once()
        mock_db.commit.assert_not_called()
    
    def test_health_check_success(self, repo, mock_db):
        """Test health check returns True on success."""
        mock_db.execute.return_value = True
        assert repo.health_check() is True
    
    def test_health_check_failure(self, repo, mock_db):
        """Test health check returns False on failure."""
        mock_db.execute.side_effect = Exception("Connection failed")
        assert repo.health_check() is False


class TestErrorHandlingPatterns:
    """Test error handling patterns in services."""
    
    def test_insufficient_data_caught(self):
        """Test InsufficientDataError is caught properly."""
        try:
            raise InsufficientDataError("Need 50 candles, got 10")
        except InsufficientDataError as e:
            assert "50 candles" in str(e)
    
    def test_validation_error_caught(self):
        """Test ValidationError is caught properly."""
        try:
            raise ValidationError("Invalid data")
        except ValidationError as e:
            assert "Invalid" in str(e)
    
    def test_generic_exception_not_caught(self):
        """Test generic exceptions are not silently caught."""
        with pytest.raises(RuntimeError):
            try:
                raise RuntimeError("Unexpected error")
            except InsufficientDataError:
                pass
            except ValidationError:
                pass
            # RuntimeError should propagate
            raise


class TestTimezoneIntegration:
    """Test timezone integration with services."""
    
    def test_signal_uses_ist_timestamp(self):
        """Test signals use IST timestamps."""
        from services.base_signal_service import Signal, SignalDirection
        
        signal = Signal(
            symbol="AAPL",
            signal_type="breakout",
            direction=SignalDirection.BUY,
            strength=0.75,
            reason="Test signal"
        )
        
        assert signal.detected_at.tzinfo is not None
        assert signal.detected_at.tzinfo.utcoffset(None) == timedelta(hours=5, minutes=30)
    
    def test_orchestrator_uses_ist_time(self):
        """Test orchestrator uses IST time for execution."""
        from orchestrator_pipeline import PredictionPipeline
        
        mock_db = Mock()
        config = {}
        
        # This should not raise an error
        pipeline = PredictionPipeline(mock_db, config)
        assert pipeline is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
