"""
SPRINT 4 UPDATE: Core Signal Services - Enhanced Specification
==============================================================

Updates to address critical issues:
1. Technical indicator edge case handling
2. Adaptive clustering tolerance
3. Configurable signal strength weights
"""

# ISSUE 1: TECHNICAL INDICATOR EDGE CASES
# ========================================

# PROBLEM:
# - RSI needs 14 candles minimum
# - MACD needs 26 candles minimum
# - ADX needs 14 candles minimum
# - No graceful handling of insufficient data

# SOLUTION: IndicatorValidator + Safe Calculators

from common.indicators import (
    IndicatorConfig,
    IndicatorValidator,
    RSICalculator,
    MACDCalculator,
    ADXCalculator,
    ATRCalculator
)

# Configuration
config = IndicatorConfig(
    rsi_period=14,
    rsi_min_candles=14,
    macd_fast=12,
    macd_slow=26,
    macd_signal=9,
    macd_min_candles=26,
    adx_period=14,
    adx_min_candles=14,
    atr_period=14,
    atr_min_candles=14
)

# Validation
validator = IndicatorValidator(config)
validation = validator.validate_all(len(data))

if not validation['rsi']:
    print(f"Insufficient data for RSI: {len(data)} < {config.rsi_min_candles}")
    rsi = None
else:
    rsi_calc = RSICalculator(config)
    rsi = rsi_calc.calculate(data)

if not validation['macd']:
    print(f"Insufficient data for MACD: {len(data)} < {config.macd_min_candles}")
    macd = None
else:
    macd_calc = MACDCalculator(config)
    macd = macd_calc.calculate(data)

if not validation['adx']:
    print(f"Insufficient data for ADX: {len(data)} < {config.adx_min_candles}")
    adx = None
else:
    adx_calc = ADXCalculator(config)
    adx = adx_calc.calculate(data)

# Handle None results gracefully
if rsi is None or macd is None or adx is None:
    print("Cannot generate momentum signal: insufficient data")
    return None


# ISSUE 2: ADAPTIVE CLUSTERING TOLERANCE
# =======================================

# PROBLEM:
# - Fixed 1% tolerance too tight for volatile stocks
# - Penny stocks: 1% = $0.05 move
# - Large caps: 1% = $2-3 move
# - Should adapt to price and volatility

# SOLUTION: AdaptiveClusteringTolerance

from common.indicators import AdaptiveClusteringTolerance

# Initialize
tolerance_calc = AdaptiveClusteringTolerance(base_tolerance=0.01)

# Get adaptive tolerance for symbol
tolerance = tolerance_calc.get_tolerance_for_symbol(data)

print(f"Adaptive tolerance for {symbol}: {tolerance:.2%}")

# Use in resistance/support detection
def cluster_levels(highs: list, tolerance: float) -> list:
    """Cluster nearby highs with adaptive tolerance."""
    if not highs:
        return []
    
    clusters = []
    sorted_highs = sorted(highs, key=lambda h: h['price'])
    
    current_cluster = [sorted_highs[0]]
    
    for high in sorted_highs[1:]:
        # Use adaptive tolerance
        if abs(high['price'] - current_cluster[0]['price']) / current_cluster[0]['price'] <= tolerance:
            current_cluster.append(high)
        else:
            if len(current_cluster) >= 2:
                clusters.append({
                    'level': sum(h['price'] for h in current_cluster) / len(current_cluster),
                    'touches': [h['index'] for h in current_cluster]
                })
            current_cluster = [high]
    
    if len(current_cluster) >= 2:
        clusters.append({
            'level': sum(h['price'] for h in current_cluster) / len(current_cluster),
            'touches': [h['index'] for h in current_cluster]
        })
    
    return clusters


# ISSUE 3: CONFIGURABLE SIGNAL STRENGTH WEIGHTS
# ==============================================

# PROBLEM:
# - Signal strength weights hardcoded
# - Cannot be adjusted by learning engine
# - No flexibility for optimization

# SOLUTION: SignalStrengthWeights + Configurable Calculators

from common.signal_strength import (
    SignalStrengthWeights,
    SignalStrengthCalculator,
    BreakoutStrengthCalculator,
    MomentumStrengthCalculator,
    VolumeStrengthCalculator
)

