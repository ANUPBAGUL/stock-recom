# Critical Code Fixes Required

## Fix 1: Risk Management Metrics Bug

**File:** `services/risk_management_service.py`  
**Severity:** MEDIUM  
**Lines:** ~250-260

**Current (Broken):**
```python
def get_metrics(self) -> dict:
    return {
        'validations': self.metrics.requests._value.get() if hasattr(self.metrics.requests, '_value') else 0,
        'validations_approved': self.metrics.requests._value.get() if hasattr(self.metrics.requests, '_value') else 0,
        'validations_rejected': self.metrics.requests._value.get() if hasattr(self.metrics.requests, '_value') else 0,
        'validation_errors': self.metrics.requests._value.get() if hasattr(self.metrics.requests, '_value') else 0
    }
```

**Fixed:**
```python
def get_metrics(self) -> dict:
    return {
        'validations': self.metrics.get('validations', 0),
        'validations_approved': self.metrics.get('validations_approved', 0),
        'validations_rejected': self.metrics.get('validations_rejected', 0),
        'validation_errors': self.metrics.get('validation_errors', 0)
    }
```

---

## Fix 2: Daily Loss Tracking

**File:** `services/risk_management_service.py`  
**Severity:** HIGH  
**Lines:** ~180-185

**Current (Incomplete):**
```python
def _get_daily_loss(self) -> float:
    """Get current daily loss percentage."""
    # TODO: Implement daily loss tracking from trade log
    return 0.0
```

**Fixed:**
```python
def _get_daily_loss(self) -> float:
    """Get current daily loss percentage."""
    from models import TradeLog
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().date()
    trades = self.db.query(TradeLog).filter(
        TradeLog.date >= today,
        TradeLog.status == 'CLOSED'
    ).all()
    
    if not trades:
        return 0.0
    
    total_loss = sum(t.loss for t in trades if t.loss > 0)
    portfolio_value = self.risk_config.portfolio_value
    
    daily_loss_pct = (total_loss / portfolio_value) * 100
    return daily_loss_pct
```

---

## Fix 3: Database Repository Imports

**File:** `services/signal_repository.py`  
**Severity:** CRITICAL  
**Lines:** 1-10

**Current (Broken):**
```python
from models import Signal as SignalModel
from models import PriceRaw
from models import Prediction as PredictionModel
```

**Fixed:**
```python
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import desc
from common.repository import BaseRepository

# Import models - ensure models.py exists
try:
    from models import Signal as SignalModel
    from models import PriceRaw
    from models import Prediction as PredictionModel
except ImportError as e:
    raise ImportError(f"Models not found. Ensure models.py is created: {e}")
```

---

## Fix 4: Add Transaction Management

**File:** `services/signal_repository.py`  
**Severity:** HIGH  
**Lines:** 20-35

**Current (No rollback):**
```python
def save(self, signal_data: dict) -> SignalModel:
    signal = SignalModel(...)
    self.db.add(signal)
    self.db.commit()
    return signal
```

**Fixed:**
```python
def save(self, signal_data: dict) -> SignalModel:
    try:
        signal = SignalModel(
            symbol=signal_data['symbol'],
            signal_type=signal_data['signal_type'],
            direction=signal_data['direction'],
            strength=signal_data['strength'],
            reason=signal_data['reason'],
            metadata=signal_data.get('metadata', {}),
            detected_at=signal_data['detected_at'],
            created_at=datetime.utcnow()
        )
        self.db.add(signal)
        self.db.commit()
        return signal
    except SQLAlchemyError as e:
        self.db.rollback()
        self.logger.error("Save failed", extra={"error": str(e)})
        raise
```

---

## Fix 5: Indicator Validation Type Hints

**File:** `common/indicators.py`  
**Severity:** MEDIUM  
**Lines:** 50-80

**Current (Unclear return types):**
```python
def calculate(self, data: pd.DataFrame) -> Optional[dict]:
    if len(data) < self.config.rsi_min_candles:
        return None
    # ... calculation
    if pd.isna(current_rsi):
        return None
    return {...}
```

