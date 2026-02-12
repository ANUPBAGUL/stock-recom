# 🎯 Immediate Action Plan - Sprint 4 Completion

**Priority:** CRITICAL  
**Timeline:** This Week  
**Owner:** Development Team

---

## Issue 1: Complete Market Regime Service

### Current State
- ❌ Service not implemented
- ❌ Regime classification missing
- ❌ Multiplier calculation missing

### Implementation Steps

**Step 1: Create Service Structure**
```python
# services/market_regime/service.py
from services.base_service import BaseService
from common.indicators import ADXCalculator, ATRCalculator, IndicatorConfig

class MarketRegimeService(BaseService):
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = MarketRegimeRepository(db)
        self.config_obj = IndicatorConfig()
        self.adx_calc = ADXCalculator(self.config_obj)
        self.atr_calc = ATRCalculator(self.config_obj)
    
    def get_regime(self, symbol: str) -> MarketRegime:
        """Get current market regime for symbol."""
        try:
            # Check cache first
            cached = self.repo.get_cached_regime(symbol)
            if cached and not self._is_stale(cached):
                return cached
            
            # Calculate fresh regime
            prices = self.repo.get_recent_prices(symbol, lookback=100)
            if len(prices) < 50:
                return None
            
            data = self._prices_to_dataframe(prices)
            
            # Calculate indicators
            trend = self._calculate_trend(data)
            volatility = self._calculate_volatility(data)
            strength = self._calculate_strength(data)
            
            # Classify regime
            regime = self._classify_regime(trend, volatility, strength)
            
            # Calculate multiplier
            multiplier = self._calculate_multiplier(regime, trend, volatility)
            
            # Cache result
            regime_obj = MarketRegime(
                symbol=symbol,
                regime=regime,
                trend_strength=trend,
                volatility_percentile=volatility,
                adx_value=strength,
                multiplier=multiplier,
                timestamp=datetime.utcnow()
            )
            self.repo.cache_regime(regime_obj)
            
            return regime_obj
            
        except Exception as e:
            self.logger.error("Regime calculation failed", extra={"symbol": symbol, "error": str(e)})
            return None
    
    def _calculate_trend(self, data: pd.DataFrame) -> float:
        """Calculate trend strength (0-1)."""
        sma_short = data['close'].rolling(window=20).mean()
        sma_long = data['close'].rolling(window=50).mean()
        
        current_short = sma_short.iloc[-1]
        current_long = sma_long.iloc[-1]
        
        if current_short > current_long:
            return 1.0  # Uptrend
        elif current_short < current_long:
            return -1.0  # Downtrend
        else:
            return 0.0  # Sideways
    
    def _calculate_volatility(self, data: pd.DataFrame) -> float:
        """Calculate volatility percentile (0-100)."""
        returns = data['close'].pct_change()
        current_vol = returns.std()
        
        # Calculate percentile
        vol_history = returns.rolling(window=100).std()
        percentile = (vol_history < current_vol).sum() / len(vol_history) * 100
        
        return percentile
    
    def _calculate_strength(self, data: pd.DataFrame) -> float:
        """Calculate trend strength using ADX."""
        adx = self.adx_calc.calculate(data)
        if adx is None:
            return 0.0
        return adx['value']
    
    def _classify_regime(self, trend: float, volatility: float, strength: float) -> str:
        """Classify market regime."""
        if trend > 0.5 and strength > 25:
            return "BULLISH"
        elif trend < -0.5 and strength > 25:
            return "BEARISH"
        else:
            return "SIDEWAYS"
    
    def _calculate_multiplier(self, regime: str, trend: float, volatility: float) -> float:
        """Calculate confidence multiplier (0.5 to 1.5)."""
        base = 1.0
        
        # Adjust for regime alignment
        if regime == "BULLISH":
            base = 1.2
        elif regime == "BEARISH":
            base = 1.2
        else:
            base = 0.8
        
        # Adjust for volatility
        if volatility > 75:  # High volatility
            base *= 0.8
        elif volatility < 25:  # Low volatility
            base *= 1.1
        
        # Clamp to range
        return max(0.5, min(1.5, base))
    
    def health_check(self) -> bool:
        try:
            return self.repo.health_check()
        except:
            return False
```

**Step 2: Create Repository**
```python
# services/market_regime/repository.py
from common.repository import BaseRepository

class MarketRegimeRepository(BaseRepository):
    def get_recent_prices(self, symbol: str, lookback: int = 100):
        """Get recent prices for regime calculation."""
        # Query from prices_raw table
        pass
    
    def get_cached_regime(self, symbol: str):
        """Get cached regime if available."""
        # Query from market_regime table with timestamp check
        pass
    
    def cache_regime(self, regime: MarketRegime):
        """Cache regime calculation."""
        # Insert into market_regime table
        pass
```

