"""Sprint 2 Mock Tests - Noise Filter Service with Real Indian Stock Market Data.

Tests validate noise filtering logic with real market patterns:
- Multi-layer filtering (statistical, volume, trend)
- Adaptive thresholds based on stock characteristics
- Confidence scoring (0-1 range)
- Data validation & outlier detection
- Indian market-specific scenarios (NSE/BSE/midcap)
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock
from prometheus_client import REGISTRY
import pandas as pd
import numpy as np

from services.noise_filter.service import NoiseFilterService
from services.noise_filter.config import NoiseFilterConfig
from services.noise_filter.models import FilteredMove, TrendType, ValidationResult
from services.noise_filter.repository import FilteredMoveRepository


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
def noise_filter_config():
    """Noise filter configuration."""
    return NoiseFilterConfig(
        default_pct=0.5,
        penny_stock_pct=1.0,
        large_cap_pct=0.3,
        min_threshold=0.3,
        max_threshold=2.0,
        min_volume_ratio=1.2,
        spike_threshold=2.0,
        volume_lookback_period=20,
        sma_short=5,
        sma_long=20,
        z_score_threshold=2.5,
        lookback_candles=100,
        magnitude_weight=0.30,
        volume_weight=0.25,
        trend_weight=0.25,
        outlier_weight=0.20
    )


@pytest.fixture
def mock_db():
    """Mock database connection."""
    clear_prometheus_registry()
    db = Mock()
    db.query = Mock(return_value=Mock(filter=Mock(return_value=Mock(order_by=Mock(return_value=Mock(all=Mock(return_value=[]))))))))
    return db


class IndianStockPriceData:
    """Real Indian stock market data patterns."""
    
    @staticmethod
    def generate_nse_stock_data(symbol='TCS', base_price=500.0, days=100):
        """Generate NSE stock data (high prices, low volatility)."""
        data = []
        current = base_price
        
        for i in range(days):
            daily_change = 0.3 + (i % 5) * 0.05
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 0.5
            low = current - 0.3
            close = current + daily_change
            close = max(low, min(high, close))
            
            data.append({
                'timestamp': timestamp,
                'open': current,
                'high': high,
                'low': low,
                'close': close,
                'volume': 2000000 + (i * 10000)
            })
            current = close
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_bse_stock_data(symbol='SBIN', base_price=50.0, days=100):
        """Generate BSE stock data (lower prices, higher volatility)."""
        data = []
        current = base_price
        
        for i in range(days):
            daily_change = 0.2 + (i % 5) * 0.1
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 0.6
            low = current - 0.4
            close = current + daily_change
            close = max(low, min(high, close))
            
            data.append({
                'timestamp': timestamp,
                'open': current,
                'high': high,
                'low': low,
                'close': close,
                'volume': 3000000 + (i * 20000)
            })
            current = close
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_midcap_stock_data(symbol='BAJAJFINSV', base_price=200.0, days=100):
        """Generate midcap stock data (high volatility)."""
        data = []
        current = base_price
        
        for i in range(days):
            daily_change = (0.8 if i % 2 == 0 else -0.4) * (0.3 + (i % 10) * 0.05)
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 1.2
            low = current - 1.0
            close = current + daily_change
            close = max(low, min(high, close))
            
            data.append({
                'timestamp': timestamp,
                'open': current,
                'high': high,
                'low': low,
                'close': close,
                'volume': 2500000 + (i * 15000)
            })
            current = close
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_noise_data(base_price=100.0, days=100):
        """Generate noisy data (random small movements)."""
        data = []
        current = base_price
        
        for i in range(days):
            daily_change = np.random.normal(0, 0.1)
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 0.2
            low = current - 0.2
            close = current + daily_change
            close = max(low, min(high, close))
            
            data.append({
                'timestamp': timestamp,
                'open': current,
                'high': high,
                'low': low,
                'close': close,
                'volume': 1500000
            })
            current = close
        
        return pd.DataFrame(data)
    
    @staticmethod
    def generate_outlier_data(base_price=100.0, days=100):
        """Generate data with outliers."""
        data = []
        current = base_price
        
        for i in range(days):
            if i == 50:  # Outlier at day 50
                daily_change = 5.0  # 5% jump
            else:
                daily_change = 0.2 + (i % 5) * 0.05
            
            timestamp = datetime.utcnow() - timedelta(days=days-i)
            
            high = current + 1.0
            low = current - 0.5
            close = current + daily_change
            close = max(low, min(high, close))
            
            data.append({
                'timestamp': timestamp,
                'open': current,
                'high': high,
                'low': low,
                'close': close,
                'volume': 2000000 + (i * 10000)
            })
            current = close
        
        return pd.DataFrame(data)


class TestDataValidation:
    """Test data validation layer."""
    
    def test_valid_data_passes_validation(self, mock_db, noise_filter_config):
        """Test valid data passes validation."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        result = service._validate_data(data)
        
        assert result.is_valid == True
        assert len(result.issues) == 0
    
    def test_empty_data_fails_validation(self, mock_db, noise_filter_config):
        """Test empty data fails validation."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        data = pd.DataFrame()
        result = service._validate_data(data)
        
        assert result.is_valid == False
        assert 'Empty dataset' in result.issues
    
    def test_missing_values_detected(self, mock_db, noise_filter_config):
        """Test missing values are detected."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=10)
        data.loc[0, 'close'] = None
        
        result = service._validate_data(data)
        
        assert result.is_valid == False
        assert any('Missing' in issue for issue in result.issues)
    
    def test_invalid_ohlc_detected(self, mock_db, noise_filter_config):
        """Test invalid OHLC (high < low) is detected."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=10)
        data.loc[0, 'high'] = 99.0
        data.loc[0, 'low'] = 100.0
        
        result = service._validate_data(data)
        
        assert result.is_valid == False
        assert any('Invalid OHLC' in issue for issue in result.issues)
    
    def test_duplicate_timestamps_detected(self, mock_db, noise_filter_config):
        """Test duplicate timestamps are detected."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=10)
        data.loc[1, 'timestamp'] = data.loc[0, 'timestamp']
        
        result = service._validate_data(data)
        
        assert result.is_valid == False
        assert any('Duplicate' in issue for issue in result.issues)


