"""
SPRINT 4 QUICK REFERENCE
========================

Core Signal Services - Quick Start Guide
"""

# ============================================================================
# IMPORTS
# ============================================================================

"""
from services.base_signal_service import Signal, SignalDirection
from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from services.signal_repository import SignalRepository
from common.signal_strength import SignalStrengthWeights
from common.config import load_config
"""

# ============================================================================
# INITIALIZATION
# ============================================================================

"""
# Load configuration
config = load_config('config/signal_services.yaml')

# Initialize services
breakout = BreakoutService(config['signal_services']['breakout'], db)
momentum = MomentumService(config['signal_services']['momentum'], db)
volume = VolumeAnomalyService(config['signal_services']['volume_anomaly'], db)

# Initialize repository
repo = SignalRepository(db)
"""

# ============================================================================
# DETECT SIGNALS
# ============================================================================

"""
# Single symbol
signal = breakout.detect('AAPL')
if signal:
    print(f"{signal.direction} @ {signal.strength:.2f}")

# Multiple symbols
for symbol in ['AAPL', 'MSFT', 'GOOGL']:
    b_signal = breakout.detect(symbol)
    m_signal = momentum.detect(symbol)
    v_signal = volume.detect(symbol)
    
    signals = [s for s in [b_signal, m_signal, v_signal] if s]
    print(f"{symbol}: {len(signals)} signals")
"""

# ============================================================================
# SIGNAL OBJECT
# ============================================================================

"""
Signal attributes:
- symbol: str (e.g., 'AAPL')
- signal_type: str (e.g., 'breakout', 'momentum', 'volume_anomaly')
- direction: str ('BUY' or 'SELL')
- strength: float (0.0-1.0)
- reason: str (human-readable explanation)
- metadata: dict (additional data)
- detected_at: datetime
- created_at: datetime

Example:
signal.symbol          # 'AAPL'
signal.direction       # 'BUY'
signal.strength        # 0.75
signal.reason          # 'Broke above resistance at 150.00'
signal.metadata        # {'resistance_level': 150.0, ...}
"""

# ============================================================================
# BREAKOUT SERVICE
# ============================================================================

"""
Configuration:
{
    'lookback_candles': 100,
    'min_touches': 2,
    'base_tolerance': 0.01,
    'strength_weights': {
        'magnitude': 0.30,
        'touches': 0.40,
        'age': 0.30
    }
}

Usage:
service = BreakoutService(config, db)
signal = service.detect('AAPL')

if signal:
    print(f"Direction: {signal.direction}")
    print(f"Strength: {signal.strength:.2f}")
    print(f"Level: {signal.metadata['resistance_level']:.2f}")
    print(f"Break: {signal.metadata['break_magnitude']:.2%}")

Metadata:
- resistance_level: float
- break_magnitude: float
- touches: int
- current_price: float
- support_level: float (for SELL signals)
"""

# ============================================================================
# MOMENTUM SERVICE
# ============================================================================

"""
Configuration:
{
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

Usage:
service = MomentumService(config, db)
signal = service.detect('AAPL')

if signal:
    print(f"Direction: {signal.direction}")
    print(f"Strength: {signal.strength:.2f}")
    print(f"RSI: {signal.metadata['rsi']:.1f}")
    print(f"MACD: {signal.metadata['macd_histogram']:.4f}")
    print(f"ADX: {signal.metadata['adx']:.1f}")

Metadata:
- rsi: float (0-100)
- macd_histogram: float
- adx: float (0-100)
- current_price: float

Confirmation Logic:
- BUY: RSI > 50, MACD positive, ADX > 25 (need 2 of 3)
- SELL: RSI < 50, MACD negative, ADX > 25 (need 2 of 3)

Update Weights:
new_weights = SignalStrengthWeights(
    momentum_rsi=0.30,
    momentum_macd=0.35,
    momentum_adx=0.35
)
service.update_strength_weights(new_weights)
"""

# ============================================================================
# VOLUME ANOMALY SERVICE
# ============================================================================

"""
Configuration:
{
    'lookback_candles': 20,
    'spike_threshold': 2.0,
    'strength_weights': {
        'ratio': 1.0
    }
}

Usage:
service = VolumeAnomalyService(config, db)
signal = service.detect('AAPL')

if signal:
    print(f"Direction: {signal.direction}")
    print(f"Strength: {signal.strength:.2f}")
    print(f"Volume Ratio: {signal.metadata['volume_ratio']:.1f}x")
    print(f"Volume: {signal.metadata['volume']:,}")

Metadata:
- volume: int
- volume_avg: float
- volume_ratio: float
- current_price: float

Strength Calculation:
- 2x volume = 0.25 strength
- 5x volume = 1.0 strength
"""

# ============================================================================
# SIGNAL REPOSITORY
# ============================================================================

"""
Usage:
repo = SignalRepository(db)

# Get price data for indicators
prices = repo.get_recent_prices('AAPL', lookback=100)

# Save signal
repo.save({
    'symbol': 'AAPL',
    'signal_type': 'breakout',
    'direction': 'BUY',
    'strength': 0.75,
    'reason': 'Broke above resistance',
    'metadata': {...},
    'detected_at': datetime.utcnow()
})

# Save batch
repo.save_batch([signal1_dict, signal2_dict, ...])

# Get recent signals
signals = repo.get_recent_signals('AAPL', signal_type='momentum', hours=24)

# Health check
is_healthy = repo.health_check()
"""