**Step 3: Create Models**
```python
# services/market_regime/models.py
from pydantic import BaseModel
from datetime import datetime

class MarketRegime(BaseModel):
    symbol: str
    regime: str  # BULLISH, BEARISH, SIDEWAYS
    trend_strength: float  # -1 to 1
    volatility_percentile: float  # 0 to 100
    adx_value: float  # 0 to 100
    multiplier: float  # 0.5 to 1.5
    timestamp: datetime
```

### Acceptance Criteria
- ✅ Service calculates regime correctly
- ✅ Multiplier ranges 0.5-1.5
- ✅ Caching works (5 minute TTL)
- ✅ Tests pass (>80% coverage)
- ✅ No linting warnings

---

## Issue 2: Complete Confidence Engine

### Current State
- ⚠️ Partial implementation
- ❌ Signal weighting incomplete
- ❌ Regime multiplier not applied
- ❌ Decision logic incomplete

### Implementation Steps

**Step 1: Create Service**
```python
# services/confidence_engine/service.py
from services.base_service import BaseService
from common.signal_strength import SignalStrengthWeights

class ConfidenceEngine(BaseService):
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = PredictionRepository(db)
        
        # Load weights from config
        self.weights = SignalStrengthWeights(
            breakout=config.get('weights', {}).get('breakout', 0.40),
            momentum=config.get('weights', {}).get('momentum', 0.35),
            volume_anomaly=config.get('weights', {}).get('volume_anomaly', 0.25)
        )
        
        self.buy_threshold = config.get('buy_threshold', 0.65)
        self.sell_threshold = config.get('sell_threshold', 0.35)
    
    def calculate_confidence(self, signals: list[Signal], regime: MarketRegime) -> Prediction:
        """Calculate confidence and make prediction."""
        try:
            self.metrics.increment("confidence_calculations")
            
            # Validate inputs
            if not signals or regime is None:
                self.logger.warning("Missing signals or regime")
                return None
            
            # Weight signals
            weighted_confidence = self._weight_signals(signals)
            
            # Apply regime multiplier
            final_confidence = weighted_confidence * regime.multiplier
            
            # Make decision
            action = self._make_decision(final_confidence, signals)
            
            # Create prediction
            prediction = Prediction(
                symbol=signals[0].symbol,
                action=action,
                confidence=final_confidence,
                signal_breakdown={
                    'breakout': self._get_signal_contribution(signals, 'breakout'),
                    'momentum': self._get_signal_contribution(signals, 'momentum'),
                    'volume': self._get_signal_contribution(signals, 'volume_anomaly')
                },
                regime=regime.regime,
                regime_multiplier=regime.multiplier,
                timestamp=datetime.utcnow()
            )
            
            # Store prediction
            self.repo.save_prediction(prediction)
            
            self.metrics.increment("confidence_success")
            return prediction
            
        except Exception as e:
            self.logger.error("Confidence calculation failed", extra={"error": str(e)})
            self.metrics.increment("confidence_errors")
            return None
    
    def _weight_signals(self, signals: list[Signal]) -> float:
        """Weight signals according to configuration."""
        total_weight = 0.0
        total_strength = 0.0
        
        for signal in signals:
            if signal.signal_type == 'breakout':
                weight = self.weights.breakout
            elif signal.signal_type == 'momentum':
                weight = self.weights.momentum
            elif signal.signal_type == 'volume_anomaly':
                weight = self.weights.volume_anomaly
            else:
                weight = 0.0
            
            total_weight += weight
            total_strength += signal.strength * weight
        
        if total_weight == 0:
            return 0.0
        
        return total_strength / total_weight
    
    def _make_decision(self, confidence: float, signals: list[Signal]) -> str:
        """Make BUY/SELL/HOLD decision."""
        if confidence > self.buy_threshold:
            # Check signal direction
            buy_signals = sum(1 for s in signals if s.direction == 'BUY')
            sell_signals = sum(1 for s in signals if s.direction == 'SELL')
            
            if buy_signals > sell_signals:
                return "BUY"
            else:
                return "SELL"
        elif confidence < self.sell_threshold:
            return "HOLD"
        else:
            return "HOLD"
    
    def _get_signal_contribution(self, signals: list[Signal], signal_type: str) -> dict:
        """Get contribution of specific signal type."""
        for signal in signals:
            if signal.signal_type == signal_type:
                if signal_type == 'breakout':
                    weight = self.weights.breakout
                elif signal_type == 'momentum':
                    weight = self.weights.momentum
                else:
                    weight = self.weights.volume_anomaly
                
                return {
                    'strength': signal.strength,
                    'weight': weight,
                    'contribution': signal.strength * weight,
                    'direction': signal.direction
                }
        
        return {'strength': 0, 'weight': 0, 'contribution': 0}
    
    def health_check(self) -> bool:
        try:
            return self.repo.health_check()
        except:
            return False
```

