"""
SPRINT 4 IMPLEMENTATION GUIDE
=============================

Core Signal Services - Complete Implementation

This guide covers the three core signal detection services for the Indian stock market.
"""

# ============================================================================
# OVERVIEW
# ============================================================================

"""
Sprint 4 implements three independent signal detection services:

1. BREAKOUT SERVICE
   - Detects resistance/support level breaks
   - Uses adaptive clustering tolerance
   - Configurable strength weights
   - Handles all stock types (penny to large-cap)

2. MOMENTUM SERVICE
   - Detects trend continuation
   - Uses RSI, MACD, ADX indicators
   - Safe calculation with minimum candle validation
   - Multi-indicator confirmation (2 of 3)

3. VOLUME ANOMALY SERVICE
   - Detects unusual volume spikes
   - Correlates with price direction
   - Configurable spike threshold
   - Lightweight and fast

All services:
- Inherit from BaseSignalService
- Use configurable strength weights
- Integrate with learning engine
- Support IST timezone
- Have comprehensive error handling
"""

# ============================================================================
# FILE STRUCTURE
# ============================================================================

"""
services/
├── base_signal_service.py          # Base class + Signal model
├── signal_repository.py            # Database operations
├── breakout_service.py             # Breakout detection
├── momentum_service.py             # Momentum detection
└── volume_anomaly_service.py       # Volume anomaly detection

config/
└── signal_services.yaml            # Configuration

tests/
└── test_sprint4_signals.py         # Comprehensive tests
"""

# ============================================================================
# QUICK START
# ============================================================================

"""
1. INITIALIZE SERVICES

from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from common.config import load_config

config = load_config('config/signal_services.yaml')

breakout_service = BreakoutService(config['signal_services']['breakout'], db)
momentum_service = MomentumService(config['signal_services']['momentum'], db)
volume_service = VolumeAnomalyService(config['signal_services']['volume_anomaly'], db)


2. DETECT SIGNALS

# Detect breakout
signal = breakout_service.detect('AAPL')
if signal:
    print(f"Breakout: {signal.direction} @ {signal.strength:.2f}")

# Detect momentum
signal = momentum_service.detect('AAPL')
if signal:
    print(f"Momentum: {signal.direction} @ {signal.strength:.2f}")

# Detect volume anomaly
signal = volume_service.detect('AAPL')
if signal:
    print(f"Volume: {signal.direction} @ {signal.strength:.2f}")


3. PROCESS MULTIPLE SYMBOLS

symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA']

for symbol in symbols:
    breakout = breakout_service.detect(symbol)
    momentum = momentum_service.detect(symbol)
    volume = volume_service.detect(symbol)
    
    # Combine signals (confidence engine will do this)
    signals = [s for s in [breakout, momentum, volume] if s]
    
    if signals:
        print(f"{symbol}: {len(signals)} signals detected")


4. UPDATE WEIGHTS (Learning Engine)

from common.signal_strength import SignalStrengthWeights

new_weights = SignalStrengthWeights(
    breakout_magnitude=0.35,  # Increased
    breakout_touches=0.35,    # Decreased
    breakout_age=0.30,
    momentum_rsi=0.30,
    momentum_macd=0.35,
    momentum_adx=0.35,
    volume_ratio=1.0
)

momentum_service.update_strength_weights(new_weights)
"""

# ============================================================================
# SERVICE DETAILS
# ============================================================================

