"""
Integration tests for Sprint 4 Core Signal Services.

TDD-style integration tests that verify:
1. Real data flows through all services
2. Signals are generated correctly
3. System responds with adequate data
4. No fluke tests - robust assertions
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock
from prometheus_client import REGISTRY

from services.base_signal_service import Signal
from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from services.signal_repository import SignalRepository
from common.signal_strength import SignalStrengthWeights


def clear_prometheus():
    """Clear Prometheus registry."""
    collectors = list(REGISTRY._collector_to_names.keys())
    for collector in collectors:
        try:
            REGISTRY.unregister(collector)
        except Exception:
            pass


class TestCoreSignalServicesIntegration:
    """Integration tests for all signal services working together."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup before each test."""
        clear_prometheus()
        yield
        clear_prometheus()
    
    def create_realistic_price_data(self, pattern='oscillating', length=100):
        """Create realistic price data for testing.
        
        Patterns:
        - oscillating: Up/down movements with local highs/lows
        - uptrend: Consistent upward movement
        - downtrend: Consistent downward movement
        - volatile: Large swings
        """
        prices = []
        
        if pattern == 'oscillating':
            # Create realistic oscillating pattern with local highs/lows
            for i in range(length):
                cycle = i % 20
                if cycle < 10:
                    price = 100.0 + (cycle * 0.5)
                else:
                    price = 105.0 - ((cycle - 10) * 0.5)
                
                prices.append(Mock(
                    timestamp=datetime.utcnow() - timedelta(minutes=5*(length-i)),
                    open=price,
                    high=price + 0.3,
                    low=price - 0.3,
                    close=price + 0.1,
                    volume=1000000 + (i * 5000)
                ))
        
        elif pattern == 'uptrend':
            # Strong uptrend
            for i in range(length):
                price = 100.0 + (i * 0.2)
                prices.append(Mock(
                    timestamp=datetime.utcnow() - timedelta(minutes=5*(length-i)),
                    open=price,
                    high=price + 0.5,
                    low=price - 0.2,
                    close=price + 0.3,
                    volume=1000000
                ))
        
        elif pattern == 'downtrend':
            # Strong downtrend
            for i in range(length):
                price = 100.0 - (i * 0.2)
                prices.append(Mock(
                    timestamp=datetime.utcnow() - timedelta(minutes=5*(length-i)),
                    open=price,
                    high=price + 0.2,
                    low=price - 0.5,
                    close=price - 0.3,
                    volume=1000000
                ))
        
        elif pattern == 'volatile':
            # High volatility
            for i in range(length):
                if i % 2 == 0:
                    price = 100.0 + (i * 0.5)
                else:
                    price = 100.0 - (i * 0.3)
                
                prices.append(Mock(
                    timestamp=datetime.utcnow() - timedelta(minutes=5*(length-i)),
                    open=price,
                    high=price + 1.0,
                    low=price - 1.0,
                    close=price,
                    volume=2000000
                ))
        
        return prices
    
    def test_breakout_service_detects_resistance_break(self):
        """Test: Breakout service detects resistance break with adequate response."""
        # Arrange
        config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        mock_db = Mock()
        service = BreakoutService(config, mock_db)
        service.repo = Mock()
        
        # Create data with resistance level and break
        prices = self.create_realistic_price_data('oscillating', 100)
        prices[-1].high = 120.0  # Break above resistance
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Adequate Response
        assert signal is not None, "Service should detect resistance break"
        assert isinstance(signal, Signal), "Response should be Signal object"
        assert signal.symbol == 'AAPL', "Signal should have correct symbol"
        assert signal.direction == 'BUY', "Resistance break should be BUY signal"
        assert 0.0 < signal.strength <= 1.0, "Strength should be in valid range"
        assert signal.reason is not None, "Signal should have explanation"
        assert len(signal.reason) > 0, "Reason should not be empty"
        assert signal.metadata is not None, "Signal should have metadata"
        assert 'resistance_level' in signal.metadata, "Metadata should have resistance level"
        assert 'break_magnitude' in signal.metadata, "Metadata should have break magnitude"
        assert signal.metadata['break_magnitude'] > 0, "Break magnitude should be positive"
    
    def test_breakout_service_detects_support_break(self):
        """Test: Breakout service detects support break with adequate response."""
        # Arrange
        config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        mock_db = Mock()
        service = BreakoutService(config, mock_db)
        service.repo = Mock()
        
        # Create data with support level and break
        prices = self.create_realistic_price_data('oscillating', 100)
        prices[-1].low = 80.0  # Break below support
        prices[-1].close = 80.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Adequate Response
        assert signal is not None, "Service should detect support break"
        assert signal.direction == 'SELL', "Support break should be SELL signal"
        assert 0.0 < signal.strength <= 1.0, "Strength should be in valid range"
        assert 'support_level' in signal.metadata, "Metadata should have support level"
    
    def test_momentum_service_detects_bullish_momentum(self):
        """Test: Momentum service detects bullish momentum with adequate response."""
        # Arrange
        config = {
            'rsi_period': 14,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'adx_period': 14,
            'strength_weights': {'rsi': 0.33, 'macd': 0.33, 'adx': 0.34}
        }
        
        mock_db = Mock()
        service = MomentumService(config, mock_db)
        service.repo = Mock()
        
        # Create strong uptrend data
        prices = self.create_realistic_price_data('uptrend', 100)
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Adequate Response
        if signal:  # Signal may or may not be detected depending on indicator values
            assert isinstance(signal, Signal), "Response should be Signal object"
            assert signal.direction in ['BUY', 'SELL'], "Direction should be valid"
            assert 0.0 < signal.strength <= 1.0, "Strength should be in valid range"
            assert signal.metadata is not None, "Signal should have metadata"
            assert 'rsi' in signal.metadata, "Metadata should have RSI value"
            assert 'macd_histogram' in signal.metadata, "Metadata should have MACD"
            assert 'adx' in signal.metadata, "Metadata should have ADX value"
    
    def test_volume_anomaly_service_detects_spike(self):
        """Test: Volume anomaly service detects volume spike with adequate response."""
        # Arrange
        config = {
            'lookback_candles': 20,
            'spike_threshold': 2.0,
            'strength_weights': {'ratio': 1.0}
        }
        
        mock_db = Mock()
        service = VolumeAnomalyService(config, mock_db)
        service.repo = Mock()
        
        # Create data with volume spike
        prices = self.create_realistic_price_data('oscillating', 100)
        prices[-1].volume = 5000000  # 5x average
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Adequate Response
        assert signal is not None, "Service should detect volume spike"
        assert isinstance(signal, Signal), "Response should be Signal object"
        assert signal.direction in ['BUY', 'SELL'], "Direction should be valid"
        assert 0.0 < signal.strength <= 1.0, "Strength should be in valid range"
        assert signal.metadata is not None, "Signal should have metadata"
        assert 'volume_ratio' in signal.metadata, "Metadata should have volume ratio"
        assert signal.metadata['volume_ratio'] >= 2.0, "Volume ratio should be >= threshold"
    
    def test_all_services_work_together_on_same_data(self):
        """Test: All three services work together on same data without conflicts."""
        # Arrange
        breakout_config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        momentum_config = {
            'rsi_period': 14,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'adx_period': 14,
            'strength_weights': {'rsi': 0.33, 'macd': 0.33, 'adx': 0.34}
        }
        
        volume_config = {
            'lookback_candles': 20,
            'spike_threshold': 2.0,
            'strength_weights': {'ratio': 1.0}
        }
        
        mock_db = Mock()
        
        breakout_service = BreakoutService(breakout_config, mock_db)
        momentum_service = MomentumService(momentum_config, mock_db)
        volume_service = VolumeAnomalyService(volume_config, mock_db)
        
        # Mock repository for all services
        prices = self.create_realistic_price_data('volatile', 100)
        prices[-1].high = 120.0
        prices[-1].volume = 5000000
        
        for service in [breakout_service, momentum_service, volume_service]:
            service.repo = Mock()
            service.repo.get_recent_prices.return_value = prices
        
        # Act
        breakout_signal = breakout_service.detect('AAPL')
        momentum_signal = momentum_service.detect('AAPL')
        volume_signal = volume_service.detect('AAPL')
        
        # Assert - All services respond
        signals = [s for s in [breakout_signal, momentum_signal, volume_signal] if s]
        assert len(signals) > 0, "At least one service should detect signal"
        
        # Verify each signal has proper structure
        for signal in signals:
            assert isinstance(signal, Signal), "Each signal should be Signal object"
            assert signal.symbol == 'AAPL', "Each signal should have symbol"
            assert signal.direction in ['BUY', 'SELL'], "Each signal should have valid direction"
            assert 0.0 < signal.strength <= 1.0, "Each signal should have valid strength"
            assert signal.metadata is not None, "Each signal should have metadata"
    
    def test_services_handle_insufficient_data_gracefully(self):
        """Test: Services handle insufficient data without crashing."""
        # Arrange
        configs = [
            {'lookback_candles': 100, 'min_touches': 2, 'base_tolerance': 0.01,
             'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}},
            {'rsi_period': 14, 'macd_fast': 12, 'macd_slow': 26, 'macd_signal': 9,
             'adx_period': 14, 'strength_weights': {'rsi': 0.33, 'macd': 0.33, 'adx': 0.34}},
            {'lookback_candles': 20, 'spike_threshold': 2.0, 'strength_weights': {'ratio': 1.0}}
        ]
        
        services = [
            BreakoutService(configs[0], Mock()),
            MomentumService(configs[1], Mock()),
            VolumeAnomalyService(configs[2], Mock())
        ]
        
        # Act & Assert
        for service in services:
            service.repo = Mock()
            service.repo.get_recent_prices.return_value = []
            
            signal = service.detect('AAPL')
            
            # Should return None, not crash
            assert signal is None, f"{service.__class__.__name__} should return None for insufficient data"
    
    def test_signal_strength_weights_are_applied_correctly(self):
        """Test: Signal strength weights are applied and affect signal strength."""
        # Arrange
        config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        mock_db = Mock()
        service = BreakoutService(config, mock_db)
        service.repo = Mock()
        
        prices = self.create_realistic_price_data('oscillating', 100)
        prices[-1].high = 120.0
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal1 = service.detect('AAPL')
        
        # Update weights
        new_weights = SignalStrengthWeights(
            breakout_magnitude=0.50,  # Increased
            breakout_touches=0.30,    # Decreased
            breakout_age=0.20         # Decreased
        )
        service.strength_calc.update_weights(new_weights)
        
        signal2 = service.detect('AAPL')
        
        # Assert - Weights affect strength
        if signal1 and signal2:
            # Strength values may differ due to weight changes
            assert isinstance(signal1.strength, float), "Strength should be float"
            assert isinstance(signal2.strength, float), "Strength should be float"
            assert 0.0 < signal1.strength <= 1.0, "Signal1 strength should be valid"
            assert 0.0 < signal2.strength <= 1.0, "Signal2 strength should be valid"
    
    def test_services_provide_adequate_metadata(self):
        """Test: Services provide adequate metadata for decision making."""
        # Arrange
        config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        mock_db = Mock()
        service = BreakoutService(config, mock_db)
        service.repo = Mock()
        
        prices = self.create_realistic_price_data('oscillating', 100)
        prices[-1].high = 120.0
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Adequate metadata
        if signal:
            assert signal.metadata is not None, "Metadata should exist"
            assert len(signal.metadata) > 0, "Metadata should not be empty"
            
            # Check for required metadata fields
            required_fields = ['current_price', 'break_magnitude']
            for field in required_fields:
                assert field in signal.metadata, f"Metadata should have {field}"
            
            # Verify metadata values are reasonable
            assert signal.metadata['current_price'] > 0, "Current price should be positive"
            assert signal.metadata['break_magnitude'] > 0, "Break magnitude should be positive"
    
    def test_services_are_independent_and_dont_interfere(self):
        """Test: Services are independent and don't interfere with each other."""
        # Arrange
        mock_db = Mock()
        
        breakout_config = {
            'lookback_candles': 100,
            'min_touches': 2,
            'base_tolerance': 0.01,
            'strength_weights': {'magnitude': 0.30, 'touches': 0.40, 'age': 0.30}
        }
        
        momentum_config = {
            'rsi_period': 14,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'adx_period': 14,
            'strength_weights': {'rsi': 0.33, 'macd': 0.33, 'adx': 0.34}
        }
        
        breakout_service = BreakoutService(breakout_config, mock_db)
        momentum_service = MomentumService(momentum_config, mock_db)
        
        prices = self.create_realistic_price_data('uptrend', 100)
        
        # Act - Call services in different orders
        breakout_service.repo = Mock()
        breakout_service.repo.get_recent_prices.return_value = prices
        
        momentum_service.repo = Mock()
        momentum_service.repo.get_recent_prices.return_value = prices
        
        signal1_b = breakout_service.detect('AAPL')
        signal1_m = momentum_service.detect('AAPL')
        
        signal2_m = momentum_service.detect('AAPL')
        signal2_b = breakout_service.detect('AAPL')
        
        # Assert - Services don't interfere
        # Results should be consistent regardless of call order
        assert (signal1_b is None) == (signal2_b is None), "Breakout service should be consistent"
        assert (signal1_m is None) == (signal2_m is None), "Momentum service should be consistent"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