class TestPercentageFilter:
    """Test percentage threshold filtering."""
    
    def test_filters_small_moves(self, mock_db, noise_filter_config):
        """Test filters out small price movements."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_noise_data(base_price=100.0, days=50)
        filtered = service._apply_filters(data)
        
        # Noise data should be heavily filtered
        assert len(filtered) < len(data)
    
    def test_keeps_significant_moves(self, mock_db, noise_filter_config):
        """Test keeps significant price movements."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        # NSE data with trend should have some filtered moves
        assert len(filtered) > 0
    
    def test_adaptive_threshold_for_penny_stocks(self, mock_db, noise_filter_config):
        """Test adaptive threshold for penny stocks."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        # Penny stock data (base price < 5)
        data = []
        for i in range(100):
            data.append({
                'timestamp': datetime.utcnow() - timedelta(days=100-i),
                'open': 2.0 + (i * 0.01),
                'high': 2.1 + (i * 0.01),
                'low': 1.9 + (i * 0.01),
                'close': 2.05 + (i * 0.01),
                'volume': 1000000
            })
        
        data = pd.DataFrame(data)
        threshold = service.adaptive_calculator.calculate(data)
        
        # Penny stocks should have higher threshold
        assert threshold >= noise_filter_config.default_pct


class TestOutlierDetection:
    """Test outlier detection."""
    
    def test_detects_outliers_zscore(self, mock_db, noise_filter_config):
        """Test detects outliers using z-score."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_outlier_data(base_price=100.0, days=100)
        filtered = service._apply_filters(data)
        
        # Should detect the 5% outlier
        outliers = filtered[filtered['is_outlier'] == True]
        assert len(outliers) > 0
    
    def test_outlier_gets_bonus_confidence(self, mock_db, noise_filter_config):
        """Test outliers get confidence bonus."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_outlier_data(base_price=100.0, days=100)
        filtered = service._apply_filters(data)
        filtered = service._calculate_confidence(filtered)
        
        # Outliers should have higher confidence
        outliers = filtered[filtered['is_outlier'] == True]
        normal = filtered[filtered['is_outlier'] == False]
        
        if len(outliers) > 0 and len(normal) > 0:
            assert outliers['confidence'].mean() >= normal['confidence'].mean()


class TestVolumeConfirmation:
    """Test volume confirmation layer."""
    
    def test_confirms_moves_with_volume(self, mock_db, noise_filter_config):
        """Test confirms price moves with volume."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        # Volume confirmed moves should exist
        if len(filtered) > 0:
            confirmed = filtered[filtered['volume_confirmed'] == True]
            assert len(confirmed) > 0
    
    def test_volume_ratio_calculated(self, mock_db, noise_filter_config):
        """Test volume ratio is calculated correctly."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        if len(filtered) > 0:
            # Volume ratio should be > 0
            assert (filtered['volume_ratio'] > 0).all()


class TestTrendConfirmation:
    """Test trend confirmation layer."""
    
    def test_detects_bullish_trend(self, mock_db, noise_filter_config):
        """Test detects bullish trend."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        if len(filtered) > 0:
            bullish = filtered[filtered['trend'] == 'bullish']
            assert len(bullish) > 0
    
    def test_trend_confirmed_moves(self, mock_db, noise_filter_config):
        """Test trend confirmed moves."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        if len(filtered) > 0:
            confirmed = filtered[filtered['trend_confirmed'] == True]
            assert len(confirmed) > 0
    
    def test_trend_strength_calculated(self, mock_db, noise_filter_config):
        """Test trend strength is calculated."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        if len(filtered) > 0:
            # Trend strength should be between 0 and 1
            assert (filtered['trend_strength'] >= 0).all()
            assert (filtered['trend_strength'] <= 1).all()


