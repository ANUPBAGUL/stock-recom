# 🎯 Core Signal Services - Technical Specification

## 📋 Overview

Core Signal Services detect specific trading patterns in price data. Three independent services work in parallel:
1. **Breakout Service** - Detects resistance/support breaks
2. **Momentum Service** - Detects trend continuation
3. **Volume Anomaly Service** - Detects unusual volume spikes

Each service generates signals with strength scores (0.0-1.0) that feed into the confidence engine.

**Service Type:** Independent pattern detection modules  
**Database Tables Owned:** `signals` (shared, tagged by service)  
**Database Tables Read:** `filtered_moves`, `prices_raw`

---

## 🏗️ Architecture

### **File Structure**

```
services/
├── base_signal_service.py      # Base class for all signal services
├── breakout/
│   ├── __init__.py
│   ├── service.py              # BreakoutService
│   ├── repository.py           # SignalRepository
│   ├── models.py               # Pydantic models
│   ├── config.py               # Configuration
│   ├── detectors/
│   │   ├── resistance.py       # Resistance detection
│   │   └── support.py          # Support detection
│   └── tests/
├── momentum/
│   ├── __init__.py
│   ├── service.py              # MomentumService
│   ├── repository.py
│   ├── models.py
│   ├── config.py
│   ├── indicators/
│   │   ├── rsi.py              # RSI indicator
│   │   ├── macd.py             # MACD indicator
│   │   └── adx.py              # ADX indicator
│   └── tests/
└── volume_anomaly/
    ├── __init__.py
    ├── service.py              # VolumeAnomalyService
    ├── repository.py
    ├── models.py
    ├── config.py
    ├── detectors/
    │   ├── volume_spike.py     # Volume spike detection
    │   └── accumulation.py     # Accumulation/distribution
    └── tests/
```

---

## 🔧 Base Signal Service

```python
from abc import ABC, abstractmethod
from datetime import datetime
from services.base_service import BaseService

class BaseSignalService(BaseService):
    """Base class for all signal detection services"""
    
    def __init__(self, config: dict, db: Database):
        super().__init__(config, db)
        self.signal_type = self.__class__.__name__
    
    @abstractmethod
    def detect(
        self, 
        symbol: str, 
        timeframe: str = '5m'
    ) -> Signal | None:
        """
        Detect signal for symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            timeframe: Candle timeframe ('5m', '15m', '1h', '1d')
        
        Returns:
            Signal object or None if no signal detected
        """
        pass
    
    def _normalize_strength(self, value: float) -> float:
        """Normalize strength to 0.0-1.0 range"""
        return max(0.0, min(1.0, value))
    
    def _create_signal(
        self,
        symbol: str,
        direction: str,  # 'BUY', 'SELL'
        strength: float,
        reason: str,
        metadata: dict = None
    ) -> Signal:
        """Create signal object"""
        return Signal(
            symbol=symbol,
            signal_type=self.signal_type,
            direction=direction,
            strength=self._normalize_strength(strength),
            reason=reason,
            metadata=metadata or {},
            detected_at=datetime.utcnow()
        )
```

---