# Default weights
default_weights = SignalStrengthWeights(
    breakout_magnitude=0.30,
    breakout_touches=0.40,
    breakout_age=0.30,
    momentum_rsi=0.33,
    momentum_macd=0.33,
    momentum_adx=0.34,
    volume_ratio=1.0
)

# Validate weights
if not default_weights.validate():
    raise ValueError("Weights do not sum to 1.0")

# Create calculator
strength_calc = SignalStrengthCalculator(default_weights)

# Calculate breakout strength
breakout_strength = strength_calc.breakout.calculate(
    break_magnitude=0.02,  # 2% break
    touches=3,
    age_candles=50
)

# Calculate momentum strength
momentum_strength = strength_calc.momentum.calculate(
    rsi_value=65,
    macd_histogram=0.15,
    adx_value=30,
    direction='BUY'
)

# Calculate volume strength
volume_strength = strength_calc.volume.calculate(
    volume_ratio=2.5  # 2.5x average
)

# Update weights (from learning engine)
new_weights = SignalStrengthWeights(
    breakout_magnitude=0.35,  # Increased
    breakout_touches=0.35,    # Decreased
    breakout_age=0.30,
    momentum_rsi=0.30,
    momentum_macd=0.35,
    momentum_adx=0.35,
    volume_ratio=1.0
)

strength_calc.update_weights(new_weights)

# Get current weights
current_weights = strength_calc.get_weights()


# UPDATED MOMENTUM SERVICE IMPLEMENTATION
# ========================================