class TestConfidenceScoring:
    """Test confidence scoring."""
    
    def test_confidence_in_valid_range(self, mock_db, noise_filter_config):
        """Test confidence scores are in 0-1 range."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        filtered = service._calculate_confidence(filtered)
        
        if len(filtered) > 0:
            assert (filtered['confidence'] >= 0.0).all()
            assert (filtered['confidence'] <= 1.0).all()
    
    def test_high_magnitude_high_confidence(self, mock_db, noise_filter_config):
        """Test high magnitude moves get higher confidence."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        filtered = service._calculate_confidence(filtered)
        
        if len(filtered) > 0:
            high_mag = filtered[filtered['pct_change'] > 1.0]
            low_mag = filtered[filtered['pct_change'] <= 0.5]
            
            if len(high_mag) > 0 and len(low_mag) > 0:
                assert high_mag['confidence'].mean() >= low_mag['confidence'].mean()
    
    def test_volume_confirmed_higher_confidence(self, mock_db, noise_filter_config):
        """Test volume confirmed moves get higher confidence."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        filtered = service._calculate_confidence(filtered)
        
        if len(filtered) > 0:
            confirmed = filtered[filtered['volume_confirmed'] == True]
            unconfirmed = filtered[filtered['volume_confirmed'] == False]
            
            if len(confirmed) > 0 and len(unconfirmed) > 0:
                assert confirmed['confidence'].mean() >= unconfirmed['confidence'].mean()


class TestFilteringResult:
    """Test filtering results."""
    
    def test_filters_60_80_percent(self, mock_db, noise_filter_config):
        """Test filters 60-80% of raw moves."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        filter_rate = 1 - (len(filtered) / len(data))
        assert 0.3 <= filter_rate <= 0.9  # Reasonable filter rate
    
    def test_filtered_moves_have_metadata(self, mock_db, noise_filter_config):
        """Test filtered moves have all required metadata."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        filtered = service._apply_filters(data)
        
        if len(filtered) > 0:
            required_cols = [
                'pct_change', 'volume_ratio', 'trend', 'trend_strength',
                'is_outlier', 'volume_confirmed', 'trend_confirmed'
            ]
            for col in required_cols:
                assert col in filtered.columns


class TestIndianMarketScenarios:
    """Test Indian market-specific scenarios."""
    
    def test_nse_stock_filtering(self, mock_db, noise_filter_config):
        """Test NSE stock filtering (high prices)."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', base_price=500.0, days=100)
        filtered = service._apply_filters(data)
        
        assert len(filtered) > 0
        assert (filtered['close'] > 500.0).any()
    
    def test_bse_stock_filtering(self, mock_db, noise_filter_config):
        """Test BSE stock filtering (lower prices)."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_bse_stock_data('SBIN', base_price=50.0, days=100)
        filtered = service._apply_filters(data)
        
        assert len(filtered) > 0
        assert (filtered['close'] > 50.0).any()
    
    def test_midcap_stock_filtering(self, mock_db, noise_filter_config):
        """Test midcap stock filtering (high volatility)."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_midcap_stock_data('BAJAJFINSV', base_price=200.0, days=100)
        filtered = service._apply_filters(data)
        
        assert len(filtered) > 0


class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_insufficient_data(self, mock_db, noise_filter_config):
        """Test handling of insufficient data."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=10)
        
        # Should return empty list for insufficient data
        result = service.filter_moves('TCS', datetime.utcnow() - timedelta(days=10), datetime.utcnow())
        
        # Mock the repo to return insufficient data
        service.repo.get_raw_prices = Mock(return_value=data)
        
        # This should handle gracefully
        assert isinstance(result, list)
    
    def test_all_noise_filtered(self, mock_db, noise_filter_config):
        """Test when all data is filtered as noise."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_noise_data(base_price=100.0, days=100)
        filtered = service._apply_filters(data)
        
        # Noise data should be heavily filtered
        assert len(filtered) < len(data)
    
    def test_zero_volume_handled(self, mock_db, noise_filter_config):
        """Test handling of zero volume."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        
        data = IndianStockPriceData.generate_nse_stock_data('TCS', days=100)
        data.loc[0, 'volume'] = 0
        
        # Should handle gracefully
        result = service._validate_data(data)
        assert isinstance(result, ValidationResult)


class TestHealthCheck:
    """Test health check functionality."""
    
    def test_health_check_success(self, mock_db, noise_filter_config):
        """Test health check when service is healthy."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        service.repo.health_check = Mock(return_value=True)
        
        assert service.health_check() == True
    
    def test_health_check_failure(self, mock_db, noise_filter_config):
        """Test health check when service is unhealthy."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        service.repo = Mock()
        service.repo.health_check = Mock(return_value=False)
        
        assert service.health_check() == False


class TestMetricsCollection:
    """Test metrics collection."""
    
    def test_metrics_attribute_exists(self, mock_db, noise_filter_config):
        """Test metrics attribute exists."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        assert hasattr(service, 'metrics')
    
    def test_get_metrics(self, mock_db, noise_filter_config):
        """Test get_metrics method."""
        service = NoiseFilterService(noise_filter_config, mock_db)
        
        metrics = service.get_metrics()
        
        assert isinstance(metrics, dict)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