## 📊 Signal Data Model

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class SignalDirection(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

class Signal(BaseModel):
    """Trading signal"""
    id: int | None = None
    symbol: str
    signal_type: str  # 'breakout', 'momentum', 'volume_anomaly'
    direction: SignalDirection
    strength: float = Field(ge=0.0, le=1.0)
    reason: str  # Human-readable explanation
    metadata: dict = {}  # Additional data (e.g., resistance_level, rsi_value)
    detected_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
```

---

## 🔴 Breakout Service

### **Purpose**
Detects when price breaks through resistance or support levels.

### **Implementation**

```python
class BreakoutService(BaseSignalService):
    """
    Detects resistance/support breakouts.
    
    Public Interface:
        - detect(symbol, timeframe) -> Signal | None
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: BreakoutConfig, db: Database):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        self.resistance_detector = ResistanceDetector(config)
        self.support_detector = SupportDetector(config)
    
    def detect(
        self, 
        symbol: str, 
        timeframe: str = '5m'
    ) -> Signal | None:
        """
        Detect breakout signals.
        
        Algorithm:
        1. Get recent price data
        2. Calculate resistance/support levels
        3. Check if price broke through
        4. Calculate break magnitude
        5. Return signal with strength
        """
        try:
            self.metrics.increment("detect_attempts")
            
            # 1. Fetch data
            data = self.repo.get_recent_prices(symbol, lookback=100)
            if len(data) < 50:
                self.logger.warning("Insufficient data", extra={"symbol": symbol})
                return None
            
            # 2. Calculate levels
            resistance = self.resistance_detector.calculate(data)
            support = self.support_detector.calculate(data)
            
            current_price = data.iloc[-1]['close']
            
            # 3. Check for breakout
            if current_price > resistance['level']:
                # Resistance breakout (BUY signal)
                break_magnitude = (current_price - resistance['level']) / resistance['level']
                strength = self._calculate_strength(
                    break_magnitude,
                    resistance['touches'],
                    resistance['age_candles']
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='BUY',
                    strength=strength,
                    reason=f"Broke above resistance at {resistance['level']:.2f}",
                    metadata={
                        'resistance_level': resistance['level'],
                        'break_magnitude': break_magnitude,
                        'touches': resistance['touches'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("breakout_detected")
                self.logger.info("Breakout detected", extra={
                    "symbol": symbol,
                    "type": "resistance",
                    "strength": strength
                })
                
                return signal
            
            elif current_price < support['level']:
                # Support breakout (SELL signal)
                break_magnitude = (support['level'] - current_price) / support['level']
                strength = self._calculate_strength(
                    break_magnitude,
                    support['touches'],
                    support['age_candles']
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='SELL',
                    strength=strength,
                    reason=f"Broke below support at {support['level']:.2f}",
                    metadata={
                        'support_level': support['level'],
                        'break_magnitude': break_magnitude,
                        'touches': support['touches'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("breakout_detected")
                return signal
            
            return None
            
        except Exception as e:
            self.logger.error("Breakout detection failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_errors")
            return None
    
    def _calculate_strength(
        self,
        break_magnitude: float,
        touches: int,
        age_candles: int
    ) -> float:
        """
        Calculate signal strength (0.0-1.0).
        
        Factors:
        - Break magnitude (30%): Larger breaks = stronger
        - Number of touches (40%): More touches = stronger level
        - Level age (30%): Older levels = stronger
        """
        # Magnitude score (0-0.3)
        magnitude_score = min(break_magnitude * 10, 1.0) * 0.3
        
        # Touches score (0-0.4)
        # 2 touches = 0.2, 3 touches = 0.3, 4+ touches = 0.4
        touches_score = min(touches / 10, 1.0) * 0.4
        
        # Age score (0-0.3)
        # 10 candles = 0.1, 50 candles = 0.3
        age_score = min(age_candles / 150, 1.0) * 0.3
        
        total = magnitude_score + touches_score + age_score
        return self._normalize_strength(total)
```

### **Resistance Detection**

```python
class ResistanceDetector:
    """Detects resistance levels"""
    
    def __init__(self, config: dict):
        self.config = config
        self.lookback = config.get('lookback_candles', 100)
        self.min_touches = config.get('min_touches', 2)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate resistance level.
        
        Algorithm:
        1. Find local highs
        2. Cluster nearby highs
        3. Count touches
        4. Return strongest resistance
        """
        # Find local highs
        highs = self._find_local_highs(data)
        
        if len(highs) == 0:
            return {
                'level': data['high'].max(),
                'touches': 1,
                'age_candles': len(data)
            }
        
        # Cluster highs (within 1% of each other)
        clusters = self._cluster_levels(highs, tolerance=0.01)
        
        # Find strongest cluster
        strongest = max(clusters, key=lambda c: len(c['touches']))
        
        return {
            'level': strongest['level'],
            'touches': len(strongest['touches']),
            'age_candles': len(data) - strongest['touches'][-1]
        }
    
    def _find_local_highs(self, data: pd.DataFrame) -> list:
        """Find local high points"""
        highs = []
        
        for i in range(1, len(data) - 1):
            if (data.iloc[i]['high'] > data.iloc[i-1]['high'] and
                data.iloc[i]['high'] > data.iloc[i+1]['high']):
                highs.append({
                    'price': data.iloc[i]['high'],
                    'index': i
                })
        
        return highs
    
    def _cluster_levels(self, highs: list, tolerance: float) -> list:
        """Cluster nearby highs"""
        if not highs:
            return []
        
        clusters = []
        sorted_highs = sorted(highs, key=lambda h: h['price'])
        
        current_cluster = [sorted_highs[0]]
        
        for high in sorted_highs[1:]:
            if abs(high['price'] - current_cluster[0]['price']) / current_cluster[0]['price'] <= tolerance:
                current_cluster.append(high)
            else:
                if len(current_cluster) >= self.min_touches:
                    clusters.append({
                        'level': sum(h['price'] for h in current_cluster) / len(current_cluster),
                        'touches': [h['index'] for h in current_cluster]
                    })
                current_cluster = [high]
        
        if len(current_cluster) >= self.min_touches:
            clusters.append({
                'level': sum(h['price'] for h in current_cluster) / len(current_cluster),
                'touches': [h['index'] for h in current_cluster]
            })
        
        return clusters
```

---

## 🟢 Momentum Service

### **Purpose**
Detects trend continuation signals using momentum indicators.

### **Implementation**

```python
class MomentumService(BaseSignalService):
    """
    Detects momentum signals.
    
    Uses multiple indicators:
    - RSI (Relative Strength Index)
    - MACD (Moving Average Convergence Divergence)
    - ADX (Average Directional Index)
    """
    
    def __init__(self, config: MomentumConfig, db: Database):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        self.rsi_calculator = RSICalculator(config)
        self.macd_calculator = MACDCalculator(config)
        self.adx_calculator = ADXCalculator(config)
    
    def detect(
        self, 
        symbol: str, 
        timeframe: str = '5m'
    ) -> Signal | None:
        """
        Detect momentum signals.
        
        Algorithm:
        1. Calculate RSI, MACD, ADX
        2. Check for momentum confirmation
        3. Calculate combined strength
        4. Return signal
        """
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch data
            data = self.repo.get_recent_prices(symbol, lookback=100)
            if len(data) < 50:
                return None
            
            # Calculate indicators
            rsi = self.rsi_calculator.calculate(data)
            macd = self.macd_calculator.calculate(data)
            adx = self.adx_calculator.calculate(data)
            
            current_price = data.iloc[-1]['close']
            
            # Check for BUY momentum
            if self._is_buy_momentum(rsi, macd, adx):
                strength = self._calculate_momentum_strength(rsi, macd, adx, 'BUY')
                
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
                strength = self._calculate_momentum_strength(rsi, macd, adx, 'SELL')
                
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
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_errors")
            return None
    
    def _is_buy_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bullish momentum"""
        # RSI > 50 (uptrend)
        rsi_bullish = rsi['value'] > 50
        
        # MACD positive and histogram increasing
        macd_bullish = macd['positive'] and macd['histogram'] > 0
        
        # ADX > 25 (strong trend)
        adx_strong = adx['value'] > 25
        
        # Need at least 2 of 3 indicators
        return sum([rsi_bullish, macd_bullish, adx_strong]) >= 2
    
    def _is_sell_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bearish momentum"""
        rsi_bearish = rsi['value'] < 50
        macd_bearish = not macd['positive'] and macd['histogram'] < 0
        adx_strong = adx['value'] > 25
        
        return sum([rsi_bearish, macd_bearish, adx_strong]) >= 2
    
    def _calculate_momentum_strength(
        self,
        rsi: dict,
        macd: dict,
        adx: dict,
        direction: str
    ) -> float:
        """Calculate momentum strength"""
        scores = []
        
        # RSI score (0-0.33)
        if direction == 'BUY':
            rsi_score = (rsi['value'] - 50) / 50 * 0.33  # 50-100 -> 0-0.33
        else:
            rsi_score = (50 - rsi['value']) / 50 * 0.33  # 0-50 -> 0-0.33
        scores.append(max(0, rsi_score))
        
        # MACD score (0-0.33)
        macd_score = min(abs(macd['histogram']) / 0.5, 1.0) * 0.33
        scores.append(macd_score)
        
        # ADX score (0-0.34)
        adx_score = min(adx['value'] / 50, 1.0) * 0.34
        scores.append(adx_score)
        
        return self._normalize_strength(sum(scores))
```

### **RSI Indicator**

```python
class RSICalculator:
    """Calculates Relative Strength Index"""
    
    def __init__(self, config: dict):
        self.period = config.get('rsi_period', 14)
    
    def calculate(self, data: pd.DataFrame) -> dict:
        """
        Calculate RSI.
        
        Formula:
        RSI = 100 - (100 / (1 + RS))
        RS = Average Gain / Average Loss
        """
        # Calculate price changes
        delta = data['close'].diff()
        
        # Separate gains and losses
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)
        
        # Calculate averages
        avg_gain = gains.rolling(window=self.period).mean()
        avg_loss = losses.rolling(window=self.period).mean()
        
        # Calculate RS and RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        return {
            'value': current_rsi,
            'overbought': current_rsi > 70,
            'oversold': current_rsi < 30
        }