class MomentumService(BaseSignalService):
    """Updated momentum service with proper indicator handling."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        
        # Initialize indicator components
        self.indicator_config = IndicatorConfig(
            rsi_period=config.get('rsi_period', 14),
            macd_fast=config.get('macd_fast', 12),
            macd_slow=config.get('macd_slow', 26),
            macd_signal=config.get('macd_signal', 9),
            adx_period=config.get('adx_period', 14)
        )
        
        self.validator = IndicatorValidator(self.indicator_config)
        self.rsi_calc = RSICalculator(self.indicator_config)
        self.macd_calc = MACDCalculator(self.indicator_config)
        self.adx_calc = ADXCalculator(self.indicator_config)
        
        # Initialize strength calculator with configurable weights
        weights = SignalStrengthWeights.from_dict(
            config.get('strength_weights', {})
        )
        self.strength_calc = SignalStrengthCalculator(weights)
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect momentum signals with proper edge case handling."""
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch data
            data = self.repo.get_recent_prices(symbol, lookback=100)
            
            # Validate data sufficiency
            validation = self.validator.validate_all(len(data))
            
            if not all(validation.values()):
                self.logger.warning("Insufficient data for momentum", extra={
                    'symbol': symbol,
                    'validation': validation
                })
                return None
            
            # Calculate indicators safely
            rsi = self.rsi_calc.calculate(data)
            macd = self.macd_calc.calculate(data)
            adx = self.adx_calc.calculate(data)
            
            # Handle None results
            if rsi is None or macd is None or adx is None:
                self.logger.warning("Indicator calculation failed", extra={
                    'symbol': symbol,
                    'rsi': rsi is not None,
                    'macd': macd is not None,
                    'adx': adx is not None
                })
                return None
            
            current_price = data.iloc[-1]['close']
            
            # Check for BUY momentum
            if self._is_buy_momentum(rsi, macd, adx):
                strength = self.strength_calc.momentum.calculate(
                    rsi_value=rsi['value'],
                    macd_histogram=macd['histogram'],
                    adx_value=adx['value'],
                    direction='BUY'
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='BUY',
                    strength=strength,
                    reason=f"Bullish momentum: RSI={rsi['value']:.1f}, MACD={'positive' if macd['positive'] else 'negative'}",
                    metadata={
                        'rsi': rsi['value'],
                        'macd_histogram': macd['histogram'],
                        'adx': adx['value'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("momentum_detected")
                return signal
            
            # Check for SELL momentum
            elif self._is_sell_momentum(rsi, macd, adx):
                strength = self.strength_calc.momentum.calculate(
                    rsi_value=rsi['value'],
                    macd_histogram=macd['histogram'],
                    adx_value=adx['value'],
                    direction='SELL'
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='SELL',
                    strength=strength,
                    reason=f"Bearish momentum: RSI={rsi['value']:.1f}, MACD={'positive' if macd['positive'] else 'negative'}",
                    metadata={
                        'rsi': rsi['value'],
                        'macd_histogram': macd['histogram'],
                        'adx': adx['value'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("momentum_detected")
                return signal
            
            return None
            
        except Exception as e:
            self.logger.error("Momentum detection failed", extra={
                'symbol': symbol,
                'error': str(e)
            })
            self.metrics.increment("detection_errors")
            return None
    
    def _is_buy_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bullish momentum."""
        rsi_bullish = rsi['value'] > 50
        macd_bullish = macd['positive'] and macd['histogram'] > 0
        adx_strong = adx['strong_trend']
        
        return sum([rsi_bullish, macd_bullish, adx_strong]) >= 2
    
    def _is_sell_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bearish momentum."""
        rsi_bearish = rsi['value'] < 50
        macd_bearish = not macd['positive'] and macd['histogram'] < 0
        adx_strong = adx['strong_trend']
        
        return sum([rsi_bearish, macd_bearish, adx_strong]) >= 2
    
    def update_strength_weights(self, new_weights: SignalStrengthWeights):
        """Update strength calculation weights (called by learning engine)."""
        self.strength_calc.update_weights(new_weights)
        self.logger.info("Strength weights updated", extra={
            'weights': new_weights.to_dict()
        })


# UPDATED CONFIGURATION
# =====================

# config/signal_services.yaml

signal_services:
  momentum:
    rsi_period: 14
    rsi_min_candles: 14
    
    macd_fast: 12
    macd_slow: 26
    macd_signal: 9
    macd_min_candles: 26
    
    adx_period: 14
    adx_min_candles: 14
    
    # Configurable weights (can be updated by learning engine)
    strength_weights:
      momentum:
        rsi: 0.33
        macd: 0.33
        adx: 0.34
  
  breakout:
    min_touches: 2
    base_tolerance: 0.01  # Will be made adaptive
    
    strength_weights:
      breakout:
        magnitude: 0.30
        touches: 0.40
        age: 0.30
  
  volume_anomaly:
    spike_threshold: 2.0
    lookback_candles: 20
    
    strength_weights:
      volume:
        ratio: 1.0


# TESTING
# =======

def test_indicator_validation():
    """Test indicator validation."""
    config = IndicatorConfig()
    validator = IndicatorValidator(config)
    
    # Insufficient data
    validation = validator.validate_all(10)
    assert validation['rsi'] == False
    assert validation['macd'] == False
    
    # Sufficient data
    validation = validator.validate_all(30)
    assert validation['rsi'] == True
    assert validation['macd'] == True


def test_adaptive_tolerance():
    """Test adaptive clustering tolerance."""
    tolerance_calc = AdaptiveClusteringTolerance()
    
    # Penny stock, low volatility
    tol1 = tolerance_calc.calculate(price=2.0, volatility_pct=1.0)
    
    # Large cap, high volatility
    tol2 = tolerance_calc.calculate(price=150.0, volatility_pct=6.0)
    
    # Penny stock should have higher tolerance
    assert tol1 > tol2


def test_configurable_weights():
    """Test configurable signal strength weights."""
    weights = SignalStrengthWeights(
        breakout_magnitude=0.30,
        breakout_touches=0.40,
        breakout_age=0.30,
        momentum_rsi=0.33,
        momentum_macd=0.33,
        momentum_adx=0.34
    )
    
    assert weights.validate() == True
    
    # Invalid weights
    invalid_weights = SignalStrengthWeights(
        breakout_magnitude=0.50,
        breakout_touches=0.50,
        breakout_age=0.50
    )
    
    assert invalid_weights.validate() == False


# SUMMARY
# =======

print("""
SPRINT 4 UPDATES COMPLETED:

✓ Issue 1: Technical Indicator Edge Cases
  - IndicatorValidator for data sufficiency checks
  - Safe calculators that return None on insufficient data
  - Minimum candle requirements enforced
  - Graceful handling of edge cases

✓ Issue 2: Adaptive Clustering Tolerance
  - AdaptiveClusteringTolerance class
  - Adjusts based on price level and volatility
  - Penny stocks: higher tolerance
  - Large caps: lower tolerance
  - Volatile stocks: higher tolerance

✓ Issue 3: Configurable Signal Strength Weights
  - SignalStrengthWeights dataclass
  - Validation of weight sums
  - Configurable calculators
  - Integration with learning engine
  - Runtime weight updates

All issues resolved. Ready for implementation.
""")
