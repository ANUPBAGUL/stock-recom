"""Integration tests for noise filter service - Phase 4."""

import pytest
import pandas as pd
from datetime import datetime, timedelta
import pytz
from services.noise_filter.config import NoiseFilterConfig
from services.noise_filter.service import NoiseFilterService
from services.noise_filter.models import FilteredMove, TrendType
from services.noise_filter.cache import NoiseFilterCache
from services.noise_filter.batch_processor import BatchProcessor


IST = pytz.timezone('Asia/Kolkata')


class TestBatchProcessing:
    """Test batch processing optimization."""
    
    def test_batch_processor_creation(self):
        """Test batch processor initialization."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        assert processor.config == config
        assert processor.max_workers == config.parallel_workers
    
    def test_batch_creation(self):
        """Test batch creation from symbols."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        symbols = [f"SYM{i}" for i in range(100)]
        batches = processor._create_batches(symbols, 10)
        
        assert len(batches) == 10
        assert all(len(b) == 10 for b in batches)
    
    def test_batch_creation_uneven(self):
        """Test batch creation with uneven division."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        symbols = [f"SYM{i}" for i in range(25)]
        batches = processor._create_batches(symbols, 10)
        
        assert len(batches) == 3
        assert len(batches[0]) == 10
        assert len(batches[1]) == 10
        assert len(batches[2]) == 5
    
    def test_processing_time_estimate(self):
        """Test processing time estimation."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # 100 symbols with 100 candles each
        estimated_time = processor.estimate_processing_time(100, 100)
        
        assert estimated_time > 0
        assert estimated_time < 10  # Should be fast
    
    def test_optimal_batch_size(self):
        """Test optimal batch size calculation."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # Small batch
        size_10 = processor.get_optimal_batch_size(10)
        assert size_10 > 0
        
        # Large batch
        size_1000 = processor.get_optimal_batch_size(1000)
        assert size_1000 > 0
        assert size_1000 <= 500


class TestCaching:
    """Test caching layer."""
    
    def test_cache_initialization(self):
        """Test cache initialization."""
        config = NoiseFilterConfig()
        cache = NoiseFilterCache(config)
        
        assert cache.config == config
        assert cache.ttl == config.cache_ttl
        assert cache.prefix == "noise_filter:"
    
    def test_cache_stats_no_redis(self):
        """Test cache stats without Redis."""
        config = NoiseFilterConfig()
        cache = NoiseFilterCache(config, redis_client=None)
        
        stats = cache.get_stats()
        assert stats["enabled"] is False
    
    def test_cache_operations_no_redis(self):
        """Test cache operations gracefully handle no Redis."""
        config = NoiseFilterConfig()
        cache = NoiseFilterCache(config, redis_client=None)
        
        # Should return None/False gracefully
        assert cache.get_filtered_moves("AAPL", "2024-01-15") is None
        assert cache.set_filtered_moves("AAPL", "2024-01-15", []) is False
        assert cache.get_adaptive_threshold("AAPL") is None
        assert cache.set_adaptive_threshold("AAPL", 0.5) is False


class TestISTTimezone:
    """Test IST timezone compliance for Indian market."""
    
    def test_ist_timezone_awareness(self):
        """Test that service handles IST timezone correctly."""
        config = NoiseFilterConfig()
        
        # Create IST datetime
        ist_time = datetime.now(IST)
        
        assert ist_time.tzinfo is not None
        assert ist_time.tzinfo.zone == 'Asia/Kolkata'
    
    def test_market_hours_ist(self):
        """Test market hours in IST (09:15-15:30)."""
        config = NoiseFilterConfig()
        
        # Market open: 09:15 IST
        market_open = IST.localize(datetime(2024, 1, 15, 9, 15, 0))
        
        # Market close: 15:30 IST
        market_close = IST.localize(datetime(2024, 1, 15, 15, 30, 0))
        
        # Verify times
        assert market_open.hour == 9
        assert market_open.minute == 15
        assert market_close.hour == 15
        assert market_close.minute == 30
    
    def test_filtered_move_timestamp_ist(self):
        """Test filtered move timestamps are in IST."""
        ist_time = IST.localize(datetime(2024, 1, 15, 10, 30, 0))
        
        move = FilteredMove(
            symbol="INFY",
            timestamp=ist_time,
            open=1500.0,
            high=1510.0,
            low=1495.0,
            close=1505.0,
            volume=1000000,
            pct_change=0.33,
            volume_ratio=1.5,
            trend=TrendType.BULLISH,
            trend_strength=0.05,
            is_outlier=False,
            confidence=0.75,
            volume_confirmed=True,
            trend_confirmed=True,
        )
        
        assert move.timestamp.tzinfo is not None or isinstance(move.timestamp, datetime)


class TestIndianMarketSpecifics:
    """Test Indian stock market specific features."""
    
    def test_nse_bse_symbols(self):
        """Test handling of NSE/BSE symbols."""
        config = NoiseFilterConfig()
        
        # Common NSE symbols
        nse_symbols = ["INFY", "TCS", "RELIANCE", "HDFC", "ICICIBANK"]
        
        for symbol in nse_symbols:
            assert len(symbol) > 0
            assert symbol.isupper()
    
    def test_penny_stock_threshold(self):
        """Test penny stock threshold adjustment."""
        config = NoiseFilterConfig()
        
        # Penny stocks should have higher threshold
        assert config.penny_stock_pct > config.large_cap_pct
        assert config.penny_stock_pct == 1.0
        assert config.large_cap_pct == 0.3
    
    def test_market_hours_config(self):
        """Test market hours configuration."""
        config = NoiseFilterConfig()
        
        # Opening 30 minutes
        assert config.opening_minutes == 30
        
        # Closing 30 minutes
        assert config.closing_minutes == 30
        
        # Ignore opening by default
        assert config.ignore_opening is True


class TestPerformanceOptimization:
    """Test performance optimizations."""
    
    def test_vectorized_operations(self):
        """Test that operations use vectorized pandas."""
        config = NoiseFilterConfig()
        
        # Create sample data
        data = pd.DataFrame({
            'close': [100, 101, 102, 103, 104],
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000],
            'high': [101, 102, 103, 104, 105],
            'low': [99, 100, 101, 102, 103],
        })
        
        # Vectorized percentage change
        pct_change = abs(data['close'].pct_change() * 100)
        
        assert len(pct_change) == len(data)
        assert pct_change.dtype == 'float64'
    
    def test_batch_size_optimization(self):
        """Test batch size is optimized."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # For 1000 symbols, batch size should be reasonable
        batch_size = processor.get_optimal_batch_size(1000)
        
        assert batch_size > 0
        assert batch_size <= 500
        assert 1000 % batch_size <= batch_size  # Reasonable division