```

---

## 🔵 Volume Anomaly Service

### **Purpose**
Detects unusual volume spikes indicating potential moves.

### **Implementation**

```python
class VolumeAnomalyService(BaseSignalService):
    """
    Detects volume anomalies.
    
    Signals unusual volume that may precede price moves.
    """
    
    def __init__(self, config: VolumeAnomalyConfig, db: Database):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        self.spike_detector = VolumeSpikeDetector(config)
    
    def detect(
        self, 
        symbol: str, 
        timeframe: str = '5m'
    ) -> Signal | None:
        """
        Detect volume anomalies.
        
        Algorithm:
        1. Calculate volume statistics
        2. Detect spikes
        3. Correlate with price direction
        4. Return signal
        """
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch data
            data = self.repo.get_recent_prices(symbol, lookback=100)
            if len(data) < 50:
                return None
            
            # Detect spike
            spike = self.spike_detector.detect(data)
            
            if spike is None:
                return None
            
            # Determine direction based on price movement
            current_price = data.iloc[-1]['close']
            prev_price = data.iloc[-2]['close']
            
            if current_price > prev_price:
                direction = 'BUY'
                reason = f"Volume spike ({spike['ratio']:.1f}x) with price increase"
            else:
                direction = 'SELL'
                reason = f"Volume spike ({spike['ratio']:.1f}x) with price decrease"
            
            # Calculate strength
            strength = self._calculate_volume_strength(spike)
            
            signal = self._create_signal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                reason=reason,
                metadata={
                    'volume': spike['volume'],
                    'volume_avg': spike['volume_avg'],
                    'volume_ratio': spike['volume_ratio'],
                    'current_price': current_price
                }
            )
            
            self.metrics.increment("volume_anomaly_detected")
            return signal
            
        except Exception as e:
            self.logger.error("Volume detection failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_errors")
            return None
    
    def _calculate_volume_strength(self, spike: dict) -> float:
        """Calculate volume anomaly strength"""
        # Normalize volume ratio (2x = 0.5, 5x = 1.0)
        ratio_score = min((spike['volume_ratio'] - 1) / 4, 1.0)
        return self._normalize_strength(ratio_score)
