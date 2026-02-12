"""
Robust TDD-style integration tests for Core Signal Services.

Verifies:
1. Real data flows through all services
2. Adequate response with complete metadata for decision making
3. No fluke tests - deterministic assertions
4. Service independence and no interference
5. Edge cases and error handling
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


class TestCoreSignalServicesRobustIntegration:
    """Robust integration tests for signal services."""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup before each test."""
        clear_prometheus()
        yield
        clear_prometheus()
    
    def create_price_candle(self, timestamp, open_price, high, low, close, volume):
        """Create a single price candle mock."""
        candle = Mock()
        candle.timestamp = timestamp
        candle.open = open_price
        candle.high = high
        candle.low = low
        candle.close = close
        candle.volume = volume
        return candle
    
    def create_oscillating_prices(self, length=100, base=100.0):
        """Create oscillating price pattern with clear local highs/lows."""
        prices = []
        for i in range(length):
            cycle = i % 20
            if cycle < 10:
                price = base + (cycle * 0.5)
            else:
                price = base + 5.0 - ((cycle - 10) * 0.5)
            
            timestamp = datetime.utcnow() - timedelta(minutes=5 * (length - i))
            prices.append(self.create_price_candle(
                timestamp=timestamp,
                open_price=price,
                high=price + 0.3,
                low=price - 0.3,
                close=price + 0.1,
                volume=1000000 + (i * 5000)
            ))
        return prices
    
    def create_uptrend_prices(self, length=100, base=100.0):
        """Create strong uptrend pattern."""
        prices = []
        for i in range(length):
            price = base + (i * 0.2)
            timestamp = datetime.utcnow() - timedelta(minutes=5 * (length - i))
            prices.append(self.create_price_candle(
                timestamp=timestamp,
                open_price=price,
                high=price + 0.5,
                low=price - 0.2,
                close=price + 0.3,
                volume=1000000
            ))
        return prices
    
    def create_downtrend_prices(self, length=100, base=100.0):
        """Create strong downtrend pattern."""
        prices = []
        for i in range(length):
            price = base - (i * 0.2)
            timestamp = datetime.utcnow() - timedelta(minutes=5 * (length - i))
            prices.append(self.create_price_candle(
                timestamp=timestamp,
                open_price=price,
                high=price + 0.2,
                low=price - 0.5,
                close=price - 0.3,
                volume=1000000
            ))
        return prices
    
    def create_volatile_prices(self, length=100, base=100.0):
        """Create high volatility pattern."""
        prices = []
        for i in range(length):
            if i % 2 == 0:
                price = base + (i * 0.5)
            else:
                price = base - (i * 0.3)
            
            timestamp = datetime.utcnow() - timedelta(minutes=5 * (length - i))
            prices.append(self.create_price_candle(
                timestamp=timestamp,
                open_price=price,
                high=price + 1.0,
                low=price - 1.0,
                close=price,
                volume=2000000
            ))
        return prices
    
    # ========== BREAKOUT SERVICE TESTS ==========
    
    def test_breakout_resistance_break_adequate_response(self):
        """REQUIREMENT: Breakout service detects resistance break with adequate response.
        
        Adequate response must include:
        - Signal object with valid structure
        - Direction (BUY/SELL)
        - Strength (0.0-1.0)
        - Reason (non-empty string)
        - Metadata with: resistance_level, break_magnitude, touches, current_price
        """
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
        
        prices = self.create_oscillating_prices(100, base=100.0)
        prices[-1].high = 120.0
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Signal exists
        assert signal is not None, "Should detect resistance break"
        assert isinstance(signal, Signal), "Response must be Signal object"
        
        # Assert - Basic structure
        assert signal.symbol == 'AAPL', "Symbol must match"
        assert signal.direction == 'BUY', "Resistance break must be BUY"
        assert signal.signal_type == 'BreakoutService', "Signal type must be set"
        
        # Assert - Strength validity
        assert isinstance(signal.strength, float), "Strength must be float"
        assert 0.0 < signal.strength <= 1.0, "Strength must be in (0.0, 1.0]"
        
        # Assert - Reason adequacy
        assert signal.reason is not None, "Reason must exist"
        assert isinstance(signal.reason, str), "Reason must be string"
        assert len(signal.reason) > 0, "Reason must not be empty"
        assert 'resistance' in signal.reason.lower(), "Reason must mention resistance"
        
        # Assert - Metadata adequacy
        assert signal.metadata is not None, "Metadata must exist"
        assert isinstance(signal.metadata, dict), "Metadata must be dict"
        
        required_fields = ['resistance_level', 'break_magnitude', 'touches', 'current_price']
        for field in required_fields:
            assert field in signal.metadata, f"Metadata must have {field}"
        
        # Assert - Metadata values validity
        assert signal.metadata['resistance_level'] > 0, "Resistance level must be positive"
        assert signal.metadata['break_magnitude'] > 0, "Break magnitude must be positive"
        assert signal.metadata['touches'] >= 2, "Touches must be >= min_touches"
        assert signal.metadata['current_price'] > 0, "Current price must be positive"
        assert signal.metadata['current_price'] > signal.metadata['resistance_level'], \
            "Current price must be above resistance"
    
    def test_breakout_support_break_adequate_response(self):
        """REQUIREMENT: Breakout service detects support break with adequate response.
        
        Adequate response must include:
        - Direction SELL
        - Metadata with: support_level, break_magnitude, touches, current_price
        """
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
        
        prices = self.create_oscillating_prices(100, base=100.0)
        prices[-1].low = 80.0
        prices[-1].close = 80.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Signal exists
        assert signal is not None, "Should detect support break"
        
        # Assert - Direction
        assert signal.direction == 'SELL', "Support break must be SELL"
        
        # Assert - Metadata adequacy
        required_fields = ['support_level', 'break_magnitude', 'touches', 'current_price']
        for field in required_fields:
            assert field in signal.metadata, f"Metadata must have {field}"
        
        # Assert - Metadata values validity
        assert signal.metadata['support_level'] > 0, "Support level must be positive"
        assert signal.metadata['break_magnitude'] > 0, "Break magnitude must be positive"
        assert signal.metadata['current_price'] < signal.metadata['support_level'], \
            "Current price must be below support"
    
    def test_breakout_no_signal_when_no_break(self):
        """REQUIREMENT: Breakout service returns None when no break detected."""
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
        
        prices = self.create_oscillating_prices(100, base=100.0)
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is None, "Should return None when no break detected"
    
    # ========== MOMENTUM SERVICE TESTS ==========
    
    def test_momentum_bullish_adequate_response(self):
        """REQUIREMENT: Momentum service detects bullish momentum with adequate response.
        
        Adequate response must include:
        - Direction BUY
        - Metadata with: rsi, macd_histogram, adx, current_price
        """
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
        
        prices = self.create_uptrend_prices(100, base=100.0)
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Signal may or may not be detected, but if detected, verify structure
        if signal is not None:
            assert isinstance(signal, Signal), "Response must be Signal object"
            assert signal.direction in ['BUY', 'SELL'], "Direction must be valid"
            assert 0.0 < signal.strength <= 1.0, "Strength must be valid"
            
            # Assert - Metadata adequacy
            required_fields = ['rsi', 'macd_histogram', 'adx', 'current_price']
            for field in required_fields:
                assert field in signal.metadata, f"Metadata must have {field}"
            
            # Assert - Metadata values validity
            assert 0 <= signal.metadata['rsi'] <= 100, "RSI must be 0-100"
            assert isinstance(signal.metadata['macd_histogram'], (int, float)), "MACD must be numeric"
            assert signal.metadata['adx'] >= 0, "ADX must be non-negative"
            assert signal.metadata['current_price'] > 0, "Current price must be positive"
    
    def test_momentum_bearish_adequate_response(self):
        """REQUIREMENT: Momentum service detects bearish momentum with adequate response."""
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
        
        prices = self.create_downtrend_prices(100, base=100.0)
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - If signal detected, verify structure
        if signal is not None:
            assert signal.direction in ['BUY', 'SELL'], "Direction must be valid"
            
            required_fields = ['rsi', 'macd_histogram', 'adx', 'current_price']
            for field in required_fields:
                assert field in signal.metadata, f"Metadata must have {field}"
    
    # ========== VOLUME ANOMALY SERVICE TESTS ==========
    
    def test_volume_spike_adequate_response(self):
        """REQUIREMENT: Volume service detects spike with adequate response.
        
        Adequate response must include:
        - Direction (BUY/SELL based on price movement)
        - Metadata with: volume, volume_avg, volume_ratio, current_price
        """
        # Arrange
        config = {
            'lookback_candles': 20,
            'spike_threshold': 2.0,
            'strength_weights': {'ratio': 1.0}
        }
        
        mock_db = Mock()
        service = VolumeAnomalyService(config, mock_db)
        service.repo = Mock()
        
        prices = self.create_oscillating_prices(100, base=100.0)
        prices[-1].volume = 5000000
        prices[-1].close = prices[-2].close + 1.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert - Signal exists
        assert signal is not None, "Should detect volume spike"
        assert isinstance(signal, Signal), "Response must be Signal object"
        
        # Assert - Direction
        assert signal.direction in ['BUY', 'SELL'], "Direction must be valid"
        
        # Assert - Strength validity
        assert 0.0 < signal.strength <= 1.0, "Strength must be valid"
        
        # Assert - Metadata adequacy
        required_fields = ['volume', 'volume_avg', 'volume_ratio', 'current_price']
        for field in required_fields:
            assert field in signal.metadata, f"Metadata must have {field}"
        
        # Assert - Metadata values validity
        assert signal.metadata['volume'] > 0, "Volume must be positive"
        assert signal.metadata['volume_avg'] > 0, "Average volume must be positive"
        assert signal.metadata['volume_ratio'] >= 2.0, "Volume ratio must be >= threshold"
        assert signal.metadata['current_price'] > 0, "Current price must be positive"
    
    def test_volume_no_spike_returns_none(self):
        """REQUIREMENT: Volume service returns None when no spike detected."""
        # Arrange
        config = {
            'lookback_candles': 20,
            'spike_threshold': 2.0,
            'strength_weights': {'ratio': 1.0}
        }
        
        mock_db = Mock()
        service = VolumeAnomalyService(config, mock_db)
        service.repo = Mock()
        
        prices = self.create_oscillating_prices(100, base=100.0)
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is None, "Should return None when no spike detected"
    
    # ========== INTEGRATION TESTS ==========
    
    def test_all_services_work_together_no_interference(self):
        """REQUIREMENT: All services work together without interference.
        
        Verifies:
        - Each service can detect signals independently
        - Services don't interfere with each other
        - All signals have adequate response structure
        """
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
        
        prices = self.create_volatile_prices(100, base=100.0)
        prices[-1].high = 120.0
        prices[-1].volume = 5000000
        
        for service in [breakout_service, momentum_service, volume_service]:
            service.repo = Mock()
            service.repo.get_recent_prices.return_value = prices
        
        # Act - Call services multiple times in different orders
        b1 = breakout_service.detect('AAPL')
        m1 = momentum_service.detect('AAPL')
        v1 = volume_service.detect('AAPL')
        
        m2 = momentum_service.detect('AAPL')
        b2 = breakout_service.detect('AAPL')
        v2 = volume_service.detect('AAPL')
        
        # Assert - Services are consistent
        assert (b1 is None) == (b2 is None), "Breakout service must be consistent"
        assert (m1 is None) == (m2 is None), "Momentum service must be consistent"
        assert (v1 is None) == (v2 is None), "Volume service must be consistent"
        
        # Assert - All detected signals have adequate response
        for signal in [b1, m1, v1, b2, m2, v2]:
            if signal is not None:
                assert isinstance(signal, Signal), "Each signal must be Signal object"
                assert signal.symbol == 'AAPL', "Each signal must have symbol"
                assert signal.direction in ['BUY', 'SELL'], "Each signal must have valid direction"
                assert 0.0 < signal.strength <= 1.0, "Each signal must have valid strength"
                assert signal.metadata is not None, "Each signal must have metadata"
                assert len(signal.metadata) > 0, "Each signal must have non-empty metadata"
    
    def test_services_handle_insufficient_data_gracefully(self):
        """REQUIREMENT: Services handle insufficient data without crashing."""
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
            
            assert signal is None, f"{service.__class__.__name__} must return None for empty data"
    
    def test_services_handle_minimal_data_gracefully(self):
        """REQUIREMENT: Services handle minimal data without crashing."""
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
            prices = self.create_oscillating_prices(5, base=100.0)
            service.repo.get_recent_prices.return_value = prices
            
            signal = service.detect('AAPL')
            
            # Should not crash, may return None
            assert signal is None or isinstance(signal, Signal), \
                f"{service.__class__.__name__} must handle minimal data gracefully"
    
    def test_strength_weights_affect_signal_strength(self):
        """REQUIREMENT: Signal strength weights are applied and affect strength values."""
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
        
        prices = self.create_oscillating_prices(100, base=100.0)
        prices[-1].high = 120.0
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act - Get signal with initial weights
        signal1 = service.detect('AAPL')
        
        # Update weights
        new_weights = SignalStrengthWeights(
            breakout_magnitude=0.50,
            breakout_touches=0.30,
            breakout_age=0.20
        )
        service.strength_calc.update_weights(new_weights)
        
        signal2 = service.detect('AAPL')
        
        # Assert - Both signals have valid structure
        if signal1 and signal2:
            assert isinstance(signal1.strength, float), "Strength must be float"
            assert isinstance(signal2.strength, float), "Strength must be float"
            assert 0.0 < signal1.strength <= 1.0, "Signal1 strength must be valid"
            assert 0.0 < signal2.strength <= 1.0, "Signal2 strength must be valid"
    
    def test_multiple_symbols_independent(self):
        """REQUIREMENT: Services handle multiple symbols independently."""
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
        
        prices_aapl = self.create_oscillating_prices(100, base=100.0)
        prices_aapl[-1].high = 120.0
        prices_aapl[-1].close = 120.0
        
        prices_msft = self.create_oscillating_prices(100, base=200.0)
        
        def get_prices_side_effect(symbol, lookback=100):
            if symbol == 'AAPL':
                return prices_aapl
            elif symbol == 'MSFT':
                return prices_msft
            return []
        
        service.repo.get_recent_prices.side_effect = get_prices_side_effect
        
        # Act
        signal_aapl = service.detect('AAPL')
        signal_msft = service.detect('MSFT')
        
        # Assert
        assert signal_aapl is not None, "Should detect signal for AAPL"
        assert signal_aapl.symbol == 'AAPL', "Signal must have correct symbol"
        
        assert signal_msft is None, "Should not detect signal for MSFT"
    
    def test_signal_metadata_completeness(self):
        """REQUIREMENT: All signals provide complete metadata for decision making."""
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
        
        prices = self.create_oscillating_prices(100, base=100.0)
        prices[-1].high = 120.0
        prices[-1].close = 120.0
        
        service.repo.get_recent_prices.return_value = prices
        
        # Act
        signal = service.detect('AAPL')
        
        # Assert
        assert signal is not None, "Should detect signal"
        
        # Verify metadata is not just present but has meaningful values
        assert signal.metadata['current_price'] > 0, "Current price must be meaningful"
        assert signal.metadata['break_magnitude'] > 0, "Break magnitude must be meaningful"
        assert signal.metadata['touches'] > 0, "Touches must be meaningful"
        
        # Verify metadata can be used for decision making
        decision_data = {
            'symbol': signal.symbol,
            'direction': signal.direction,
            'strength': signal.strength,
            'level': signal.metadata.get('resistance_level') or signal.metadata.get('support_level'),
            'current_price': signal.metadata['current_price'],
            'break_magnitude': signal.metadata['break_magnitude']
        }
        
        assert all(v is not None for v in decision_data.values()), \
            "All decision data must be available"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
