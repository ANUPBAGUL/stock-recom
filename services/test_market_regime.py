"""Market regime service tests."""

import pytest
import pandas as pd
from datetime import datetime
from unittest.mock import Mock, MagicMock
from services.market_regime_service import MarketRegimeService
from services.market_regime_models import MarketRegime, RegimeType


@pytest.fixture
def mock_db():
    return Mock()


@pytest.fixture
def config():
    return {
        'sma_short': 20,
        'sma_long': 50,
        'atr_period': 14,
        'adx_period': 14,
        'lookback_candles': 100
    }


@pytest.fixture
def service(mock_db, config):
    return MarketRegimeService(config, mock_db)


def create_bullish_data(length: int = 200) -> pd.DataFrame:
    """Create bullish price data."""
    closes = [100 + i * 0.5 for i in range(length)]
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=length),
        'open': closes,
        'high': [c + 1 for c in closes],
        'low': [c - 1 for c in closes],
        'close': closes,
        'volume': [1000000] * length
    })


def create_bearish_data(length: int = 200) -> pd.DataFrame:
    """Create bearish price data."""
    closes = [100 - i * 0.5 for i in range(length)]
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=length),
        'open': closes,
        'high': [c + 1 for c in closes],
        'low': [c - 1 for c in closes],
        'close': closes,
        'volume': [1000000] * length
    })


def create_sideways_data(length: int = 200) -> pd.DataFrame:
    """Create sideways price data."""
    closes = [100 + (i % 10) - 5 for i in range(length)]
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=length),
        'open': closes,
        'high': [c + 1 for c in closes],
        'low': [c - 1 for c in closes],
        'close': closes,
        'volume': [1000000] * length
    })


def test_bullish_regime_detection(service):
    """Test bullish regime detection."""
    data = create_bullish_data()
    
    class MockPrice:
        def __init__(self, row):
            self.timestamp = row['timestamp']
            self.open = row['open']
            self.high = row['high']
            self.low = row['low']
            self.close = row['close']
            self.volume = row['volume']
    
    prices = [MockPrice(row) for _, row in data.iterrows()]
    service.repo.get_historical_prices = Mock(return_value=prices)
    service.repo.insert_regime = Mock()
    
    regime = service.detect_regime('AAPL')
    
    assert regime is not None
    assert regime.regime == RegimeType.BULLISH
    assert regime.trend_strength > 0.3


def test_bearish_regime_detection(service):
    """Test bearish regime detection."""
    data = create_bearish_data()
    
    class MockPrice:
        def __init__(self, row):
            self.timestamp = row['timestamp']
            self.open = row['open']
            self.high = row['high']
            self.low = row['low']
            self.close = row['close']
            self.volume = row['volume']
    
    prices = [MockPrice(row) for _, row in data.iterrows()]
    service.repo.get_historical_prices = Mock(return_value=prices)
    service.repo.insert_regime = Mock()
    
    regime = service.detect_regime('AAPL')
    
    assert regime is not None
    assert regime.regime == RegimeType.BEARISH


def test_sideways_regime_detection(service):
    """Test sideways regime detection."""
    data = create_sideways_data()
    
    class MockPrice:
        def __init__(self, row):
            self.timestamp = row['timestamp']
            self.open = row['open']
            self.high = row['high']
            self.low = row['low']
            self.close = row['close']
            self.volume = row['volume']
    
    prices = [MockPrice(row) for _, row in data.iterrows()]
    service.repo.get_historical_prices = Mock(return_value=prices)
    service.repo.insert_regime = Mock()
    
    regime = service.detect_regime('AAPL')
    
    assert regime is not None
    assert regime.regime == RegimeType.SIDEWAYS


def test_regime_multiplier_aligned_buy(service):
    """Test regime multiplier for aligned BUY signal."""
    regime = MarketRegime(
        symbol='AAPL',
        regime=RegimeType.BULLISH,
        trend_strength=0.8,
        trend_direction=0.8,
        volatility=2.5,
        volatility_percentile=50.0,
        support_level=100.0,
        resistance_level=110.0,
        confidence=0.75,
        sma_short=105.0,
        sma_long=100.0,
        atr=2.5,
        adx=35.0,
        detected_at=datetime.utcnow()
    )
    
    multiplier = service.get_regime_multiplier(regime, 'BUY')
    assert multiplier > 1.0
    assert multiplier <= 1.5


def test_regime_multiplier_misaligned_sell(service):
    """Test regime multiplier for misaligned SELL signal."""
    regime = MarketRegime(
        symbol='AAPL',
        regime=RegimeType.BULLISH,
        trend_strength=0.8,
        trend_direction=0.8,
        volatility=2.5,
        volatility_percentile=50.0,
        support_level=100.0,
        resistance_level=110.0,
        confidence=0.75,
        sma_short=105.0,
        sma_long=100.0,
        atr=2.5,
        adx=35.0,
        detected_at=datetime.utcnow()
    )
    
    multiplier = service.get_regime_multiplier(regime, 'SELL')
    assert multiplier < 1.0
    assert multiplier >= 0.5


def test_regime_multiplier_sideways(service):
    """Test regime multiplier in sideways market."""
    regime = MarketRegime(
        symbol='AAPL',
        regime=RegimeType.SIDEWAYS,
        trend_strength=0.2,
        trend_direction=0.0,
        volatility=1.5,
        volatility_percentile=30.0,
        support_level=100.0,
        resistance_level=105.0,
        confidence=0.4,
        sma_short=102.5,
        sma_long=102.5,
        atr=1.5,
        adx=15.0,
        detected_at=datetime.utcnow()
    )
    
    multiplier = service.get_regime_multiplier(regime, 'BUY')
    assert multiplier == 0.8


def test_insufficient_data(service):
    """Test handling of insufficient data."""
    service.repo.get_historical_prices = Mock(return_value=[])
    
    regime = service.detect_regime('AAPL')
    
    assert regime is None


def test_health_check(service):
    """Test health check."""
    service.repo.health_check = Mock(return_value=True)
    
    assert service.health_check() is True


def test_get_metrics(service):
    """Test metrics collection."""
    service.metrics.get = Mock(side_effect=lambda k, d: d)
    
    metrics = service.get_metrics()
    
    assert 'detect_attempts' in metrics
    assert 'regime_detected' in metrics
    assert 'detection_errors' in metrics
