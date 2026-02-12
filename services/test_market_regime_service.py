"""Tests for Market Regime Service."""

import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch
import pandas as pd

from services.market_regime_service import MarketRegimeService


@pytest.fixture
def mock_db():
    """Create mock database."""
    return Mock()


@pytest.fixture
def config():
    """Create test configuration."""
    return {
        'adx_period': 14,
        'atr_period': 14,
        'lookback_candles': 100
    }


@pytest.fixture
def service(mock_db, config):
    """Create service instance."""
    return MarketRegimeService(config, mock_db)


def create_mock_price(timestamp, open_p, high, low, close, volume):
    """Create mock price object."""
    price = Mock()
    price.timestamp = timestamp
    price.open = open_p
    price.high = high
    price.low = low
    price.close = close
    price.volume = volume
    return price


def create_bullish_prices():
    """Create bullish price data."""
    prices = []
    close = 100
    for i in range(100):
        close += 0.5  # Uptrend
        prices.append(create_mock_price(
            datetime(2024, 1, 1, i // 4, i % 4 * 15),
            close - 0.2,
            close + 0.3,
            close - 0.5,
            close,
            1000000
        ))
    return prices


def create_bearish_prices():
    """Create bearish price data."""
    prices = []
    close = 100
    for i in range(100):
        close -= 0.5  # Downtrend
        prices.append(create_mock_price(
            datetime(2024, 1, 1, i // 4, i % 4 * 15),
            close + 0.2,
            close + 0.5,
            close - 0.3,
            close,
            1000000
        ))
    return prices


def create_sideways_prices():
    """Create sideways price data."""
    prices = []
    close = 100
    for i in range(100):
        # Oscillate around 100
        close = 100 + (5 * (1 if i % 2 == 0 else -1))
        prices.append(create_mock_price(
            datetime(2024, 1, 1, i // 4, i % 4 * 15),
            close - 0.1,
            close + 0.2,
            close - 0.2,
            close,
            1000000
        ))
    return prices


def test_detect_regime_bullish(service, mock_db):
    """Test bullish regime detection."""
    prices = create_bullish_prices()
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    
    assert result is not None
    assert result['symbol'] == "AAPL"
    assert result['regime'] in ['bullish', 'sideways']
    assert 0 <= result['trend_strength'] <= 1
    assert 0 <= result['confidence'] <= 1
    assert result['sma_short'] > 0
    assert result['sma_long'] > 0


def test_detect_regime_bearish(service, mock_db):
    """Test bearish regime detection."""
    prices = create_bearish_prices()
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    
    assert result is not None
    assert result['symbol'] == "AAPL"
    assert result['regime'] in ['bearish', 'sideways']
    assert 0 <= result['trend_strength'] <= 1
    assert 0 <= result['confidence'] <= 1


def test_detect_regime_sideways(service, mock_db):
    """Test sideways regime detection."""
    prices = create_sideways_prices()
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    
    assert result is not None
    assert result['symbol'] == "AAPL"
    assert result['regime'] == 'sideways'
    assert 0 <= result['trend_strength'] <= 1


def test_detect_regime_insufficient_data(service, mock_db):
    """Test with insufficient data."""
    prices = create_bullish_prices()[:20]  # Only 20 candles
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    
    assert result is None


def test_get_regime_multiplier_bullish_buy(service):
    """Test multiplier for aligned bullish/BUY."""
    regime = {
        'regime': 'bullish',
        'trend_strength': 0.8
    }
    
    multiplier = service.get_regime_multiplier(regime, 'BUY')
    
    # Should boost: 1.0 + (0.8 * 0.5) = 1.4
    assert 1.3 <= multiplier <= 1.5


def test_get_regime_multiplier_bullish_sell(service):
    """Test multiplier for misaligned bullish/SELL."""
    regime = {
        'regime': 'bullish',
        'trend_strength': 0.8
    }
    
    multiplier = service.get_regime_multiplier(regime, 'SELL')
    
    # Should reduce: 0.5 + (0.8 * 0.3) = 0.74
    assert 0.6 <= multiplier <= 0.8


def test_get_regime_multiplier_bearish_sell(service):
    """Test multiplier for aligned bearish/SELL."""
    regime = {
        'regime': 'bearish',
        'trend_strength': 0.7
    }
    
    multiplier = service.get_regime_multiplier(regime, 'SELL')
    
    # Should boost: 1.0 + (0.7 * 0.5) = 1.35
    assert 1.2 <= multiplier <= 1.5


def test_get_regime_multiplier_sideways(service):
    """Test multiplier for sideways regime."""
    regime = {
        'regime': 'sideways',
        'trend_strength': 0.5
    }
    
    multiplier = service.get_regime_multiplier(regime, 'BUY')
    
    # Should be neutral: 0.8
    assert multiplier == 0.8


def test_health_check_success(service, mock_db):
    """Test health check success."""
    mock_db.query.return_value.limit.return_value.all.return_value = []
    
    result = service.health_check()
    
    assert result is True


def test_health_check_failure(service, mock_db):
    """Test health check failure."""
    mock_db.query.side_effect = Exception("DB error")
    
    result = service.health_check()
    
    assert result is False


def test_get_metrics(service):
    """Test metrics collection."""
    service.metrics.increment("detect_attempts")
    service.metrics.increment("regime_detected")
    
    metrics = service.get_metrics()
    
    assert metrics['detect_attempts'] >= 1
    assert metrics['regime_detected'] >= 1
    assert metrics['detection_errors'] == 0


def test_calculate_trend_strength():
    """Test trend strength calculation."""
    service = MarketRegimeService({}, Mock())
    
    # Strong uptrend
    strength = service._calculate_trend_strength(110, 100, 115)
    assert 0.5 <= strength <= 1.0
    
    # Weak trend
    strength = service._calculate_trend_strength(101, 100, 102)
    assert 0 <= strength <= 0.2
    
    # No trend
    strength = service._calculate_trend_strength(100, 100, 100)
    assert strength == 0.0


def test_classify_regime():
    """Test regime classification."""
    service = MarketRegimeService({}, Mock())
    
    # Bullish
    regime = service._classify_regime(110, 100, 30, 0.8)
    assert regime == 'bullish'
    
    # Bearish
    regime = service._classify_regime(90, 100, 30, 0.8)
    assert regime == 'bearish'
    
    # Sideways (low ADX)
    regime = service._classify_regime(110, 100, 15, 0.8)
    assert regime == 'sideways'


def test_calculate_volatility_percentile():
    """Test volatility percentile calculation."""
    service = MarketRegimeService({}, Mock())
    
    # Low volatility
    percentile = service._calculate_volatility_percentile(1.0)
    assert 0 <= percentile <= 30
    
    # High volatility
    percentile = service._calculate_volatility_percentile(5.0)
    assert 80 <= percentile <= 100
    
    # Very high volatility
    percentile = service._calculate_volatility_percentile(10.0)
    assert percentile == 100


def test_calculate_confidence():
    """Test confidence calculation."""
    service = MarketRegimeService({}, Mock())
    
    # Bullish with strong trend
    confidence = service._calculate_confidence('bullish', 0.8, 40)
    assert 0.5 <= confidence <= 1.0
    
    # Sideways
    confidence = service._calculate_confidence('sideways', 0.5, 20)
    assert confidence == 0.5
    
    # Bearish with weak trend
    confidence = service._calculate_confidence('bearish', 0.2, 10)
    assert 0 <= confidence <= 0.5