"""
BREAKOUT SERVICE
================

Purpose: Detect resistance/support level breaks

Algorithm:
1. Find local highs and lows
2. Cluster nearby levels (adaptive tolerance)
3. Check if price broke through
4. Calculate break magnitude
5. Return signal with strength

Configuration:
  lookback_candles: 100      # Historical data to analyze
  min_touches: 2             # Minimum touches to form level
  base_tolerance: 0.01       # Base clustering tolerance (1%)
  
  strength_weights:
    magnitude: 0.30          # Break size (30%)
    touches: 0.40            # Level strength (40%)
    age: 0.30                # Level age (30%)

Adaptive Tolerance:
- Penny stocks (< $5): 2x multiplier
- Mid-cap ($5-50): 1x multiplier
- Large-cap (> $50): 0.7x multiplier
- High volatility (> 5%): 1.5x multiplier
- Medium volatility (2-5%): 1.0x multiplier
- Low volatility (< 2%): 0.8x multiplier
- Clamped to 0.5% - 5%

Example:
  service = BreakoutService(config, db)
  signal = service.detect('AAPL')
  
  if signal:
      print(f"Direction: {signal.direction}")
      print(f"Strength: {signal.strength:.2f}")
      print(f"Level: {signal.metadata['resistance_level']:.2f}")
      print(f"Break: {signal.metadata['break_magnitude']:.2%}")


MOMENTUM SERVICE
================

Purpose: Detect trend continuation using technical indicators

Indicators:
1. RSI (Relative Strength Index)
   - Period: 14 candles
   - Minimum: 14 candles
   - Overbought: > 70
   - Oversold: < 30

2. MACD (Moving Average Convergence Divergence)
   - Fast: 12, Slow: 26, Signal: 9
   - Minimum: 26 candles
   - Positive: MACD > Signal

3. ADX (Average Directional Index)
   - Period: 14 candles
   - Minimum: 14 candles
   - Strong trend: > 25

Confirmation Logic:
- BUY: Need 2 of 3 indicators bullish
  - RSI > 50
  - MACD positive with positive histogram
  - ADX > 25 (strong trend)

- SELL: Need 2 of 3 indicators bearish
  - RSI < 50
  - MACD negative with negative histogram
  - ADX > 25 (strong trend)

Configuration:
  rsi_period: 14
  macd_fast: 12
  macd_slow: 26
  macd_signal: 9
  adx_period: 14
  
  strength_weights:
    rsi: 0.33                # RSI importance (33%)
    macd: 0.33               # MACD importance (33%)
    adx: 0.34                # ADX importance (34%)

Edge Case Handling:
- Validates minimum candles before calculation
- Returns None if insufficient data
- Handles NaN values gracefully
- Handles division by zero
- Logs warnings for debugging

Example:
  service = MomentumService(config, db)
  signal = service.detect('AAPL')
  
  if signal:
      print(f"Direction: {signal.direction}")
      print(f"Strength: {signal.strength:.2f}")
      print(f"RSI: {signal.metadata['rsi']:.1f}")
      print(f"MACD: {signal.metadata['macd_histogram']:.4f}")
      print(f"ADX: {signal.metadata['adx']:.1f}")


VOLUME ANOMALY SERVICE
======================

Purpose: Detect unusual volume spikes

Algorithm:
1. Calculate average volume (last 20 candles)
2. Compare current volume to average
3. If ratio >= threshold (2.0x), detect spike
4. Determine direction from price movement
5. Return signal with strength

Configuration:
  lookback_candles: 20       # Candles for average
  spike_threshold: 2.0       # 2x average = spike
  
  strength_weights:
    ratio: 1.0               # Volume ratio importance

Strength Calculation:
- Normalized: (ratio - 1) / 4
- 2x volume = 0.25 strength
- 5x volume = 1.0 strength
- Clamped to 0.0-1.0

Example:
  service = VolumeAnomalyService(config, db)
  signal = service.detect('AAPL')
  
  if signal:
      print(f"Direction: {signal.direction}")
      print(f"Strength: {signal.strength:.2f}")
      print(f"Volume Ratio: {signal.metadata['volume_ratio']:.1f}x")
      print(f"Volume: {signal.metadata['volume']:,}")
"""

# ============================================================================
# INTEGRATION WITH EXISTING SERVICES
# ============================================================================

"""
DATA FLOW:

Data Ingestion Service (Sprint 3)
    ↓ (provides raw prices)
Noise Filter Service (Sprint 2)
    ↓ (provides filtered moves)
Signal Services (Sprint 4)
    ├─ Breakout Service
    ├─ Momentum Service
    └─ Volume Anomaly Service
    ↓ (provides signals)
Confidence Engine (Sprint 6)
    ↓ (combines signals)
Risk Management (Sprint 7)
    ↓ (validates signals)
Predictions (stored in database)


DATABASE INTEGRATION:

Tables Used:
- prices_raw: Raw price data (from ingestion)
- filtered_moves: Filtered price moves (from noise filter)
- signals: Generated signals (written by signal services)

Signal Repository:
- Handles all database operations
- Provides query methods for price data
- Persists signals with metadata
- Supports batch operations

Example:
  repo = SignalRepository(db)
  
  # Get recent prices for indicator calculation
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
  
  # Get recent signals
  signals = repo.get_recent_signals('AAPL', signal_type='momentum', hours=24)
"""

# ============================================================================
# CONFIGURATION MANAGEMENT
# ============================================================================

"""
YAML Configuration (config/signal_services.yaml):

signal_services:
  breakout:
    lookback_candles: 100
    min_touches: 2
    base_tolerance: 0.01
    strength_weights:
      magnitude: 0.30
      touches: 0.40
      age: 0.30
  
  momentum:
    rsi_period: 14
    macd_fast: 12
    macd_slow: 26
    macd_signal: 9
    adx_period: 14
    strength_weights:
      rsi: 0.33
      macd: 0.33
      adx: 0.34
  
  volume_anomaly:
    lookback_candles: 20
    spike_threshold: 2.0
    strength_weights:
      ratio: 1.0

signals:
  min_strength: 0.3
  max_signals_per_symbol: 10
  signal_ttl_hours: 24


LOADING CONFIGURATION:

from common.config import load_config

config = load_config('config/signal_services.yaml')

breakout_config = config['signal_services']['breakout']
momentum_config = config['signal_services']['momentum']
volume_config = config['signal_services']['volume_anomaly']


RUNTIME UPDATES:

# Update weights from learning engine
from common.signal_strength import SignalStrengthWeights

new_weights = SignalStrengthWeights(
    momentum_rsi=0.30,
    momentum_macd=0.35,
    momentum_adx=0.35
)

momentum_service.update_strength_weights(new_weights)
"""

