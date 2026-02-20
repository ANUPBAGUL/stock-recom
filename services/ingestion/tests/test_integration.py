"""Integration tests for data ingestion service."""

import pytest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch, MagicMock
import time

from services.ingestion.service import IngestionService
from services.ingestion.config import IngestionConfig
from services.ingestion.models import PriceCandle, PriceData, DataSource


@pytest.fixture
def config():
    """Create test configuration."""
    return IngestionConfig(
        upstox={'api_key': 'test', 'access_token': 'test'},
        zerodha_kite={'api_key': 'test', 'access_token': 'test'},
        angel_broking={'api_key': 'test', 'client_code': 'test', 'password': 'test', 'totp': '123456'},
        parallel_workers=2
    )


@pytest.fixture
def mock_db():
    """Create mock database."""
    return Mock()


@pytest.fixture
def service(config, mock_db):
    """Create ingestion service."""
    with patch.multiple(
        'services.ingestion.service',
        UpstoxAdapter=Mock(),
        ZerodhaKiteAdapter=Mock(),
        AngelBrokingAdapter=Mock(),
        NSEAdapter=Mock(),
        BSEAdapter=Mock(),
        YahooFinanceAdapter=Mock(),
    ):
        service = IngestionService(config, mock_db)
        service.repo = Mock()
        return service


def create_test_price_data(symbol='RELIANCE.NS', num_candles=10):
    """Create test price data."""
    candles = []
    base_time = datetime.now(timezone.utc)
    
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
            source=DataSource.UPSTOX
        ))
    
    return PriceData(
        symbol=symbol,
        candles=candles,
        source=DataSource.UPSTOX,
        fetched_at=datetime.now(timezone.utc)
    )


class TestEndToEndIngestion:
    """End-to-end ingestion tests."""
    
    def test_complete_ingestion_flow(self, service):
        """Test complete ingestion flow."""
        test_data = create_test_price_data()
        
        service.price_sources['upstox'].fetch_prices = Mock(return_value=test_data)
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        
        # Fetch and ingest
        result = service.fetch_price_data_with_fallback('RELIANCE.NS')
        service.ingest_price_data(result)
        
        # Verify
        assert result.symbol == 'RELIANCE.NS'
        assert len(result.candles) == 10
        assert service.repo.bulk_insert_candles.called
    
    def test_batch_ingestion_multiple_symbols(self, service):
        """Test batch ingestion of multiple symbols."""
        test_data = create_test_price_data()
        
        service.fetch_price_data_with_fallback = Mock(return_value=test_data)
        service.ingest_price_data = Mock()
        
        symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS']
        result = service.ingest_all_symbols(symbols)
        
        assert result['success'] == 3
        assert result['total_candles'] == 30
    
    def test_fallback_chain_execution(self, service):
        """Test fallback chain execution."""
        test_data = create_test_price_data()
        
        # First source fails, second succeeds
        service.price_sources['upstox'].fetch_prices = Mock(side_effect=Exception("Failed"))
        service.price_sources['zerodha_kite'].fetch_prices = Mock(return_value=test_data)
        
        result = service.fetch_price_data_with_fallback('RELIANCE.NS')
        
        assert result.source == DataSource.ZERODHA_KITE
        assert len(result.candles) == 10
    
    def test_idempotency_prevents_duplicates(self, service):
        """Test idempotency prevents duplicate inserts."""
        test_data = create_test_price_data(num_candles=5)
        
        # First 3 are duplicates, last 2 are new
        call_count = [0]
        
        def is_duplicate(key):
            call_count[0] += 1
            return call_count[0] <= 3
        
        service.repo.exists_by_idempotency_key = Mock(side_effect=is_duplicate)
        
        service.ingest_price_data(test_data)
        
        # Only 2 new candles should be inserted
        assert service.repo.bulk_insert_candles.call_count == 1
        inserted_candles = service.repo.bulk_insert_candles.call_args[0][0]
        assert len(inserted_candles) == 2
    
    def test_timezone_consistency(self, service):
        """Test timezone consistency throughout flow."""
        test_data = create_test_price_data()
        
        # All timestamps should be UTC
        for candle in test_data.candles:
            assert candle.timestamp.tzinfo == timezone.utc
        
        assert test_data.fetched_at.tzinfo == timezone.utc


class TestCircuitBreakerIntegration:
    """Circuit breaker integration tests."""
    
    def test_circuit_breaker_prevents_cascading_failures(self, service):
        """Test circuit breaker prevents cascading failures."""
        # Simulate failures
        for _ in range(5):
            service.circuit_breakers['upstox'].record_failure()
        
        # Circuit should be open
        assert service.circuit_breakers['upstox'].is_open()
        
        # Fetch should skip this source
        service.price_sources['upstox'].fetch_prices = Mock()
        service.price_sources['zerodha_kite'].fetch_prices = Mock(
            return_value=create_test_price_data()
        )
        
        result = service.fetch_price_data_with_fallback('RELIANCE.NS')
        
        # Should use fallback
        assert result.source == DataSource.ZERODHA_KITE
        # Primary source should not be called
        assert not service.price_sources['upstox'].fetch_prices.called
    
    def test_circuit_breaker_recovery(self, service):
        """Test circuit breaker recovery after timeout."""
        cb = service.circuit_breakers['upstox']
        
        # Open circuit
        for _ in range(5):
            cb.record_failure()
        
        assert cb.is_open()
        
        # Simulate timeout
        cb.last_failure_time = datetime.utcnow() - timedelta(seconds=61)
        
        # Should be half-open now
        assert not cb.is_open()


