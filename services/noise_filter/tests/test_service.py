"""Unit tests for noise filter service."""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from services.noise_filter.config import NoiseFilterConfig
from services.noise_filter.filters import (
    StatisticalFilter,
    VolumeFilter,
    TrendFilter,
    AdaptiveThresholdCalculator,
)


@pytest.fixture
def config():
    """Create test configuration."""
    return NoiseFilterConfig()


@pytest.fixture
def sample_data():
    """Create sample price data."""
    dates = pd.date_range(start='2024-01-01', periods=100, freq='1H')
    data = pd.DataFrame({
        'timestamp': dates,
        'open': [100 + i * 0.1 for i in range(100)],
        'high': [101 + i * 0.1 for i in range(100)],
        'low': [99 + i * 0.1 for i in range(100)],
        'close': [100.5 + i * 0.1 for i in range(100)],
        'volume': [1000000 + i * 1000 for i in range(100)],
    })
    return data


class TestStatisticalFilter:
    """Tests for statistical filter."""
    
    def test_percentage_filter(self, config, sample_data):
        """Test percentage threshold filtering."""
        filter_obj = StatisticalFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.apply_percentage_filter(sample_data, threshold=0.01)
        
        assert len(result) > 0
        assert all(result['pct_change'] >= 0.01)
    
    def test_outlier_detection_zscore(self, config, sample_data):
        """Test z-score outlier detection."""
        filter_obj = StatisticalFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.detect_outliers_zscore(sample_data)
        
        assert 'z_score' in result.columns
        assert 'is_outlier' in result.columns
    
    def test_outlier_detection_iqr(self, config, sample_data):
        """Test IQR outlier detection."""
        filter_obj = StatisticalFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.detect_outliers_iqr(sample_data)
        
        assert 'is_outlier' in result.columns


class TestVolumeFilter:
    """Tests for volume filter."""
    
    def test_volume_filter(self, config, sample_data):
        """Test volume confirmation."""
        filter_obj = VolumeFilter(config)
        result = filter_obj.apply_volume_filter(sample_data)
        
        assert 'volume_ratio' in result.columns
        assert 'volume_confirmed' in result.columns
    
    def test_volume_spike_detection(self, config, sample_data):
        """Test volume spike detection."""
        filter_obj = VolumeFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.apply_volume_filter(sample_data)
        result = filter_obj.detect_volume_spikes(result)
        
        assert 'is_volume_spike' in result.columns
        assert 'accumulation_signal' in result.columns


class TestTrendFilter:
    """Tests for trend filter."""
    
    def test_trend_filter(self, config, sample_data):
        """Test trend confirmation."""
        filter_obj = TrendFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.apply_trend_filter(sample_data)
        
        assert 'trend' in result.columns
        assert 'trend_strength' in result.columns
        assert 'trend_confirmed' in result.columns
        assert all(result['trend'].isin(['bullish', 'bearish', 'sideways']))
    
    def test_price_position(self, config, sample_data):
        """Test price position calculation."""
        filter_obj = TrendFilter(config)
        sample_data['pct_change'] = abs(sample_data['close'].pct_change() * 100)
        result = filter_obj.apply_trend_filter(sample_data)
        result = filter_obj.calculate_price_position(result)
        
        assert 'price_above_sma20' in result.columns
        assert 'price_above_sma50' in result.columns
        assert 'strong_position' in result.columns


class TestAdaptiveThresholdCalculator:
    """Tests for adaptive threshold calculator."""
    
    def test_calculate_threshold(self, config, sample_data):
        """Test adaptive threshold calculation."""
        calc = AdaptiveThresholdCalculator(config)
        threshold = calc.calculate(sample_data)
        
        assert config.min_threshold <= threshold <= config.max_threshold
    
    def test_atr_calculation(self, config, sample_data):
        """Test ATR calculation."""
        calc = AdaptiveThresholdCalculator(config)
        atr = calc._calculate_atr(sample_data)
        
        assert atr >= 0
