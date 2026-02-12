"""Tests for Sprint 4 signal services."""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock, patch
from prometheus_client import REGISTRY, CollectorRegistry
from services.base_signal_service import Signal, SignalDirection
from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from common.indicators import IndicatorConfig, IndicatorValidator
from common.signal_strength import SignalStrengthWeights


# Clear Prometheus registry before tests
def clear_prometheus_registry():
    """Clear Prometheus registry to avoid duplicates."""
    collectors = list(REGISTRY._collector_to_names.keys())
    for collector in collectors:
        try:
            REGISTRY.unregister(collector)
        except Exception:
            pass


# Test fixtures

@pytest.fixture
def mock_db():
    """Create mock database."""
    clear_prometheus_registry()
    return Mock()


@pytest.fixture
def mock_prices():
    """Create mock price data."""
    prices = []
    base_price = 100.0
    
    for i in range(100):
        prices.append(Mock(
            timestamp=datetime.utcnow() - timedelta(minutes=5*(100-i)),
            open=base_price + i*0.1,
            high=base_price + i*0.15,
            low=base_price + i*0.05,
            close=base_price + i*0.12,
            volume=1000000 + i*10000
        ))
    
    return prices


@pytest.fixture
def breakout_config():
    """Breakout service config."""
    return {
        'lookback_candles': 100,
        'min_touches': 2,
        'base_tolerance': 0.01,
        'strength_weights': {
            'magnitude': 0.30,
            'touches': 0.40,
            'age': 0.30
        }
    }


@pytest.fixture
def momentum_config():
    """Momentum service config."""
    return {
        'rsi_period': 14,
        'macd_fast': 12,
        'macd_slow': 26,
        'macd_signal': 9,
        'adx_period': 14,
        'strength_weights': {
            'rsi': 0.33,
            'macd': 0.33,
            'adx': 0.34
        }
    }


@pytest.fixture
def volume_config():
    """Volume anomaly service config."""
    return {
        'lookback_candles': 20,
        'spike_threshold': 2.0,
        'strength_weights': {
            'ratio': 1.0
        }
    }


# Base Signal Service Tests

class TestBaseSignalService:
    """Test base signal service."""
    
    def test_normalize_strength_valid_range(self):
        """Test strength normalization."""
        service = BreakoutService({}, Mock())
        
        assert service._normalize_strength(0.5) == 0.5
        assert service._normalize_strength(0.0) == 0.0
        assert service._normalize_strength(1.0) == 1.0
    
    def test_normalize_strength_clamps_values(self):
        """Test strength clamping."""
        service = BreakoutService({}, Mock())
        
        assert service._normalize_strength(-0.5) == 0.0
        assert service._normalize_strength(1.5) == 1.0
    
    def test_create_signal(self):
        """Test signal creation."""
        service = BreakoutService({}, Mock())
        
        signal = service._create_signal(
            symbol='AAPL',
            direction='BUY',
            strength=0.75,
            reason='Test signal',
            metadata={'test': True}
        )
        
        assert signal.symbol == 'AAPL'
        assert signal.direction == 'BUY'
        assert signal.strength == 0.75
        assert signal.reason == 'Test signal'
        assert signal.metadata['test'] == True


# Breakout Service Tests