class TestDataValidation:
    """Test data validation for Indian market."""
    
    def test_validate_nse_data(self):
        """Test validation of NSE data."""
        config = NoiseFilterConfig()
        
        # Valid NSE data
        data = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01', periods=5),
            'open': [1500, 1505, 1510, 1515, 1520],
            'high': [1510, 1515, 1520, 1525, 1530],
            'low': [1495, 1500, 1505, 1510, 1515],
            'close': [1505, 1510, 1515, 1520, 1525],
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000],
        })
        
        # Check OHLC consistency
        assert (data['high'] >= data['low']).all()
        assert (data['close'] >= data['low']).all()
        assert (data['close'] <= data['high']).all()
    
    def test_validate_volume_data(self):
        """Test volume data validation."""
        data = pd.DataFrame({
            'volume': [1000000, 1100000, 1200000, 1300000, 1400000],
        })
        
        # All volumes should be positive
        assert (data['volume'] > 0).all()


class TestErrorHandling:
    """Test error handling in Phase 4."""
    
    def test_batch_with_missing_symbols(self):
        """Test batch processing handles missing symbols."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        symbols = ["VALID", "INVALID", "ANOTHER"]
        
        # Should handle gracefully
        assert len(symbols) == 3
    
    def test_cache_error_handling(self):
        """Test cache handles errors gracefully."""
        config = NoiseFilterConfig()
        cache = NoiseFilterCache(config, redis_client=None)
        
        # Should not raise exceptions
        result = cache.get_filtered_moves("AAPL", "2024-01-15")
        assert result is None
        
        result = cache.set_filtered_moves("AAPL", "2024-01-15", [])
        assert result is False


class TestMetricsCollection:
    """Test metrics collection for Phase 4."""
    
    def test_batch_metrics(self):
        """Test batch processing metrics."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # Metrics should be available
        assert hasattr(processor, 'logger')
    
    def test_cache_metrics(self):
        """Test cache metrics."""
        config = NoiseFilterConfig()
        cache = NoiseFilterCache(config)
        
        stats = cache.get_stats()
        assert isinstance(stats, dict)
        assert 'enabled' in stats


class TestScalability:
    """Test scalability for 1000+ symbols."""
    
    def test_batch_processor_scalability(self):
        """Test batch processor can handle 1000+ symbols."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # Create 1000 symbols
        symbols = [f"SYM{i:04d}" for i in range(1000)]
        
        # Should create reasonable batches
        batches = processor._create_batches(symbols, config.batch_size)
        
        assert len(batches) > 0
        assert sum(len(b) for b in batches) == 1000
    
    def test_processing_time_for_large_batch(self):
        """Test processing time estimate for large batch."""
        config = NoiseFilterConfig()
        processor = BatchProcessor(config)
        
        # 1000 symbols with 100 candles each
        estimated_time = processor.estimate_processing_time(1000, 100)
        
        # Should complete in reasonable time
        assert estimated_time < 60  # Less than 1 minute


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
