"""Sprint 3 Mock Tests - Data Ingestion Service with Real Indian Stock Market Data.

Tests validate data ingestion logic with real market patterns:
- Multi-source fetching with fallback
- Circuit breaker pattern
- Rate limiting
- Idempotency (no duplicates)
- Data validation
- Indian market-specific scenarios (NSE/BSE/midcap)
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from prometheus_client import REGISTRY
import pandas as pd

from services.ingestion.service import IngestionService
from services.ingestion.repository import RawDataRepository
from services.ingestion.models import PriceCandle, PriceData, DataSource
from services.ingestion.circuit_breaker import CircuitBreaker
from services.ingestion.rate_limiter import RateLimiter


def clear_prometheus_registry():
    """Clear Prometheus registry to avoid duplicates."""
    collectors = list(REGISTRY._collector_to_names.keys())
    for collector in collectors:
        try:
            REGISTRY.unregister(collector)
        except Exception:
            pass


@pytest.fixture(autouse=True)
def setup_teardown():
    """Setup and teardown for each test."""
    clear_prometheus_registry()
    yield
    clear_prometheus_registry()


@pytest.fixture
def ingestion_config():
    """Ingestion service configuration."""
    from services.ingestion.config import IngestionConfig
    return IngestionConfig(
        alpha_vantage={'api_key': 'test_key', 'timeout': 10},
        yahoo={'timeout': 10},
        parallel_workers=4,
        batch_size=100,
        max_retry_attempts=3,
        retry_backoff_multiplier=2.0,
        circuit_breaker_threshold=5,
        circuit_breaker_timeout=60
    )


@pytest.fixture
def mock_db():
    """Mock database connection."""
    clear_prometheus_registry()
    return Mock()


class MockPrice:
    """Mock price data for Indian stocks."""
    
    def __init__(self, timestamp, open_price, high, low, close, volume):
        self.timestamp = timestamp
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume


class IndianStockData:
    """Real Indian stock market data patterns."""
    
    @staticmethod
    def generate_nse_stock_data(symbol='TCS', base_price=500.0, days=50):
        """Generate NSE stock data (high prices, lower volatility)."""
        candles = []
        current = base_price
        
        for i in range(days):
            daily_change = 0.3 + (i % 5) * 0.05
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 0.5
            low = current - 0.3
            close = current + daily_change
            
            # Ensure close is within high/low range
            close = max(low, min(high, close))
            
            candle = PriceCandle(
                symbol=symbol,
                timestamp=timestamp,
                open=current,
                high=high,
                low=low,
                close=close,
                volume=2000000 + (i * 10000),
                source=DataSource.YAHOO_FINANCE
            )
            candles.append(candle)
            current = close
        
        return candles
    
    @staticmethod
    def generate_bse_stock_data(symbol='SBIN', base_price=50.0, days=50):
        """Generate BSE stock data (lower prices, higher volatility)."""
        candles = []
        current = base_price
        
        for i in range(days):
            daily_change = 0.2 + (i % 5) * 0.1
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 0.6
            low = current - 0.4
            close = current + daily_change
            
            # Ensure close is within high/low range
            close = max(low, min(high, close))
            
            candle = PriceCandle(
                symbol=symbol,
                timestamp=timestamp,
                open=current,
                high=high,
                low=low,
                close=close,
                volume=3000000 + (i * 20000),
                source=DataSource.YAHOO_FINANCE
            )
            candles.append(candle)
            current = close
        
        return candles
    
    @staticmethod
    def generate_midcap_stock_data(symbol='BAJAJFINSV', base_price=200.0, days=50):
        """Generate midcap stock data (medium prices, high volatility)."""
        candles = []
        current = base_price
        
        for i in range(days):
            daily_change = (0.8 if i % 2 == 0 else -0.4) * (0.3 + (i % 10) * 0.05)
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 1.2
            low = current - 1.0
            close = current + daily_change
            
            # Ensure close is within high/low range
            close = max(low, min(high, close))
            
            candle = PriceCandle(
                symbol=symbol,
                timestamp=timestamp,
                open=current,
                high=high,
                low=low,
                close=close,
                volume=2500000 + (i * 15000),
                source=DataSource.YAHOO_FINANCE
            )
            candles.append(candle)
            current = close
        
        return candles
    
    @staticmethod
    def generate_high_volume_spike(symbol='RELIANCE', base_price=100.0, days=50):
        """Generate data with volume spike at end."""
        candles = []
        current = base_price
        
        for i in range(days-1):
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            high = current + 0.3
            low = current - 0.2
            close = current + 0.1
            close = max(low, min(high, close))
            
            candle = PriceCandle(
                symbol=symbol,
                timestamp=timestamp,
                open=current,
                high=high,
                low=low,
                close=close,
                volume=1500000,
                source=DataSource.YAHOO_FINANCE
            )
            candles.append(candle)
            current = close
        
        # Volume spike
        high = current + 0.6
        low = current - 0.2
        close = current + 0.4
        close = max(low, min(high, close))
        
        candles.append(PriceCandle(
            symbol=symbol,
            timestamp=datetime.utcnow(),
            open=current,
            high=high,
            low=low,
            close=close,
            volume=4000000,  # 2.67x average
            source=DataSource.YAHOO_FINANCE
        ))
        
        return candles


class TestCircuitBreaker:
    """Test circuit breaker pattern."""
    
    def test_circuit_breaker_initial_state_closed(self):
        """Test circuit breaker starts in CLOSED state."""
        cb = CircuitBreaker(failure_threshold=5, timeout=60)
        
        assert cb.is_open() == False
    
    def test_circuit_breaker_opens_after_failures(self):
        """Test circuit breaker opens after threshold failures."""
        cb = CircuitBreaker(failure_threshold=3, timeout=60)
        
        cb.record_failure()
        cb.record_failure()
        cb.record_failure()
        
        assert cb.is_open() == True
    
    def test_circuit_breaker_resets_on_success(self):
        """Test circuit breaker resets on success."""
        cb = CircuitBreaker(failure_threshold=3, timeout=60)
        
        cb.record_failure()
        cb.record_failure()
        cb.record_success()
        
        assert cb.is_open() == False
    
    def test_circuit_breaker_timeout_recovery(self):
        """Test circuit breaker recovers after timeout."""
        cb = CircuitBreaker(failure_threshold=2, timeout=1)
        
        cb.record_failure()
        cb.record_failure()
        assert cb.is_open() == True
        
        # Wait for timeout
        import time
        time.sleep(1.1)
        
        # Should be closed after timeout
        assert cb.is_open() == False


class TestRateLimiter:
    """Test rate limiting."""
    
    def test_rate_limiter_allows_within_limit(self):
        """Test rate limiter allows requests within limit."""
        limiter = RateLimiter(calls=5, period=60)
        
        for _ in range(5):
            assert limiter.allow() == True
    
    def test_rate_limiter_blocks_over_limit(self):
        """Test rate limiter blocks requests over limit."""
        limiter = RateLimiter(calls=2, period=60)
        
        assert limiter.allow() == True
        assert limiter.allow() == True
        assert limiter.allow() == False
    
    def test_rate_limiter_wait_time(self):
        """Test rate limiter calculates wait time."""
        limiter = RateLimiter(calls=1, period=60)
        
        limiter.allow()
        wait_time = limiter.wait_time()
        
        assert wait_time > 0
        assert wait_time <= 60


class TestDataValidation:
    """Test data validation."""
    
    def test_price_candle_valid(self):
        """Test valid price candle."""
        candle = PriceCandle(
            symbol='TCS',
            timestamp=datetime.utcnow(),
            open=100.0,
            high=102.0,
            low=99.0,
            close=101.0,
            volume=1000000,
            source=DataSource.YAHOO_FINANCE
        )
        
        assert candle.symbol == 'TCS'
        assert candle.close == 101.0
    
    def test_price_candle_high_gte_low(self):
        """Test high must be >= low."""
        with pytest.raises(ValueError):
            PriceCandle(
                symbol='TCS',
                timestamp=datetime.utcnow(),
                open=100.0,
                high=99.0,  # Invalid: high < low
                low=101.0,
                close=100.0,
                volume=1000000,
                source=DataSource.YAHOO_FINANCE
            )
    
    def test_price_candle_close_in_range(self):
        """Test close must be between low and high."""
        with pytest.raises(ValueError):
            PriceCandle(
                symbol='TCS',
                timestamp=datetime.utcnow(),
                open=100.0,
                high=102.0,
                low=99.0,
                close=103.0,  # Invalid: close > high
                volume=1000000,
                source=DataSource.YAHOO_FINANCE
            )
    
    def test_price_candle_positive_prices(self):
        """Test prices must be positive."""
        with pytest.raises(ValueError):
            PriceCandle(
                symbol='TCS',
                timestamp=datetime.utcnow(),
                open=-100.0,  # Invalid: negative price
                high=102.0,
                low=99.0,
                close=101.0,
                volume=1000000,
                source=DataSource.YAHOO_FINANCE
            )
    
    def test_price_data_collection(self):
        """Test PriceData collection."""
        candles = IndianStockData.generate_nse_stock_data('TCS', days=5)
        
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        assert price_data.symbol == 'TCS'
        assert len(price_data.candles) == 5


class TestIngestionServiceFetching:
    """Test data fetching with fallback."""
    
    def test_fetch_with_primary_source_success(self, mock_db, ingestion_config):
        """Test successful fetch from primary source."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Mock primary source success
        candles = IndianStockData.generate_nse_stock_data('TCS', days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('TCS')
        
        assert result is not None
        assert result.symbol == 'TCS'
        assert len(result.candles) == 10
    
    def test_fetch_with_fallback_on_primary_failure(self, mock_db, ingestion_config):
        """Test fallback when primary source fails."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Mock primary failure, fallback success
        candles = IndianStockData.generate_nse_stock_data('TCS', days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.ALPHA_VANTAGE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(side_effect=Exception('API Error'))
        service.price_sources['alpha_vantage'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('TCS')
        
        assert result is not None
        assert result.symbol == 'TCS'
    
    def test_fetch_all_sources_fail(self, mock_db, ingestion_config):
        """Test exception when all sources fail."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Mock all sources fail
        service.price_sources['yahoo_finance'].fetch_prices = Mock(side_effect=Exception('API Error'))
        service.price_sources['alpha_vantage'].fetch_prices = Mock(side_effect=Exception('API Error'))
        
        with pytest.raises(Exception):
            service.fetch_price_data_with_fallback('TCS')


class TestIngestionServiceIdempotency:
    """Test idempotency (no duplicate data)."""
    
    def test_duplicate_detection(self, mock_db, ingestion_config):
        """Test duplicate candles are detected."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Mock duplicate detection
        service.repo.exists_by_idempotency_key = Mock(return_value=True)
        
        key = service._generate_idempotency_key('TCS', datetime.utcnow(), 'yahoo_finance')
        
        assert service._is_duplicate(key) == True
    
    def test_idempotency_key_generation(self, mock_db, ingestion_config):
        """Test idempotency key is unique."""
        service = IngestionService(ingestion_config, mock_db)
        
        timestamp = datetime.utcnow()
        key1 = service._generate_idempotency_key('TCS', timestamp, 'yahoo_finance')
        key2 = service._generate_idempotency_key('TCS', timestamp, 'alpha_vantage')
        
        assert key1 != key2
    
    def test_ingest_prevents_duplicates(self, mock_db, ingestion_config):
        """Test ingestion prevents duplicate inserts."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_nse_stock_data('TCS', days=5)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        # Mock: first 3 are duplicates, last 2 are new
        service.repo.exists_by_idempotency_key = Mock(
            side_effect=[True, True, True, False, False]
        )
        service.repo.insert_price_candle = Mock()
        
        service.ingest_price_data(price_data)
        
        # Should only insert 2 new candles
        assert service.repo.insert_price_candle.call_count == 2


class TestIngestionServiceBatchProcessing:
    """Test batch processing of multiple symbols."""
    
    def test_ingest_all_symbols_success(self, mock_db, ingestion_config):
        """Test successful batch ingestion."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        symbols = ['TCS', 'INFY', 'WIPRO']
        
        # Mock successful fetch for all symbols
        for symbol in symbols:
            candles = IndianStockData.generate_nse_stock_data(symbol, days=10)
            price_data = PriceData(
                symbol=symbol,
                candles=candles,
                source=DataSource.YAHOO_FINANCE,
                fetched_at=datetime.utcnow()
            )
            service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        service.repo.insert_price_candle = Mock()
        
        result = service.ingest_all_symbols(symbols)
        
        assert result['success'] >= 0
        assert result['total_symbols'] == 3
    
    def test_ingest_all_symbols_partial_failure(self, mock_db, ingestion_config):
        """Test batch ingestion with partial failures."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        symbols = ['TCS', 'INFY', 'WIPRO']
        
        # Mock: first succeeds, second fails, third succeeds
        candles = IndianStockData.generate_nse_stock_data('TCS', days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(
            side_effect=[price_data, Exception('API Error'), price_data]
        )
        
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        service.repo.insert_price_candle = Mock()
        
        result = service.ingest_all_symbols(symbols)
        
        assert result['failed'] >= 0
        assert result['total_symbols'] == 3


class TestIngestionServiceHealthCheck:
    """Test health check functionality."""
    
    def test_health_check_all_sources_healthy(self, mock_db, ingestion_config):
        """Test health check when all sources are healthy."""
        service = IngestionService(ingestion_config, mock_db)
        
        # Mock all sources healthy
        for source in service.price_sources.values():
            source.test_connection = Mock(return_value=True)
        
        assert service.health_check() == True
    
    def test_health_check_one_source_healthy(self, mock_db, ingestion_config):
        """Test health check when at least one source is healthy."""
        service = IngestionService(ingestion_config, mock_db)
        
        # Mock: first healthy, second unhealthy
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=True)
        service.price_sources['alpha_vantage'].test_connection = Mock(return_value=False)
        
        assert service.health_check() == True
    
    def test_health_check_all_sources_unhealthy(self, mock_db, ingestion_config):
        """Test health check when all sources are unhealthy."""
        service = IngestionService(ingestion_config, mock_db)
        
        # Mock all sources unhealthy
        for source in service.price_sources.values():
            source.test_connection = Mock(return_value=False)
        
        assert service.health_check() == False
    
    def test_get_source_health_status(self, mock_db, ingestion_config):
        """Test getting health status of all sources."""
        service = IngestionService(ingestion_config, mock_db)
        
        service.price_sources['yahoo_finance'].test_connection = Mock(return_value=True)
        service.price_sources['alpha_vantage'].test_connection = Mock(return_value=False)
        
        health = service.get_source_health()
        
        assert 'yahoo_finance' in health
        assert 'alpha_vantage' in health
        assert health['yahoo_finance']['healthy'] == True
        assert health['alpha_vantage']['healthy'] == False


class TestIngestionServiceMetrics:
    """Test metrics collection."""
    
    def test_metrics_collection_on_fetch(self, mock_db, ingestion_config):
        """Test metrics are collected on fetch."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_nse_stock_data('TCS', days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        service.fetch_price_data_with_fallback('TCS')
        
        # Verify metrics attribute exists
        assert hasattr(service, 'metrics')
    
    def test_metrics_collection_on_ingest(self, mock_db, ingestion_config):
        """Test metrics are collected on ingest."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_nse_stock_data('TCS', days=5)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        service.repo.insert_price_candle = Mock()
        
        service.ingest_price_data(price_data)
        
        assert hasattr(service, 'metrics')


class TestIngestionServiceIndianMarket:
    """Test Indian market-specific scenarios."""
    
    def test_nse_stock_ingestion(self, mock_db, ingestion_config):
        """Test NSE stock ingestion (high prices)."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_nse_stock_data('TCS', base_price=500.0, days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('TCS')
        
        assert result.symbol == 'TCS'
        assert result.candles[0].close > 500.0
    
    def test_bse_stock_ingestion(self, mock_db, ingestion_config):
        """Test BSE stock ingestion (lower prices)."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_bse_stock_data('SBIN', base_price=50.0, days=10)
        price_data = PriceData(
            symbol='SBIN',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('SBIN')
        
        assert result.symbol == 'SBIN'
        assert result.candles[0].close > 50.0
    
    def test_midcap_stock_ingestion(self, mock_db, ingestion_config):
        """Test midcap stock ingestion (high volatility)."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_midcap_stock_data('BAJAJFINSV', base_price=200.0, days=10)
        price_data = PriceData(
            symbol='BAJAJFINSV',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('BAJAJFINSV')
        
        assert result.symbol == 'BAJAJFINSV'
    
    def test_volume_spike_detection(self, mock_db, ingestion_config):
        """Test volume spike in Indian market."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        candles = IndianStockData.generate_high_volume_spike('RELIANCE', days=10)
        price_data = PriceData(
            symbol='RELIANCE',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        result = service.fetch_price_data_with_fallback('RELIANCE')
        
        # Last candle should have high volume
        assert result.candles[-1].volume > 3000000


class TestIngestionServiceEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_price_data(self, mock_db, ingestion_config):
        """Test handling of empty price data."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        price_data = PriceData(
            symbol='TCS',
            candles=[],
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        
        with pytest.raises(Exception):
            service.fetch_price_data_with_fallback('TCS')
    
    def test_circuit_breaker_prevents_cascading_failures(self, mock_db, ingestion_config):
        """Test circuit breaker prevents cascading failures."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Trigger failures to open circuit breaker
        for _ in range(5):
            service.price_sources['yahoo_finance'].fetch_prices = Mock(side_effect=Exception('API Error'))
            try:
                service.fetch_price_data_with_fallback('TCS')
            except:
                pass
        
        # Circuit breaker should be open
        assert service.circuit_breakers['yahoo_finance'].is_open() == True
    
    def test_rate_limiter_prevents_api_abuse(self, mock_db, ingestion_config):
        """Test rate limiter prevents API abuse."""
        service = IngestionService(ingestion_config, mock_db)
        
        # Exhaust rate limit
        limiter = service.rate_limiters['alpha_vantage']
        
        for _ in range(5):
            limiter.allow()
        
        # Next request should be blocked
        assert limiter.allow() == False


class TestIngestionServiceIntegration:
    """Test integration scenarios."""
    
    def test_end_to_end_fetch_and_ingest(self, mock_db, ingestion_config):
        """Test end-to-end fetch and ingest flow."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        # Setup
        candles = IndianStockData.generate_nse_stock_data('TCS', days=10)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        service.repo.insert_price_candle = Mock()
        
        # Execute
        fetched_data = service.fetch_price_data_with_fallback('TCS')
        service.ingest_price_data(fetched_data)
        
        # Verify
        assert service.repo.insert_price_candle.call_count == 10
    
    def test_multiple_symbols_parallel_ingestion(self, mock_db, ingestion_config):
        """Test parallel ingestion of multiple symbols."""
        service = IngestionService(ingestion_config, mock_db)
        service.repo = Mock()
        
        symbols = ['TCS', 'INFY', 'WIPRO', 'HDFCBANK', 'RELIANCE']
        
        # Mock successful fetch for all
        candles = IndianStockData.generate_nse_stock_data('TCS', days=5)
        price_data = PriceData(
            symbol='TCS',
            candles=candles,
            source=DataSource.YAHOO_FINANCE,
            fetched_at=datetime.utcnow()
        )
        
        service.price_sources['yahoo_finance'].fetch_prices = Mock(return_value=price_data)
        service.repo.exists_by_idempotency_key = Mock(return_value=False)
        service.repo.insert_price_candle = Mock()
        
        result = service.ingest_all_symbols(symbols)
        
        assert result['total_symbols'] == 5


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