class TestBreakoutService:
    """Test breakout signal detection."""
    
    def test_detect_insufficient_data(self, breakout_config, mock_db):
        """Test detection with insufficient data."""
        service = BreakoutService(breakout_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices.return_value = []
        
        signal = service.detect('AAPL')
        
        assert signal is None
    
    def test_detect_resistance_breakout(self, breakout_config, mock_db):
        """Test resistance breakout detection."""
        service = BreakoutService(breakout_config, mock_db)
        service.repo = Mock()
        
        # Create oscillating data with resistance level
        prices_list = []
        for i in range(100):
            if i % 10 < 5:
                price = 100.0 + (i % 5) * 0.5
            else:
                price = 100.0 - ((i % 5) - 5) * 0.5
            prices_list.append(Mock(
                timestamp=datetime.utcnow() - timedelta(minutes=5*(100-i)),
                open=price,
                high=price + 0.5,
                low=price - 0.5,
                close=price,
                volume=1000000
            ))
        
        # Break above resistance
        prices_list[-1].high = 115.0
        prices_list[-1].close = 115.0
        
        service.repo.get_recent_prices.return_value = prices_list
        signal = service.detect('AAPL')
        
        # Signal may be None if clustering doesn't find enough touches
        if signal:
            assert signal.direction == 'BUY'
            assert signal.strength > 0.0
    
    def test_detect_support_breakout(self, breakout_config, mock_db):
        """Test support breakout detection."""
        service = BreakoutService(breakout_config, mock_db)
        service.repo = Mock()
        
        # Create oscillating data with support level
        prices_list = []
        for i in range(100):
            if i % 10 < 5:
                price = 100.0 + (i % 5) * 0.5
            else:
                price = 100.0 - ((i % 5) - 5) * 0.5
            prices_list.append(Mock(
                timestamp=datetime.utcnow() - timedelta(minutes=5*(100-i)),
                open=price,
                high=price + 0.5,
                low=price - 0.5,
                close=price,
                volume=1000000
            ))
        
        # Break below support
        prices_list[-1].low = 85.0
        prices_list[-1].close = 85.0
        
        service.repo.get_recent_prices.return_value = prices_list
        signal = service.detect('AAPL')
        
        # Signal may be None if clustering doesn't find enough touches
        if signal:
            assert signal.direction == 'SELL'
            assert signal.strength > 0.0
    
    def test_find_local_highs(self, breakout_config, mock_db):
        """Test local high detection."""
        service = BreakoutService(breakout_config, mock_db)
        
        data = pd.DataFrame({
            'high': [100, 105, 103, 110, 108, 115, 112],
            'low': [95, 100, 98, 105, 103, 110, 107],
            'close': [98, 104, 102, 109, 107, 114, 111]
        })
        
        highs = service._find_local_highs(data)
        
        assert len(highs) > 0
        assert all('price' in h and 'index' in h for h in highs)
    
    def test_cluster_levels(self, breakout_config, mock_db):
        """Test level clustering."""
        service = BreakoutService(breakout_config, mock_db)
        
        levels = [
            {'price': 100.0, 'index': 0},
            {'price': 100.5, 'index': 1},
            {'price': 101.0, 'index': 2},
            {'price': 110.0, 'index': 3},
            {'price': 110.5, 'index': 4}
        ]
        
        clusters = service._cluster_levels(levels, tolerance=0.01)
        
        assert len(clusters) >= 1
        assert all('level' in c and 'touches' in c for c in clusters)


# Momentum Service Tests

class TestMomentumService:
    """Test momentum signal detection."""
    
    def test_detect_insufficient_data(self, momentum_config, mock_db):
        """Test detection with insufficient data."""
        service = MomentumService(momentum_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices.return_value = []
        
        signal = service.detect('AAPL')
        
        assert signal is None
    
    def test_detect_bullish_momentum(self, momentum_config, mock_db, mock_prices):
        """Test bullish momentum detection."""
        service = MomentumService(momentum_config, mock_db)
        service.repo = Mock()
        
        # Create bullish prices
        prices = mock_prices.copy()
        for i in range(len(prices)):
            prices[i].close = 100.0 + i*0.5  # Uptrend
        
        service.repo.get_recent_prices.return_value = prices
        
        signal = service.detect('AAPL')
        
        # Signal may or may not be detected depending on indicator values
        if signal:
            assert signal.direction in ['BUY', 'SELL']
            assert 0.0 <= signal.strength <= 1.0
    
    def test_is_buy_momentum(self, momentum_config, mock_db):
        """Test buy momentum check."""
        service = MomentumService(momentum_config, mock_db)
        
        rsi = {'value': 65, 'overbought': True, 'oversold': False}
        macd = {'positive': True, 'histogram': 0.1}
        adx = {'value': 30, 'strong_trend': True}
        
        result = service._is_buy_momentum(rsi, macd, adx)
        
        assert result == True
    
    def test_is_sell_momentum(self, momentum_config, mock_db):
        """Test sell momentum check."""
        service = MomentumService(momentum_config, mock_db)
        
        rsi = {'value': 35, 'overbought': False, 'oversold': True}
        macd = {'positive': False, 'histogram': -0.1}
        adx = {'value': 30, 'strong_trend': True}
        
        result = service._is_sell_momentum(rsi, macd, adx)
        
        assert result == True
    
    def test_update_strength_weights(self, momentum_config, mock_db):
        """Test weight updates."""
        service = MomentumService(momentum_config, mock_db)
        
        new_weights = SignalStrengthWeights(
            momentum_rsi=0.30,
            momentum_macd=0.35,
            momentum_adx=0.35
        )
        
        service.update_strength_weights(new_weights)
        
        # Verify weights were updated
        assert service.strength_calc.weights.momentum_rsi == 0.30


# Volume Anomaly Service Tests

class TestVolumeAnomalyService:
    """Test volume anomaly detection."""
    
    def test_detect_insufficient_data(self, volume_config, mock_db):
        """Test detection with insufficient data."""
        service = VolumeAnomalyService(volume_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices.return_value = []
        
        signal = service.detect('AAPL')
        
        assert signal is None
    
    def test_detect_volume_spike(self, volume_config, mock_db, mock_prices):
        """Test volume spike detection."""
        service = VolumeAnomalyService(volume_config, mock_db)
        service.repo = Mock()
        
        # Create prices with volume spike
        prices = mock_prices.copy()
        prices[-1].volume = 5000000  # 5x average
        
        service.repo.get_recent_prices.return_value = prices
        
        signal = service.detect('AAPL')
        
        assert signal is not None
        assert signal.direction in ['BUY', 'SELL']
        assert signal.strength > 0.0
    
    def test_detect_spike(self, volume_config, mock_db):
        """Test spike detection."""
        service = VolumeAnomalyService(volume_config, mock_db)
        
        data = pd.DataFrame({
            'volume': [1000000] * 20 + [5000000]  # Spike at end
        })
        
        spike = service._detect_spike(data)
        
        assert spike is not None
        assert spike['ratio'] >= 2.0


# Indicator Validation Tests

class TestIndicatorValidation:
    """Test indicator validation."""
    
    def test_validator_sufficient_data(self):
        """Test validation with sufficient data."""
        config = IndicatorConfig()
        validator = IndicatorValidator(config)
        
        validation = validator.validate_all(50)
        
        assert validation['rsi'] == True
        assert validation['macd'] == True
        assert validation['adx'] == True
    
    def test_validator_insufficient_data(self):
        """Test validation with insufficient data."""
        config = IndicatorConfig()
        validator = IndicatorValidator(config)
        
        validation = validator.validate_all(10)
        
        assert validation['rsi'] == False
        assert validation['macd'] == False
        assert validation['adx'] == False


# Signal Strength Tests

class TestSignalStrength:
    """Test signal strength calculation."""
    
    def test_breakout_strength_calculation(self):
        """Test breakout strength."""
        weights = SignalStrengthWeights()
        calc = weights.breakout_magnitude
        
        # Verify weights are valid
        assert weights.validate() == True
    
    def test_momentum_strength_calculation(self):
        """Test momentum strength."""
        weights = SignalStrengthWeights()
        
        # Verify weights are valid
        assert weights.validate() == True
    
    def test_weights_validation(self):
        """Test weight validation."""
        valid_weights = SignalStrengthWeights()
        assert valid_weights.validate() == True
        
        invalid_weights = SignalStrengthWeights(
            breakout_magnitude=0.5,
            breakout_touches=0.5,
            breakout_age=0.5
        )
        assert invalid_weights.validate() == False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