# ============================================================================
# ERROR HANDLING
# ============================================================================

"""
All services handle errors gracefully:

1. INSUFFICIENT DATA
   - Returns None if not enough candles
   - Logs warning with details
   - Increments error metric

2. CALCULATION ERRORS
   - Catches exceptions
   - Logs error with context
   - Returns None
   - Increments error metric

3. DATABASE ERRORS
   - Caught by repository
   - Logged with details
   - Propagated to caller
   - Caller decides action

4. INVALID DATA
   - NaN values handled
   - Division by zero prevented
   - Outliers detected
   - Graceful degradation

Example Error Handling:

try:
    signal = service.detect('AAPL')
except Exception as e:
    logger.error(f"Detection failed: {e}")
    # Fallback logic
    signal = None

if signal is None:
    logger.warning("No signal detected")
    # Continue with next symbol
"""

# ============================================================================
# TESTING
# ============================================================================

"""
Run Tests:

pytest test_sprint4_signals.py -v

Test Coverage:
- Base signal service (normalization, creation)
- Breakout service (detection, clustering, levels)
- Momentum service (indicators, confirmation)
- Volume anomaly service (spike detection)
- Indicator validation
- Signal strength calculation
- Edge cases and error handling

Coverage Target: 80%+

Example Test:

def test_detect_resistance_breakout():
    service = BreakoutService(config, mock_db)
    service.repo = Mock()
    
    # Create prices with resistance break
    prices = create_mock_prices()
    prices[-1].close = 115.0  # Break above
    
    service.repo.get_recent_prices.return_value = prices
    
    signal = service.detect('AAPL')
    
    assert signal is not None
    assert signal.direction == 'BUY'
    assert signal.strength > 0.0
"""

# ============================================================================
# PERFORMANCE CONSIDERATIONS
# ============================================================================

"""
OPTIMIZATION:

1. CACHING
   - Cache price data between services
   - Cache indicator calculations
   - Cache level calculations

2. BATCH PROCESSING
   - Process multiple symbols in parallel
   - Reuse data fetches
   - Batch database writes

3. EARLY EXIT
   - Return None early if insufficient data
   - Skip expensive calculations if not needed
   - Use short-circuit evaluation

4. METRICS
   - Track detection attempts
   - Track successful detections
   - Track errors
   - Monitor performance

Example Metrics:

service.metrics.increment("detect_attempts")
service.metrics.increment("breakout_detected")
service.metrics.increment("detection_errors")
service.metrics.gauge("signal_strength", 0.75)


PERFORMANCE TARGETS:

- Single symbol detection: < 100ms
- Batch (100 symbols): < 5 seconds
- Memory usage: < 100MB
- Database queries: < 50ms
"""

# ============================================================================
# NEXT STEPS
# ============================================================================

"""
After Sprint 4:

1. SPRINT 5: Market Regime Service
   - Detects market conditions (bullish/bearish/sideways)
   - Provides regime multiplier for signals
   - Cached daily

2. SPRINT 6: Confidence Engine
   - Combines signals from all services
   - Applies regime multiplier
   - Generates final predictions

3. SPRINT 7: Risk Management
   - Validates predictions
   - Applies stop loss and take profit
   - Manages position sizing

4. SPRINT 8: Performance Tracking
   - Tracks prediction outcomes
   - Calculates metrics
   - Feeds data to learning engine

5. SPRINT 9: Learning Engine
   - Updates signal weights
   - Optimizes thresholds
   - Detects performance drift
"""

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

"""
COMMON ISSUES:

1. NO SIGNALS DETECTED
   - Check data availability
   - Verify configuration
   - Check indicator thresholds
   - Review logs for warnings

2. WEAK SIGNALS
   - Adjust strength weights
   - Lower thresholds
   - Increase lookback period
   - Check market conditions

3. TOO MANY FALSE SIGNALS
   - Increase strength threshold
   - Adjust indicator parameters
   - Add more confirmation
   - Filter by market regime

4. PERFORMANCE ISSUES
   - Reduce lookback period
   - Use batch processing
   - Cache calculations
   - Profile code

5. DATABASE ERRORS
   - Check connection
   - Verify schema
   - Check permissions
   - Review logs
"""

print(__doc__)
