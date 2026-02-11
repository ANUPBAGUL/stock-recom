# 📊 Market Regime Detection Service - Technical Specification

## 📋 Overview

The Market Regime Detection Service classifies the overall market condition into three states:
- **BULLISH** - Uptrend with rising prices and strong momentum
- **BEARISH** - Downtrend with falling prices and weak momentum
- **SIDEWAYS** - Range-bound with no clear direction

This regime acts as a **multiplier** for signal confidence. Signals aligned with the regime get boosted; signals against the regime get reduced.

**Service Type:** Independent analysis module  
**Database Tables Owned:** `market_regime`  
**Database Tables Read:** `prices_raw`, `filtered_moves`  
**Update Frequency:** Daily (once per day)

---

## 🏗️ Architecture

### **File Structure**

```
services/market_regime/
├── __init__.py
├── service.py              # MarketRegimeService
├── repository.py           # RegimeRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── detectors/
│   ├── __init__.py
│   ├── trend_detector.py   # Trend detection (SMA)
│   ├── volatility.py       # Volatility calculation (ATR)
│   ├── strength.py         # Trend strength (ADX)
│   └── support_resistance.py  # Support/resistance levels
└── tests/
    ├── test_service.py
    ├── test_detectors.py
    └── test_integration.py
```

---

## 🔧 Core Components

