"""Verification script for Market Regime Service integration."""

import sys
from datetime import datetime
from unittest.mock import Mock, MagicMock

# Mock database and models
sys.modules['models'] = MagicMock()

from services.market_regime_service import MarketRegimeService
from services.confidence_engine_service import ConfidenceEngine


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


def create_test_prices(trend='bullish'):
    """Create test price data."""
    prices = []
    close = 100
    
    for i in range(100):
        if trend == 'bullish':
            close += 0.5
        elif trend == 'bearish':
            close -= 0.5
        else:  # sideways
            close = 100 + (5 if i % 2 == 0 else -5)
        
        prices.append(create_mock_price(
            datetime(2024, 1, 1, i // 4, i % 4 * 15),
            close - 0.2,
            close + 0.3,
            close - 0.5,
            close,
            1000000
        ))
    
    return prices


def test_market_regime_service():
    """Test Market Regime Service."""
    print("=" * 60)
    print("Testing Market Regime Service")
    print("=" * 60)
    
    # Create mock database
    mock_db = Mock()
    
    # Create service
    config = {
        'adx_period': 14,
        'atr_period': 14,
        'lookback_candles': 100
    }
    service = MarketRegimeService(config, mock_db)
    
    # Test 1: Bullish regime
    print("\n[Test 1] Bullish Regime Detection")
    prices = create_test_prices('bullish')
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    if result:
        print(f"✓ Regime: {result['regime']}")
        print(f"✓ Trend Strength: {result['trend_strength']:.2f}")
        print(f"✓ Confidence: {result['confidence']:.2f}")
        print(f"✓ SMA Short: {result['sma_short']:.2f}")
        print(f"✓ SMA Long: {result['sma_long']:.2f}")
    else:
        print("✗ Failed to detect regime")
        return False
    
    # Test 2: Regime multiplier - aligned signal
    print("\n[Test 2] Regime Multiplier - Aligned Signal (Bullish + BUY)")
    multiplier = service.get_regime_multiplier(result, 'BUY')
    print(f"✓ Multiplier: {multiplier:.2f}")
    if 1.0 <= multiplier <= 1.5:
        print("✓ Multiplier in expected range (1.0-1.5)")
    else:
        print(f"✗ Multiplier out of range: {multiplier}")
        return False
    
    # Test 3: Regime multiplier - misaligned signal
    print("\n[Test 3] Regime Multiplier - Misaligned Signal (Bullish + SELL)")
    multiplier = service.get_regime_multiplier(result, 'SELL')
    print(f"✓ Multiplier: {multiplier:.2f}")
    if 0.5 <= multiplier <= 0.8:
        print("✓ Multiplier in expected range (0.5-0.8)")
    else:
        print(f"✗ Multiplier out of range: {multiplier}")
        return False
    
    # Test 4: Bearish regime
    print("\n[Test 4] Bearish Regime Detection")
    prices = create_test_prices('bearish')
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    if result:
        print(f"✓ Regime: {result['regime']}")
        print(f"✓ Trend Strength: {result['trend_strength']:.2f}")
    else:
        print("✗ Failed to detect regime")
        return False
    
    # Test 5: Sideways regime
    print("\n[Test 5] Sideways Regime Detection")
    prices = create_test_prices('sideways')
    mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = prices
    
    result = service.detect_regime("AAPL")
    if result:
        print(f"✓ Regime: {result['regime']}")
        multiplier = service.get_regime_multiplier(result, 'BUY')
        print(f"✓ Multiplier: {multiplier:.2f}")
        if multiplier == 0.8:
            print("✓ Sideways multiplier is 0.8")
        else:
            print(f"✗ Sideways multiplier should be 0.8, got {multiplier}")
            return False
    else:
        print("✗ Failed to detect regime")
        return False
    
    # Test 6: Health check
    print("\n[Test 6] Health Check")
    mock_db.query.return_value.limit.return_value.all.return_value = []
    if service.health_check():
        print("✓ Health check passed")
    else:
        print("✗ Health check failed")
        return False
    
    # Test 7: Metrics
    print("\n[Test 7] Metrics Collection")
    metrics = service.get_metrics()
    print(f"✓ Detection Attempts: {metrics['detect_attempts']}")
    print(f"✓ Regimes Detected: {metrics['regime_detected']}")
    print(f"✓ Detection Errors: {metrics['detection_errors']}")
    
    return True


def test_confidence_engine_integration():
    """Test Confidence Engine integration."""
    print("\n" + "=" * 60)
    print("Testing Confidence Engine Integration")
    print("=" * 60)
    
    # Create mock database
    mock_db = Mock()
    
    # Create confidence engine
    config = {
        'market_regime': {
            'adx_period': 14,
            'atr_period': 14,
            'lookback_candles': 100
        }
    }
    
    try:
        engine = ConfidenceEngine(config, mock_db)
        print("\n✓ Confidence Engine initialized with Market Regime Service")
        
        # Verify regime service is created
        if hasattr(engine, 'regime_service'):
            print("✓ Market Regime Service is available in Confidence Engine")
        else:
            print("✗ Market Regime Service not found in Confidence Engine")
            return False
        
        # Verify health check
        mock_db.query.return_value.limit.return_value.all.return_value = []
        if engine.regime_service.health_check():
            print("✓ Market Regime Service health check passed")
        else:
            print("✗ Market Regime Service health check failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Failed to initialize Confidence Engine: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Market Regime Service Verification")
    print("=" * 60)
    
    # Test Market Regime Service
    if not test_market_regime_service():
        print("\n✗ Market Regime Service tests failed")
        return False
    
    # Test Confidence Engine Integration
    if not test_confidence_engine_integration():
        print("\n✗ Confidence Engine integration tests failed")
        return False
    
    print("\n" + "=" * 60)
    print("✓ All tests passed!")
    print("=" * 60)
    print("\nMarket Regime Service is ready for use.")
    print("\nNext steps:")
    print("1. Run: pytest services/test_market_regime_service.py -v")
    print("2. Configure scheduler to run regime detection daily")
    print("3. Monitor regime multiplier impact on prediction accuracy")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