# ============================================================================
# ERROR HANDLING
# ============================================================================

"""
All services return None on error:

signal = service.detect('AAPL')
if signal is None:
    # No signal detected or error occurred
    # Check logs for details
    pass

Common reasons for None:
- Insufficient data (< minimum candles)
- Calculation error (NaN, division by zero)
- Database error
- Invalid input

Check logs for details:
- service.logger.warning() - data issues
- service.logger.error() - calculation errors
- service.metrics.increment("detection_errors") - error count
"""

# ============================================================================
# METRICS
# ============================================================================

"""
Tracked metrics:
- detect_attempts: Total detection attempts
- breakout_detected: Successful breakout detections
- momentum_detected: Successful momentum detections
- volume_anomaly_detected: Successful volume detections
- detection_errors: Total errors

Access metrics:
count = service.metrics.get("detect_attempts")
"""

# ============================================================================
# LOGGING
# ============================================================================

"""
All services log important events:

service.logger.info("Signal detected", extra={
    'symbol': 'AAPL',
    'type': 'breakout',
    'strength': 0.75
})

service.logger.warning("Insufficient data", extra={
    'symbol': 'AAPL',
    'available': 10,
    'required': 14
})

service.logger.error("Detection failed", extra={
    'symbol': 'AAPL',
    'error': str(e)
})
"""

# ============================================================================
# COMMON PATTERNS
# ============================================================================

"""
PATTERN 1: Process all symbols
for symbol in symbols:
    signal = service.detect(symbol)
    if signal:
        print(f"{symbol}: {signal.direction}")

PATTERN 2: Combine signals
signals = []
signals.append(breakout.detect(symbol))
signals.append(momentum.detect(symbol))
signals.append(volume.detect(symbol))
signals = [s for s in signals if s]

PATTERN 3: Filter by strength
signal = service.detect(symbol)
if signal and signal.strength > 0.5:
    # Strong signal
    pass

PATTERN 4: Update weights
new_weights = SignalStrengthWeights(...)
momentum.update_strength_weights(new_weights)

PATTERN 5: Batch processing
for symbol in symbols:
    try:
        signal = service.detect(symbol)
    except Exception as e:
        logger.error(f"Failed: {symbol}", extra={'error': str(e)})
"""

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

"""
ISSUE: No signals detected
SOLUTION:
1. Check data availability: repo.get_recent_prices(symbol)
2. Check configuration: verify thresholds
3. Check logs: service.logger
4. Verify market conditions

ISSUE: Weak signals
SOLUTION:
1. Adjust strength weights
2. Lower thresholds
3. Increase lookback period
4. Check market regime

ISSUE: Too many false signals
SOLUTION:
1. Increase strength threshold
2. Adjust indicator parameters
3. Add more confirmation
4. Filter by market regime

ISSUE: Performance issues
SOLUTION:
1. Reduce lookback period
2. Use batch processing
3. Cache calculations
4. Profile code

ISSUE: Database errors
SOLUTION:
1. Check connection
2. Verify schema
3. Check permissions
4. Review logs
"""

# ============================================================================
# TESTING
# ============================================================================

"""
Run all tests:
pytest test_sprint4_signals.py -v

Run specific test:
pytest test_sprint4_signals.py::TestBreakoutService::test_detect_resistance_breakout -v

Run with coverage:
pytest test_sprint4_signals.py --cov=services --cov-report=html

Check coverage:
open htmlcov/index.html
"""

# ============================================================================
# CONFIGURATION
# ============================================================================

"""
Load configuration:
from common.config import load_config
config = load_config('config/signal_services.yaml')

Access configuration:
breakout_config = config['signal_services']['breakout']
momentum_config = config['signal_services']['momentum']
volume_config = config['signal_services']['volume_anomaly']

Modify configuration:
config['signal_services']['breakout']['min_touches'] = 3

Save configuration:
from common.config import save_config
save_config(config, 'config/signal_services.yaml')
"""

# ============================================================================
# INTEGRATION
# ============================================================================

"""
With Confidence Engine:
signals = [
    breakout.detect(symbol),
    momentum.detect(symbol),
    volume.detect(symbol)
]
signals = [s for s in signals if s]
confidence = confidence_engine.calculate(signals)

With Learning Engine:
new_weights = learning_engine.get_updated_weights()
momentum.update_strength_weights(new_weights)

With Risk Management:
signal = service.detect(symbol)
if signal:
    validated = risk_manager.validate(signal)
    if validated:
        # Execute trade
        pass
"""

# ============================================================================
# PERFORMANCE TIPS
# ============================================================================

"""
1. Cache price data between services
2. Use batch processing for multiple symbols
3. Reuse indicator calculations
4. Batch database writes
5. Use early exit for insufficient data
6. Monitor metrics for bottlenecks
7. Profile code regularly
8. Use connection pooling
"""

# ============================================================================
# NEXT STEPS
# ============================================================================

"""
1. Review all files
2. Run tests
3. Test with real data
4. Verify database integration
5. Proceed to Sprint 5 (Market Regime Service)
"""

print(__doc__)
