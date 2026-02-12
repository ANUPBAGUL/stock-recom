"""Tests for ingestion service."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from services.ingestion.service import IngestionService
from services.ingestion.config import IngestionConfig
from services.ingestion.circuit_breaker import CircuitBreaker
from services.ingestion.rate_limiter import RateLimiter
from services.ingestion.sources.base import PriceCandle, PriceData


@pytest.fixture
def config():
    """Create test configuration."""
    return IngestionConfig(
        alpha_vantage={'api_key': 'test_key'},
        parallel_workers=2
    )


@pytest.fixture
def mock_db():
    """Create mock database."""
    return Mock()


@pytest.fixture
def service(config, mock_db):
    """Create ingestion service."""
    service = IngestionService(config, mock_db)
    service.repo = Mock()
    return service


def create_test_price_data(symbol='AAPL', num_candles=10):
    """Create test price data."""
    candles = []
    base_time = datetime.utcnow()
    
    for i in range(num_candles):
        timestamp = base_time - timedelta(minutes=5*i)
        candles.append(PriceCandle(
            symbol=symbol,
            timestamp=timestamp,
            open=100.0 + i,
            high=101.0 + i,
            low=99.0 + i,
            close=100.5 + i,
            volume=1000000,
            source='test'
        ))
    
    return PriceData(
        symbol=symbol,
        candles=candles,
        source='test',
        fetched_at=datetime.utcnow()
    )


class TestCircuitBreaker:
    """Test circuit breaker."""
    
    def test_circuit_breaker_closed_initially(self):
        """Test circuit breaker starts closed."""
        cb = CircuitBreaker(failure_threshold=3)
        assert cb.is_open() is False
    
    def test_circuit_breaker_opens_after_failures(self):
        """Test circuit breaker opens after threshold."""
        cb = CircuitBreaker(failure_threshold=3)
        
        for _ in range(3):
            cb.record_failure()
        
        assert cb.is_open() is True
    
    def test_circuit_breaker_closes_on_success(self):
        """Test circuit breaker closes on success."""
        cb = CircuitBreaker(failure_threshold=3)
        
        cb.record_failure()
        cb.record_success()
        
        assert cb.is_open() is False


class TestRateLimiter:
    """Test rate limiter."""
    
    def test_rate_limiter_allows_requests(self):
        """Test rate limiter allows requests."""
        limiter = RateLimiter(calls=5, period=60)
        
        for _ in range(5):
            assert limiter.allow() is True
    
    def test_rate_limiter_blocks_excess(self):
        """Test rate limiter blocks excess requests."""
        limiter = RateLimiter(calls=5, period=60)
        
        for _ in range(5):
            limiter.allow()
        
        assert limiter.allow() is False
    
    def test_rate_limiter_wait_time(self):
        """Test rate limiter wait time."""
        limiter = RateLimiter(calls=5, period=60)
        
        for _ in range(5):
            limiter.allow()
        
        wait = limiter.wait_time()
        assert wait > 0


class TestIngestionService:
    """Test ingestion service."""
    
    def test_service_initialization(self, service):
        """Test service initializes correctly."""
        assert service.config is not None
        assert len(service.price_sources) == 2
        assert len(service.circuit_breakers) == 2
        assert len(service.rate_limiters) == 2
    
    def test_fetch_with_fallback_success(self, service):
        """Test successful fetch from primary source."""
        test_data = create_test_price_data()
        
        service.price_sources['alpha_vantage'].fetch_prices = Mock(
            return_value=test_data
        )
        
        result = service.fetch_price_data_with_fallback('AAPL')
        
        assert result.source == 'alpha_vantage'
        assert len(result.candles) == 10
    
    def test_fetch_with_fallback_to_backup(self, service):
        """Test fallback to backup source."""
        test_data = create_test_price_data()
        
        service.price_sources['alpha_vantage'].fetch_prices = Mock(
            side_effect=Exception("Primary failed")
        )
        service.price_sources['yahoo_finance'].fetch_prices = Mock(
            return_value=test_data
        )
        
        result = service.fetch_price_data_with_fallback('AAPL')
        
        assert result.source == 'yahoo_finance'
    
    def test_ingest_price_data(self, service):
        """Test ingesting price data."""
        test_data = create_test_price_data()
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        
        service.ingest_price_data(test_data)
        
        assert service.repo.insert_price_candle.call_count == 10
    
    def test_ingest_price_data_with_duplicates(self, service):
        """Test ingesting with duplicate detection."""
        test_data = create_test_price_data(num_candles=5)
        
        # First 3 are duplicates, last 2 are new
        def is_duplicate(key):
            return 'AAPL_' in key and int(key.split('_')[1]) < 3
        
        service.repo.exists_by_idempotency_key = Mock(side_effect=is_duplicate)
        
        service.ingest_price_data(test_data)
        
        # Only 2 new candles should be inserted
        assert service.repo.insert_price_candle.call_count == 2
    
    def test_get_source_health(self, service):
        """Test getting source health."""
        service.price_sources['alpha_vantage'].test_connection = Mock(return_value=True)
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=True)
        
        health = service.get_source_health()
        
        assert health['alpha_vantage']['healthy'] is True
        assert health['yahoo_finance']['healthy'] is True
    
    def test_health_check_passes(self, service):
        """Test health check passes."""
        service.price_sources['alpha_vantage'].test_connection = Mock(return_value=True)
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=False)
        
        assert service.health_check() is True
    
    def test_health_check_fails(self, service):
        """Test health check fails."""
        service.price_sources['alpha_vantage'].test_connection = Mock(return_value=False)
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=False)
        
        assert service.health_check() is False
    
    def test_idempotency_key_generation(self, service):
        """Test idempotency key generation."""
        symbol = 'AAPL'
        timestamp = datetime(2024, 1, 15, 10, 30, 0)
        source = 'alpha_vantage'
        
        key = service._generate_idempotency_key(symbol, timestamp, source)
        
        assert symbol in key
        assert source in key
        assert '2024-01-15' in key
    
    def test_ingest_all_symbols(self, service):
        """Test ingesting multiple symbols."""
        test_data = create_test_price_data()
        
        service.fetch_price_data_with_fallback = Mock(return_value=test_data)
        service.ingest_price_data = Mock()
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        
        symbols = ['AAPL', 'GOOGL', 'MSFT']
        result = service.ingest_all_symbols(symbols)
        
        assert result['success'] == 3
        assert result['total_candles'] == 30


class TestDataValidation:
    """Test data validation."""
    
    def test_price_candle_validation_valid(self):
        """Test valid price candle."""
        candle = PriceCandle(
            symbol='AAPL',
            timestamp=datetime.utcnow(),
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.5,
            volume=1000000,
            source='test'
        )
        
        assert candle.symbol == 'AAPL'
        assert candle.high >= candle.low
    
    def test_price_candle_validation_invalid_high_low(self):
        """Test invalid high < low."""
        with pytest.raises(ValueError):
            PriceCandle(
                symbol='AAPL',
                timestamp=datetime.utcnow(),
                open=100.0,
                high=95.0,  # Invalid: high < low
                low=98.0,
                close=100.5,
                volume=1000000,
                source='test'
            )
    
    def test_price_candle_validation_invalid_close(self):
        """Test invalid close outside range."""
        with pytest.raises(ValueError):
            PriceCandle(
                symbol='AAPL',
                timestamp=datetime.utcnow(),
                open=100.0,
                high=101.0,
                low=99.0,
                close=102.0,  # Invalid: close > high
                volume=1000000,
                source='test'
            )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