**Step 2: Create Models**
```python
# services/confidence_engine/models.py
from pydantic import BaseModel, Field
from datetime import datetime

class Prediction(BaseModel):
    symbol: str
    action: str = Field(..., pattern=r'^(BUY|SELL|HOLD)$')
    confidence: float = Field(..., ge=0.0, le=1.0)
    signal_breakdown: dict
    regime: str
    regime_multiplier: float
    timestamp: datetime
```

### Acceptance Criteria
- ✅ Weights sum to 1.0
- ✅ Confidence ranges 0-1
- ✅ Decision logic correct
- ✅ Regime multiplier applied
- ✅ Tests pass (>80% coverage)

---

## Issue 3: Add End-to-End Tests

### Implementation Steps

**Step 1: Create E2E Test**
```python
# tests/e2e/test_prediction_pipeline.py
import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock

def test_full_prediction_pipeline(test_db, test_config):
    """Test complete prediction pipeline."""
    # Setup
    pipeline = PredictionPipeline(test_db, test_config)
    
    # Insert test data
    test_db.insert_prices('AAPL', generate_test_prices(100))
    
    # Execute
    prediction = pipeline.generate_prediction('AAPL')
    
    # Verify prediction
    assert prediction is not None
    assert prediction.symbol == 'AAPL'
    assert prediction.action in ['BUY', 'SELL', 'HOLD']
    assert 0 <= prediction.confidence <= 1
    
    # Verify database state
    assert test_db.count_predictions() > 0
    assert test_db.count_signals() > 0
    
    # Verify signal breakdown
    assert 'breakout' in prediction.signal_breakdown
    assert 'momentum' in prediction.signal_breakdown
    assert 'volume' in prediction.signal_breakdown

def test_pipeline_with_insufficient_data(test_db, test_config):
    """Test pipeline with insufficient data."""
    pipeline = PredictionPipeline(test_db, test_config)
    
    # Insert minimal data
    test_db.insert_prices('AAPL', generate_test_prices(10))
    
    # Execute
    prediction = pipeline.generate_prediction('AAPL')
    
    # Should return None or HOLD
    assert prediction is None or prediction.action == 'HOLD'

def test_pipeline_error_handling(test_db, test_config):
    """Test pipeline error handling."""
    pipeline = PredictionPipeline(test_db, test_config)
    
    # Mock database failure
    test_db.get_prices = Mock(side_effect=Exception("DB Error"))
    
    # Execute
    prediction = pipeline.generate_prediction('AAPL')
    
    # Should handle gracefully
    assert prediction is None
```

### Acceptance Criteria
- ✅ E2E tests pass
- ✅ All services integrated
- ✅ Error handling tested
- ✅ Edge cases covered

---

## Issue 4: Add Integration Tests

### Implementation Steps

**Step 1: Create Integration Tests**
```python
# tests/integration/test_signal_services_integration.py
def test_breakout_and_momentum_together(test_db):
    """Test breakout and momentum services together."""
    # Setup
    breakout = BreakoutService(config, test_db)
    momentum = MomentumService(config, test_db)
    
    # Insert test data
    test_db.insert_prices('AAPL', generate_uptrend_prices(100))
    
    # Execute both services
    breakout_signal = breakout.detect('AAPL')
    momentum_signal = momentum.detect('AAPL')
    
    # Verify both can run
    assert breakout_signal is not None or momentum_signal is not None

def test_confidence_engine_with_all_signals(test_db):
    """Test confidence engine with all signal types."""
    # Setup
    confidence = ConfidenceEngine(config, test_db)
    regime = MarketRegime(regime='BULLISH', multiplier=1.2)
    
    signals = [
        Signal(symbol='AAPL', signal_type='breakout', direction='BUY', strength=0.8),
        Signal(symbol='AAPL', signal_type='momentum', direction='BUY', strength=0.7),
        Signal(symbol='AAPL', signal_type='volume_anomaly', direction='BUY', strength=0.6)
    ]
    
    # Execute
    prediction = confidence.calculate_confidence(signals, regime)
    
    # Verify
    assert prediction.action == 'BUY'
    assert prediction.confidence > 0.65
```

### Acceptance Criteria
- ✅ Integration tests pass
- ✅ Services work together
- ✅ Data flows correctly

---

## Timeline

| Task | Duration | Start | End |
|------|----------|-------|-----|
| Market Regime Service | 1 day | Today | Tomorrow |
| Confidence Engine | 1 day | Tomorrow | Day 3 |
| E2E Tests | 1 day | Day 3 | Day 4 |
| Integration Tests | 1 day | Day 4 | Day 5 |
| Bug Fixes | 1 day | Day 5 | Day 6 |
| Code Review | 1 day | Day 6 | Day 7 |

**Total: 1 Week**

---

## Success Criteria

- ✅ All services implemented
- ✅ All tests passing
- ✅ >80% code coverage
- ✅ Zero linting warnings
- ✅ Full pipeline working
- ✅ Documentation complete