**Fixed:**
```python
def calculate(self, data: pd.DataFrame) -> dict | None:
    """Calculate RSI safely.
    
    Args:
        data: DataFrame with 'close' column
    
    Returns:
        dict with RSI value and metadata, or None if insufficient data
        
    Raises:
        ValueError: If data is invalid
    """
    if len(data) < self.config.rsi_min_candles:
        return None
    
    try:
        delta = data['close'].diff()
        gains = delta.where(delta > 0, 0)
        losses = -delta.where(delta < 0, 0)
        
        avg_gain = gains.rolling(window=self.config.rsi_period).mean()
        avg_loss = losses.rolling(window=self.config.rsi_period).mean()
        
        rs = avg_gain / avg_loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        
        current_rsi = rsi.iloc[-1]
        
        if pd.isna(current_rsi):
            return None
        
        return {
            'value': float(current_rsi),
            'overbought': current_rsi > 70,
            'oversold': current_rsi < 30,
            'valid': True
        }
    except Exception as e:
        self.logger.error("RSI calculation failed", extra={"error": str(e)})
        return None
```

---

## Fix 6: Momentum Service Error Handling

**File:** `services/momentum_service.py`  
**Severity:** MEDIUM  
**Lines:** 60-75

**Current (Unclear handling):**
```python
rsi = self.rsi_calc.calculate(data)
macd = self.macd_calc.calculate(data)
adx = self.adx_calc.calculate(data)

if rsi is None or macd is None or adx is None:
    self.logger.warning("Indicator calculation failed", extra={...})
    return None
```

**Fixed:**
```python
try:
    rsi = self.rsi_calc.calculate(data)
    if rsi is None:
        self.logger.warning("RSI calculation returned None", extra={
            "symbol": symbol,
            "data_length": len(data),
            "min_required": self.indicator_config.rsi_min_candles
        })
        return None
    
    macd = self.macd_calc.calculate(data)
    if macd is None:
        self.logger.warning("MACD calculation returned None", extra={
            "symbol": symbol,
            "data_length": len(data),
            "min_required": self.indicator_config.macd_min_candles
        })
        return None
    
    adx = self.adx_calc.calculate(data)
    if adx is None:
        self.logger.warning("ADX calculation returned None", extra={
            "symbol": symbol,
            "data_length": len(data),
            "min_required": self.indicator_config.adx_min_candles
        })
        return None
    
    # All indicators valid, proceed
    # ...
    
except Exception as e:
    self.logger.error("Momentum detection failed", extra={
        "symbol": symbol,
        "error": str(e),
        "traceback": traceback.format_exc()
    })
    self.metrics.increment("detection_errors")
    return None
```

---

## Fix 7: Breakout Service Tolerance Calculation

**File:** `services/breakout_service.py`  
**Severity:** MEDIUM  
**Lines:** 95-110

**Current (Incomplete):**
```python
tolerance = self.tolerance_calc.get_tolerance_for_symbol(data)
clusters = self._cluster_levels(highs, tolerance)
```

**Fixed:**
```python
try:
    tolerance = self.tolerance_calc.get_tolerance_for_symbol(data)
    
    if tolerance is None or tolerance <= 0:
        self.logger.warning("Invalid tolerance calculated", extra={
            "symbol": symbol,
            "tolerance": tolerance
        })
        tolerance = self.tolerance_calc.base_tolerance
    
    clusters = self._cluster_levels(highs, tolerance)
    
    if not clusters:
        self.logger.debug("No clusters found", extra={
            "symbol": symbol,
            "highs_count": len(highs),
            "tolerance": tolerance
        })
        return None
    
except Exception as e:
    self.logger.error("Tolerance calculation failed", extra={
        "symbol": symbol,
        "error": str(e)
    })
    return None
```

---

## Fix 8: Add Docstrings to All Public Methods

**File:** All service files  
**Severity:** MEDIUM  
**Impact:** Improves code clarity and IDE support

**Example - Breakout Service:**
```python
def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
    """Detect resistance/support breakout signals.
    
    Analyzes price data to identify breakouts from resistance or support levels.
    Uses adaptive clustering to group nearby price levels and calculates signal
    strength based on break magnitude, level touches, and level age.
    
    Args:
        symbol: Stock symbol (e.g., 'AAPL')
        timeframe: Candle timeframe ('5m', '15m', '1h', '1d'). Default: '5m'
    
    Returns:
        Signal object with BUY/SELL direction and strength (0-1), or None if:
        - Insufficient price data (< 50 candles)
        - No breakout detected
        - Error during calculation
    
    Raises:
        Exception: Logged but not raised; returns None instead
    
    Example:
        >>> service = BreakoutService(config, db)
        >>> signal = service.detect('AAPL', '5m')
        >>> if signal:
        ...     print(f"Signal: {signal.direction} at strength {signal.strength}")
    """
    # Implementation
```