class TestRateLimitingIntegration:
    """Rate limiting integration tests."""
    
    def test_rate_limiter_blocks_excess_requests(self, service):
        """Test rate limiter blocks excess requests."""
        limiter = service.rate_limiters['upstox']
        
        # Allow 100 requests
        for _ in range(100):
            assert limiter.allow()
        
        # 101st should fail
        assert not limiter.allow()
    
    def test_rate_limiter_recovery(self, service):
        """Test rate limiter recovery after period."""
        limiter = service.rate_limiters['upstox']
        
        # Exhaust tokens
        for _ in range(100):
            limiter.allow()
        
        assert not limiter.allow()
        
        # Simulate time passing
        limiter.last_update = time.time() - 61
        
        # Should have tokens again
        assert limiter.allow()


class TestDataValidationIntegration:
    """Data validation integration tests."""
    
    def test_invalid_data_rejected(self, service):
        """Test invalid data is rejected."""
        # Create invalid candle (high < low)
        invalid_candle = PriceCandle(
            symbol='RELIANCE.NS',
            timestamp=datetime.now(timezone.utc),
            open=100.0,
            high=95.0,  # Invalid
            low=98.0,
            close=97.0,
            volume=1000,
            source=DataSource.UPSTOX
        )
        
        # Should raise validation error
        with pytest.raises(ValueError):
            invalid_candle
    
    def test_valid_data_accepted(self, service):
        """Test valid data is accepted."""
        valid_candle = PriceCandle(
            symbol='RELIANCE.NS',
            timestamp=datetime.now(timezone.utc),
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.5,
            volume=1000,
            source=DataSource.UPSTOX
        )
        
        assert valid_candle.symbol == 'RELIANCE.NS'
        assert valid_candle.high >= valid_candle.low


class TestMetricsIntegration:
    """Metrics integration tests."""
    
    def test_metrics_recorded_on_success(self, service):
        """Test metrics are recorded on successful fetch."""
        test_data = create_test_price_data()
        
        service.price_sources['upstox'].fetch_prices = Mock(return_value=test_data)
        
        result = service.fetch_price_data_with_fallback('RELIANCE.NS')
        
        # Verify metrics were recorded
        assert service.metrics_handler.record_fetch_success.called
    
    def test_metrics_recorded_on_error(self, service):
        """Test metrics are recorded on fetch error."""
        service.price_sources['upstox'].fetch_prices = Mock(
            side_effect=Exception("Test error")
        )
        service.price_sources['zerodha_kite'].fetch_prices = Mock(
            return_value=create_test_price_data()
        )
        
        result = service.fetch_price_data_with_fallback('RELIANCE.NS')
        
        # Verify error metrics were recorded
        assert service.metrics_handler.record_fetch_error.called


class TestHealthCheckIntegration:
    """Health check integration tests."""
    
    def test_service_health_check(self, service):
        """Test service health check."""
        service.price_sources['upstox'].test_connection = Mock(return_value=True)
        service.price_sources['zerodha_kite'].test_connection = Mock(return_value=True)
        
        assert service.health_check()
    
    def test_service_unhealthy_when_all_sources_fail(self, service):
        """Test service is unhealthy when all sources fail."""
        service.price_sources['upstox'].test_connection = Mock(return_value=False)
        service.price_sources['zerodha_kite'].test_connection = Mock(return_value=False)
        service.price_sources['angel_broking'].test_connection = Mock(return_value=False)
        service.price_sources['nse'].test_connection = Mock(return_value=False)
        service.price_sources['bse'].test_connection = Mock(return_value=False)
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=False)
        
        assert not service.health_check()


class TestPerformanceIntegration:
    """Performance integration tests."""
    
    def test_batch_insert_performance(self, service):
        """Test batch insert performance."""
        test_data = create_test_price_data(num_candles=1000)
        
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        
        start = time.time()
        service.ingest_price_data(test_data)
        duration = time.time() - start
        
        # Should complete in reasonable time
        assert duration < 5.0
        
        # Should use bulk insert
        assert service.repo.bulk_insert_candles.called
    
    def test_parallel_ingestion_performance(self, service):
        """Test parallel ingestion performance."""
        test_data = create_test_price_data()
        
        service.fetch_price_data_with_fallback = Mock(return_value=test_data)
        service.ingest_price_data = Mock()
        
        symbols = [f'STOCK{i}.NS' for i in range(10)]
        
        start = time.time()
        result = service.ingest_all_symbols(symbols)
        duration = time.time() - start
        
        # Should complete in reasonable time
        assert duration < 10.0
        assert result['success'] == 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