```

### **Volume Spike Detection**

```python
class VolumeSpikeDetector:
    """Detects volume spikes"""
    
    def __init__(self, config: dict):
        self.lookback = config.get('lookback_candles', 20)
        self.spike_threshold = config.get('spike_threshold', 2.0)
    
    def detect(self, data: pd.DataFrame) -> dict | None:
        """
        Detect volume spike.
        
        Returns:
            Spike info or None if no spike detected
        """
        current_volume = data.iloc[-1]['volume']
        avg_volume = data.iloc[-self.lookback:-1]['volume'].mean()
        
        ratio = current_volume / avg_volume
        
        if ratio >= self.spike_threshold:
            return {
                'volume': current_volume,
                'volume_avg': avg_volume,
                'volume_ratio': ratio
            }
        
        return None
```

---

## ⚙️ Configuration

```yaml
# config/signal_services.yaml

breakout:
  lookback_candles: 100
  min_touches: 2
  level_tolerance: 0.01  # 1% clustering
  
  strength_weights:
    magnitude: 0.30
    touches: 0.40
    age: 0.30

momentum:
  rsi_period: 14
  rsi_overbought: 70
  rsi_oversold: 30
  
  macd_fast: 12
  macd_slow: 26
  macd_signal: 9
  
  adx_period: 14
  adx_strong_threshold: 25
  
  strength_weights:
    rsi: 0.33
    macd: 0.33
    adx: 0.34

volume_anomaly:
  lookback_candles: 20
  spike_threshold: 2.0  # 2x average volume
  
  strength_weights:
    ratio: 1.0

# Shared signal configuration
signals:
  min_strength: 0.3  # Minimum strength to store signal
  max_signals_per_symbol: 10  # Keep last 10 signals
  signal_ttl_hours: 24  # Expire signals after 24 hours
```

---

## 🧪 Testing

```python
def test_breakout_detection():
    """Test breakout signal detection"""
    service = BreakoutService(config, mock_db)
    
    # Create test data with resistance break
    data = create_test_data_with_resistance_break()
    mock_db.insert_prices(data)
    
    signal = service.detect('AAPL')
    
    assert signal is not None
    assert signal.direction == 'BUY'
    assert signal.strength > 0.5

def test_momentum_detection():
    """Test momentum signal detection"""
    service = MomentumService(config, mock_db)
    
    # Create bullish momentum data
    data = create_bullish_momentum_data()
    mock_db.insert_prices(data)
    
    signal = service.detect('AAPL')
    
    assert signal is not None
    assert signal.direction == 'BUY'

def test_volume_anomaly_detection():
    """Test volume anomaly detection"""
    service = VolumeAnomalyService(config, mock_db)
    
    # Create data with volume spike
    data = create_data_with_volume_spike()
    mock_db.insert_prices(data)
    
    signal = service.detect('AAPL')
    
    assert signal is not None
    assert signal.strength > 0.3
```

---

## ✅ Success Criteria

- [ ] Each service detects signals independently
- [ ] Strength scores in valid range (0.0-1.0)
- [ ] Signals stored with correct metadata
- [ ] Services can be tested in isolation
- [ ] Metrics tracked per signal type
- [ ] All tests passing
- [ ] No Ruff warnings
- [ ] Comprehensive logging

---

This specification provides production-ready signal detection services.