---

## Fix 9: Configuration Validation

**File:** `services/risk_management_service.py`  
**Severity:** MEDIUM  
**Lines:** 10-20

**Current (No validation):**
```python
def __init__(self, config: dict, db):
    super().__init__(config, db)
    self.repo = SignalRepository(db)
    self.atr_calc = ATRCalculator(IndicatorConfig())
    
    try:
        self.risk_config = RiskConfig(**config)
    except Exception as e:
        self.logger.error("Invalid risk config", extra={"error": str(e)})
        raise
```

**Fixed:**
```python
def __init__(self, config: dict, db):
    super().__init__(config, db)
    self.repo = SignalRepository(db)
    self.atr_calc = ATRCalculator(IndicatorConfig())
    
    # Validate required config keys
    required_keys = [
        'min_confidence',
        'min_reward_to_risk',
        'max_daily_loss_pct',
        'atr_multiplier',
        'default_stop_loss_pct'
    ]
    
    missing_keys = [k for k in required_keys if k not in config]
    if missing_keys:
        raise ValueError(f"Missing required config keys: {missing_keys}")
    
    try:
        self.risk_config = RiskConfig(**config)
        self.logger.info("Risk config loaded", extra={
            "min_confidence": self.risk_config.min_confidence,
            "max_daily_loss_pct": self.risk_config.max_daily_loss_pct
        })
    except Exception as e:
        self.logger.error("Invalid risk config", extra={"error": str(e)})
        raise
```

---

## Fix 10: Add Logging to Critical Paths

**File:** All service files  
**Severity:** LOW  
**Impact:** Better debugging and monitoring

**Example - Confidence Engine:**
```python
def calculate_confidence(self, signals: list[Signal], regime) -> Prediction | None:
    try:
        self.metrics.increment("confidence_calculations")
        
        self.logger.debug("Calculating confidence", extra={
            "signal_count": len(signals),
            "regime": regime.regime if regime else None
        })
        
        if not signals or regime is None:
            self.logger.warning("Missing signals or regime", extra={
                "has_signals": bool(signals),
                "has_regime": regime is not None
            })
            return None
        
        # ... rest of logic
        
        self.logger.info("Prediction generated", extra={
            "symbol": prediction.symbol,
            "action": prediction.action,
            "confidence": prediction.confidence,
            "regime": regime.regime
        })
        
        return prediction
        
    except Exception as e:
        self.logger.error("Confidence calculation failed", extra={
            "error": str(e),
            "signal_count": len(signals) if signals else 0
        })
        self.metrics.increment("confidence_errors")
        return None
```

---

## Summary of Fixes

| Fix # | File | Severity | Type | Effort |
|-------|------|----------|------|--------|
| 1 | risk_management_service.py | MEDIUM | Bug | 15 min |
| 2 | risk_management_service.py | HIGH | Feature | 30 min |
| 3 | signal_repository.py | CRITICAL | Bug | 20 min |
| 4 | signal_repository.py | HIGH | Enhancement | 30 min |
| 5 | indicators.py | MEDIUM | Enhancement | 20 min |
| 6 | momentum_service.py | MEDIUM | Enhancement | 25 min |
| 7 | breakout_service.py | MEDIUM | Enhancement | 25 min |
| 8 | All services | MEDIUM | Documentation | 60 min |
| 9 | risk_management_service.py | MEDIUM | Enhancement | 20 min |
| 10 | All services | LOW | Enhancement | 30 min |

**Total Effort:** ~4.5 hours

---

## Implementation Order

1. **Fix 3 & 4** - Database integration (CRITICAL)
2. **Fix 1** - Metrics bug (MEDIUM)
3. **Fix 2** - Daily loss tracking (HIGH)
4. **Fix 5, 6, 7** - Error handling (MEDIUM)
5. **Fix 8, 9, 10** - Documentation & logging (LOW)

**Recommended:** Complete all fixes before moving to Phase 2