### **Market Regime Data Model**

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class RegimeType(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"

class MarketRegime(BaseModel):
    """Market regime classification"""
    id: int | None = None
    symbol: str
    regime: RegimeType
    
    # Trend metrics
    trend_strength: float = Field(ge=0.0, le=1.0)  # 0-1
    trend_direction: float = Field(ge=-1.0, le=1.0)  # -1 to +1
    
    # Volatility metrics
    volatility: float = Field(ge=0.0)  # ATR or std dev
    volatility_percentile: float = Field(ge=0.0, le=100.0)  # 0-100
    
    # Support/Resistance
    support_level: float
    resistance_level: float
    
    # Confidence
    confidence: float = Field(ge=0.0, le=1.0)  # How confident in this regime
    
    # Metadata
    sma_short: float
    sma_long: float
    atr: float
    adx: float
    
    detected_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
```

---

## 🎯 Market Regime Detection Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class MarketRegimeService(BaseService):
    """
    Detects market regime (bullish, bearish, sideways).
    
    Public Interface:
        - detect_regime(symbol, timeframe) -> MarketRegime
        - get_current_regime(symbol) -> MarketRegime
        - get_regime_multiplier(regime, signal_direction) -> float
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: MarketRegimeConfig, db: Database):
        super().__init__(config, db)
        self.repo = RegimeRepository(db)
        
        # Initialize detectors
        self.trend_detector = TrendDetector(config)
        self.volatility_detector = VolatilityDetector(config)
        self.strength_detector = StrengthDetector(config)
        self.support_resistance_detector = SupportResistanceDetector(config)
    
    def detect_regime(
        self, 
        symbol: str, 
        timeframe: str = '1d'
    ) -> MarketRegime:
        """
        Detect market regime for symbol.
        
        Algorithm:
        1. Fetch price data (200+ candles)
        2. Calculate trend (SMA crossover)
        3. Calculate volatility (ATR)
        4. Calculate trend strength (ADX)
        5. Classify regime
        6. Calculate confidence
        7. Persist to database
        """
        try:
            self.metrics.increment("detect_attempts")
            
            # 1. Fetch data
            data = self.repo.get_historical_prices(symbol, lookback=200)
            if len(data) < 100:
                raise InsufficientDataError(f"Need 100+ candles, got {len(data)}")
            
            # 2. Calculate trend
            trend = self.trend_detector.calculate(data)
            
            # 3. Calculate volatility
            volatility = self.volatility_detector.calculate(data)
            
            # 4. Calculate trend strength
            strength = self.strength_detector.calculate(data)
            
            # 5. Get support/resistance
            support_resistance = self.support_resistance_detector.calculate(data)
            
            # 6. Classify regime
            regime_type = self._classify_regime(trend, strength, volatility)
            
            # 7. Calculate confidence
            confidence = self._calculate_confidence(
                trend, 
                strength, 
                volatility
            )
            
            # 8. Create regime object
            regime = MarketRegime(
                symbol=symbol,
                regime=regime_type,
                trend_strength=strength['adx_normalized'],
                trend_direction=trend['direction'],  # -1 to +1
                volatility=volatility['atr'],
                volatility_percentile=volatility['percentile'],
                support_level=support_resistance['support'],
                resistance_level=support_resistance['resistance'],
                confidence=confidence,
                sma_short=trend['sma_short'],
                sma_long=trend['sma_long'],
                atr=volatility['atr'],
                adx=strength['adx'],
                detected_at=datetime.utcnow()
            )
            
            # 9. Persist
            self.repo.insert_regime(regime)
            
            self.metrics.increment("regime_detected")
            self.logger.info("Regime detected", extra={
                "symbol": symbol,
                "regime": regime_type,
                "confidence": confidence,
                "trend_strength": strength['adx_normalized']
            })
            
            return regime
            
        except Exception as e:
            self.logger.error("Regime detection failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_errors")
            raise
    
    def get_current_regime(self, symbol: str) -> MarketRegime | None:
        """Get most recent regime for symbol"""
        return self.repo.get_latest_regime(symbol)
    
    def _classify_regime(
        self, 
        trend: dict, 
        strength: dict, 
        volatility: dict
    ) -> RegimeType:
        """
        Classify market regime.
        
        Logic:
        - BULLISH: SMA short > SMA long AND ADX > 25
        - BEARISH: SMA short < SMA long AND ADX > 25
        - SIDEWAYS: ADX < 25 (weak trend)
        """
        adx = strength['adx']
        sma_short = trend['sma_short']
        sma_long = trend['sma_long']
        
        # Check trend strength first
        if adx < 25:
            return RegimeType.SIDEWAYS
        
        # Classify by direction
        if sma_short > sma_long:
            return RegimeType.BULLISH
        else:
            return RegimeType.BEARISH
    
    def _calculate_confidence(
        self, 
        trend: dict, 
        strength: dict, 
        volatility: dict
    ) -> float:
        """
        Calculate confidence in regime classification (0.0-1.0).
        
        Factors:
        - ADX strength (40%): Higher ADX = more confident
        - SMA separation (30%): Larger gap = more confident
        - Volatility stability (30%): Lower volatility = more confident
        """
        scores = []
        
        # 1. ADX score (0-0.4)
        adx_normalized = min(strength['adx'] / 50, 1.0)  # Cap at 50
        adx_score = adx_normalized * 0.4
        scores.append(adx_score)
        
        # 2. SMA separation score (0-0.3)
        sma_gap = abs(trend['sma_short'] - trend['sma_long']) / trend['sma_long']
        sma_score = min(sma_gap * 10, 1.0) * 0.3
        scores.append(sma_score)
        
        # 3. Volatility stability score (0-0.3)
        # Lower volatility = more stable regime
        volatility_score = (1 - min(volatility['percentile'] / 100, 1.0)) * 0.3
        scores.append(volatility_score)
        
        return min(sum(scores), 1.0)
    
    def get_regime_multiplier(
        self, 
        regime: MarketRegime, 
        signal_direction: str
    ) -> float:
        """
        Get confidence multiplier based on regime alignment.
        
        Returns:
            Multiplier (0.5 to 1.5)
            - 1.5: Signal aligned with strong regime
            - 1.0: Signal neutral to regime
            - 0.5: Signal against regime
        """
        if regime.regime == RegimeType.SIDEWAYS:
            # In sideways market, reduce all signals
            return 0.8
        
        # Check alignment
        is_aligned = (
            (regime.regime == RegimeType.BULLISH and signal_direction == 'BUY') or
            (regime.regime == RegimeType.BEARISH and signal_direction == 'SELL')
        )
        
        if is_aligned:
            # Boost aligned signals based on regime strength
            return 1.0 + (regime.trend_strength * 0.5)  # 1.0 to 1.5
        else:
            # Reduce misaligned signals
            return 0.5 + (regime.trend_strength * 0.3)  # 0.5 to 0.8
```

---

## 📈 Trend Detection

```python
class TrendDetector:
    """Detects trend direction using moving averages"""
    
    def __init__(self, config: dict):
        self.sma_short = config.get('sma_short', 20)
        self.sma_long = config.get('sma_long', 50)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate trend metrics.
        
        Returns:
            - sma_short: Short-term SMA
            - sma_long: Long-term SMA
            - direction: -1 (down) to +1 (up)
            - crossover: True if recent crossover
        """
        # Calculate SMAs
        sma_short = data['close'].rolling(window=self.sma_short).mean()
        sma_long = data['close'].rolling(window=self.sma_long).mean()
        
        current_short = sma_short.iloc[-1]
        current_long = sma_long.iloc[-1]
        prev_short = sma_short.iloc[-2]
        prev_long = sma_long.iloc[-2]
        
        # Calculate direction (-1 to +1)
        gap = current_short - current_long
        max_gap = current_long * 0.1  # 10% of long SMA
        direction = max(-1.0, min(1.0, gap / max_gap))
        
        # Detect crossover
        crossover = (
            (prev_short <= prev_long and current_short > current_long) or
            (prev_short >= prev_long and current_short < current_long)
        )
        
        return {
            'sma_short': current_short,
            'sma_long': current_long,
            'direction': direction,
            'crossover': crossover
        }
```

---

## 📊 Volatility Detection

```python
class VolatilityDetector:
    """Calculates volatility metrics"""
    
    def __init__(self, config: dict):
        self.atr_period = config.get('atr_period', 14)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate volatility metrics.
        
        Returns:
            - atr: Average True Range
            - percentile: Volatility percentile (0-100)
            - is_high: True if volatility is high
        """
        # Calculate ATR
        atr = self._calculate_atr(data)
        
        # Calculate historical volatility percentile
        atr_history = self._calculate_atr_history(data, periods=100)
        percentile = self._calculate_percentile(atr, atr_history)
        
        return {
            'atr': atr,
            'percentile': percentile,
            'is_high': percentile > 75
        }
    
    def _calculate_atr(self, data: pd.DataFrame) -> float:
        """Calculate Average True Range"""
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(window=self.atr_period).mean().iloc[-1]
        
        return atr
    
    def _calculate_atr_history(
        self, 
        data: pd.DataFrame, 
        periods: int
    ) -> list:
        """Calculate ATR for last N periods"""
        atr_values = []
        
        for i in range(len(data) - periods, len(data)):
            subset = data.iloc[i-self.atr_period:i]
            atr = self._calculate_atr(subset)
            atr_values.append(atr)
        
        return atr_values
    
    def _calculate_percentile(self, value: float, history: list) -> float:
        """Calculate percentile rank"""
        if not history:
            return 50.0
        
        count = sum(1 for h in history if h < value)
        return (count / len(history)) * 100
```

---

## 💪 Trend Strength Detection

```python
class StrengthDetector:
    """Calculates trend strength using ADX"""
    
    def __init__(self, config: dict):
        self.adx_period = config.get('adx_period', 14)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate trend strength using ADX.
        
        ADX Values:
        - 0-25: Weak trend (sideways)
        - 25-50: Moderate trend
        - 50+: Strong trend
        
        Returns:
            - adx: ADX value (0-100)
            - adx_normalized: Normalized to 0-1
            - strength_level: 'weak', 'moderate', 'strong'
        """
        adx = self._calculate_adx(data)
        
        # Normalize to 0-1
        adx_normalized = min(adx / 50, 1.0)
        
        # Classify strength
        if adx < 25:
            strength_level = 'weak'
        elif adx < 50:
            strength_level = 'moderate'
        else:
            strength_level = 'strong'
        
        return {
            'adx': adx,
            'adx_normalized': adx_normalized,
            'strength_level': strength_level
        }
    
    def _calculate_adx(self, data: pd.DataFrame) -> float:
        """
        Calculate Average Directional Index.
        
        Measures trend strength regardless of direction.
        """
        # Calculate +DM and -DM
        high_diff = data['high'].diff()
        low_diff = -data['low'].diff()
        
        plus_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        minus_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        # Calculate True Range
        high_low = data['high'] - data['low']
        high_close = abs(data['high'] - data['close'].shift())
        low_close = abs(data['low'] - data['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        
        # Calculate +DI and -DI
        atr = tr.rolling(window=self.adx_period).mean()
        plus_di = 100 * (plus_dm.rolling(window=self.adx_period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=self.adx_period).mean() / atr)
        
        # Calculate DX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        
        # Calculate ADX
        adx = dx.rolling(window=self.adx_period).mean().iloc[-1]
        
        return adx
```

---

## 🎯 Support/Resistance Detection

```python
class SupportResistanceDetector:
    """Detects support and resistance levels"""
    
    def __init__(self, config: dict):
        self.lookback = config.get('lookback_candles', 100)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate support and resistance levels.
        
        Returns:
            - support: Support level
            - resistance: Resistance level
        """
        # Get recent data
        recent = data.iloc[-self.lookback:]
        
        # Support = lowest low
        support = recent['low'].min()
        
        # Resistance = highest high
        resistance = recent['high'].max()
        
        return {
            'support': support,
            'resistance': resistance,
            'range': resistance - support
        }
```

---

## ⚙️ Configuration

```yaml
# config/market_regime.yaml

trend:
  sma_short: 20      # Short-term SMA
  sma_long: 50       # Long-term SMA
  lookback: 200      # Candles for calculation

volatility:
  atr_period: 14     # ATR period
  high_threshold: 75 # Percentile for high volatility

strength:
  adx_period: 14     # ADX period
  weak_threshold: 25 # ADX < 25 = weak
  strong_threshold: 50  # ADX > 50 = strong

support_resistance:
  lookback_candles: 100

confidence:
  adx_weight: 0.40
  sma_weight: 0.30
  volatility_weight: 0.30

multipliers:
  aligned_strong: 1.5      # Signal aligned with strong regime
  aligned_moderate: 1.2    # Signal aligned with moderate regime
  neutral: 1.0             # Sideways market
  misaligned: 0.5          # Signal against regime

persistence:
  update_frequency: 'daily'  # Update once per day
  cache_ttl_hours: 24
```

---

## 🧪 Testing

```python
def test_bullish_regime_detection():
    """Test bullish regime detection"""
    service = MarketRegimeService(config, mock_db)
    
    # Create bullish data (uptrend)
    data = create_bullish_data()
    mock_db.insert_prices(data)
    
    regime = service.detect_regime('AAPL')
    
    assert regime.regime == RegimeType.BULLISH
    assert regime.trend_strength > 0.5
    assert regime.confidence > 0.6

def test_bearish_regime_detection():
    """Test bearish regime detection"""
    service = MarketRegimeService(config, mock_db)
    
    # Create bearish data (downtrend)
    data = create_bearish_data()
    mock_db.insert_prices(data)
    
    regime = service.detect_regime('AAPL')
    
    assert regime.regime == RegimeType.BEARISH
    assert regime.trend_strength > 0.5

def test_sideways_regime_detection():
    """Test sideways regime detection"""
    service = MarketRegimeService(config, mock_db)
    
    # Create sideways data (range-bound)
    data = create_sideways_data()
    mock_db.insert_prices(data)
    
    regime = service.detect_regime('AAPL')
    
    assert regime.regime == RegimeType.SIDEWAYS
    assert regime.trend_strength < 0.5

def test_regime_multiplier():
    """Test regime multiplier calculation"""
    service = MarketRegimeService(config, mock_db)
    
    # Bullish regime
    bullish_regime = MarketRegime(
        symbol='AAPL',
        regime=RegimeType.BULLISH,
        trend_strength=0.8,
        # ... other fields
    )
    
    # BUY signal aligned with bullish regime
    multiplier = service.get_regime_multiplier(bullish_regime, 'BUY')
    assert multiplier > 1.0  # Boosted
    
    # SELL signal against bullish regime
    multiplier = service.get_regime_multiplier(bullish_regime, 'SELL')
    assert multiplier < 1.0  # Reduced
```

---

## ✅ Success Criteria

- [ ] Correctly classifies bullish/bearish/sideways regimes
- [ ] Trend strength calculated accurately
- [ ] Volatility percentile in 0-100 range
- [ ] Confidence scores in 0-1 range
- [ ] Regime multipliers boost aligned signals
- [ ] Regime multipliers reduce misaligned signals
- [ ] Daily persistence working
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Trend detector (SMA)
- [ ] Volatility detector (ATR)
- [ ] Strength detector (ADX)
- [ ] Regime classification logic
- [ ] Repository implementation

**Phase 2: Advanced (Days 3-4)**
- [ ] Support/resistance detection
- [ ] Confidence calculation
- [ ] Regime multiplier logic
- [ ] Caching strategy

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Insights

1. **Regime is a Multiplier** - Not a signal itself, but modifies signal confidence
2. **Daily Update** - Regime changes slowly, update once per day
3. **Confidence Matters** - High confidence regime = stronger multiplier
4. **Sideways is Important** - Reduce all signals in sideways market
5. **Trend Strength** - ADX is the key metric for regime strength

---

This specification provides a production-ready market regime detection service.
