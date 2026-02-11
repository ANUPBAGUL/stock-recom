# 🎯 Confidence/Decision Engine & Orchestrator - Technical Specification

## 📋 Overview

The Confidence Engine combines signals from all services into a single prediction with a confidence score. The Orchestrator coordinates all services to generate predictions in the correct sequence.

**Service Type:** Decision engine + orchestration layer  
**Database Tables Owned:** `predictions`  
**Database Tables Read:** All other tables  
**Update Frequency:** Real-time (every 5-15 minutes)

---

## 🏗️ Architecture

### **File Structure**

```
services/confidence_engine/
├── __init__.py
├── service.py              # ConfidenceEngine
├── repository.py           # PredictionRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── scorers/
│   ├── __init__.py
│   ├── signal_scorer.py    # Score individual signals
│   ├── ensemble_scorer.py  # Combine signals
│   └── decision_maker.py   # BUY/SELL/HOLD logic
└── tests/
    ├── test_service.py
    ├── test_scorers.py
    └── test_integration.py

orchestrator/
├── __init__.py
├── prediction_pipeline.py  # Main orchestrator
├── config.py
└── tests/
    ├── test_pipeline.py
    └── test_integration.py
```

---

## 📊 Prediction Data Model

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class PredictionAction(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class Prediction(BaseModel):
    """Trading prediction"""
    id: int | None = None
    symbol: str
    action: PredictionAction
    confidence: float = Field(ge=0.0, le=1.0)
    
    # Signal details
    breakout_signal: float | None = None  # 0-1
    momentum_signal: float | None = None  # 0-1
    volume_signal: float | None = None    # 0-1
    
    # Regime context
    regime: str | None = None  # 'bullish', 'bearish', 'sideways'
    regime_multiplier: float = 1.0
    
    # Reasoning
    reason: str
    signal_breakdown: dict = {}  # Detailed scoring
    
    # Metadata
    predicted_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        use_enum_values = True
```

---

## 🎯 Confidence Engine Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime

class ConfidenceEngine(BaseService):
    """
    Combines signals into predictions with confidence scores.
    
    Public Interface:
        - calculate_confidence(symbol) -> Prediction
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: ConfidenceConfig, db: Database):
        super().__init__(config, db)
        self.repo = PredictionRepository(db)
        
        # Initialize scorers
        self.signal_scorer = SignalScorer(config)
        self.ensemble_scorer = EnsembleScorer(config)
        self.decision_maker = DecisionMaker(config)
    
    def calculate_confidence(self, symbol: str) -> Prediction | None:
        """
        Calculate prediction confidence for symbol.
        
        Algorithm:
        1. Fetch latest signals (breakout, momentum, volume)
        2. Fetch market regime
        3. Score each signal
        4. Combine signals (ensemble)
        5. Apply regime multiplier
        6. Make decision (BUY/SELL/HOLD)
        7. Persist prediction
        """
        try:
            self.metrics.increment("calculate_attempts")
            
            # 1. Fetch signals
            signals = self._fetch_latest_signals(symbol)
            if not signals:
                self.logger.warning("No signals found", extra={"symbol": symbol})
                return None
            
            # 2. Fetch regime
            regime = self._fetch_market_regime(symbol)
            if not regime:
                self.logger.warning("No regime found", extra={"symbol": symbol})
                return None
            
            # 3. Score signals
            signal_scores = self.signal_scorer.score_signals(signals)
            
            # 4. Combine signals
            combined_score = self.ensemble_scorer.combine(signal_scores)
            
            # 5. Apply regime multiplier
            regime_multiplier = regime.get_multiplier(combined_score['direction'])
            adjusted_confidence = combined_score['confidence'] * regime_multiplier
            adjusted_confidence = min(adjusted_confidence, 1.0)
            
            # 6. Make decision
            action = self.decision_maker.decide(
                confidence=adjusted_confidence,
                direction=combined_score['direction'],
                regime=regime
            )
            
            # 7. Create prediction
            prediction = Prediction(
                symbol=symbol,
                action=action,
                confidence=adjusted_confidence,
                breakout_signal=signal_scores.get('breakout'),
                momentum_signal=signal_scores.get('momentum'),
                volume_signal=signal_scores.get('volume'),
                regime=regime['regime'],
                regime_multiplier=regime_multiplier,
                reason=self._generate_reason(
                    signal_scores, 
                    regime, 
                    action, 
                    adjusted_confidence
                ),
                signal_breakdown={
                    'raw_signals': signal_scores,
                    'combined_score': combined_score,
                    'regime_multiplier': regime_multiplier,
                    'adjusted_confidence': adjusted_confidence
                },
                predicted_at=datetime.utcnow()
            )
            
            # 8. Persist
            self.repo.insert_prediction(prediction)
            
            self.metrics.increment("prediction_generated")
            self.logger.info("Prediction generated", extra={
                "symbol": symbol,
                "action": action,
                "confidence": adjusted_confidence
            })
            
            return prediction
            
        except Exception as e:
            self.logger.error("Confidence calculation failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("calculation_errors")
            return None
    
    def _fetch_latest_signals(self, symbol: str) -> dict | None:
        """Fetch latest signals from all signal services"""
        signals = {}
        
        # Get latest signal of each type
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            signal = self.repo.get_latest_signal(symbol, signal_type)
            if signal:
                signals[signal_type] = signal
        
        return signals if signals else None
    
    def _fetch_market_regime(self, symbol: str) -> dict | None:
        """Fetch current market regime"""
        regime = self.repo.get_latest_regime(symbol)
        return regime
    
    def _generate_reason(
        self, 
        signal_scores: dict, 
        regime: dict, 
        action: str, 
        confidence: float
    ) -> str:
        """Generate human-readable reason for prediction"""
        reasons = []
        
        # Add signal reasons
        if signal_scores.get('breakout', 0) > 0.5:
            reasons.append(f"Breakout signal ({signal_scores['breakout']:.1%})")
        
        if signal_scores.get('momentum', 0) > 0.5:
            reasons.append(f"Momentum signal ({signal_scores['momentum']:.1%})")
        
        if signal_scores.get('volume_anomaly', 0) > 0.5:
            reasons.append(f"Volume anomaly ({signal_scores['volume_anomaly']:.1%})")
        
        # Add regime context
        regime_text = regime.get('regime', 'unknown').capitalize()
        reasons.append(f"{regime_text} market")
        
        # Combine
        reason = f"{action}: {', '.join(reasons)} (confidence: {confidence:.1%})"
        return reason
```

---

## 🔧 Signal Scorer

```python
class SignalScorer:
    """Scores individual signals"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def score_signals(self, signals: dict) -> dict:
        """
        Score each signal.
        
        Returns:
            Dict with scores for each signal type (0-1)
        """
        scores = {}
        
        for signal_type, signal in signals.items():
            # Get signal strength (already 0-1)
            strength = signal.get('strength', 0)
            
            # Apply signal-specific adjustments
            if signal_type == 'breakout':
                # Breakout signals are strong
                score = strength * 1.0
            elif signal_type == 'momentum':
                # Momentum signals are moderate
                score = strength * 0.9
            elif signal_type == 'volume_anomaly':
                # Volume signals are weaker
                score = strength * 0.8
            else:
                score = strength
            
            scores[signal_type] = min(score, 1.0)
        
        return scores
```

---

## 🎲 Ensemble Scorer

```python
class EnsembleScorer:
    """Combines multiple signals into single score"""
    
    def __init__(self, config: dict):
        self.config = config
        self.weights = config.get('signal_weights', {
            'breakout': 0.40,
            'momentum': 0.35,
            'volume_anomaly': 0.25
        })
    
    def combine(self, signal_scores: dict) -> dict:
        """
        Combine signals using weighted average.
        
        Algorithm:
        1. Get direction from signals (BUY or SELL)
        2. Calculate weighted average confidence
        3. Apply minimum threshold
        
        Returns:
            Dict with 'direction' and 'confidence'
        """
        # Determine direction (majority vote)
        buy_signals = sum(1 for s in signal_scores.values() if s > 0.5)
        sell_signals = len(signal_scores) - buy_signals
        
        if buy_signals > sell_signals:
            direction = 'BUY'
        elif sell_signals > buy_signals:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        # Calculate weighted confidence
        total_weight = 0
        weighted_sum = 0
        
        for signal_type, score in signal_scores.items():
            weight = self.weights.get(signal_type, 0.33)
            weighted_sum += score * weight
            total_weight += weight
        
        confidence = weighted_sum / total_weight if total_weight > 0 else 0
        
        # Apply minimum threshold
        min_threshold = self.config.get('min_confidence', 0.3)
        if confidence < min_threshold:
            direction = 'HOLD'
        
        return {
            'direction': direction,
            'confidence': min(confidence, 1.0),
            'signal_count': len(signal_scores)
        }
```

---

## 🎯 Decision Maker

```python
class DecisionMaker:
    """Makes final BUY/SELL/HOLD decision"""
    
    def __init__(self, config: dict):
        self.config = config
        self.buy_threshold = config.get('buy_threshold', 0.6)
        self.sell_threshold = config.get('sell_threshold', 0.6)
        self.hold_threshold = config.get('hold_threshold', 0.4)
    
    def decide(
        self, 
        confidence: float, 
        direction: str, 
        regime: dict
    ) -> str:
        """
        Make final decision.
        
        Logic:
        - If confidence > buy_threshold and direction = BUY → BUY
        - If confidence > sell_threshold and direction = SELL → SELL
        - Otherwise → HOLD
        """
        # Adjust thresholds based on regime
        if regime.get('regime') == 'sideways':
            # Higher threshold in sideways market
            buy_threshold = self.buy_threshold + 0.1
            sell_threshold = self.sell_threshold + 0.1
        else:
            buy_threshold = self.buy_threshold
            sell_threshold = self.sell_threshold
        
        # Make decision
        if direction == 'BUY' and confidence >= buy_threshold:
            return 'BUY'
        elif direction == 'SELL' and confidence >= sell_threshold:
            return 'SELL'
        else:
            return 'HOLD'
```

---

## 🔄 Prediction Orchestrator

### **Main Orchestrator Class**

```python
from datetime import datetime
import logging

class PredictionPipeline:
    """
    Orchestrates all services to generate predictions.
    
    Execution Order:
    1. Noise Filter (clean data)
    2. Signal Services (generate signals)
    3. Market Regime (classify market)
    4. Confidence Engine (combine signals)
    5. Risk Management (validate trade)
    """
    
    def __init__(self, db: Database, config: dict):
        self.db = db
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize all services
        self.noise_filter = NoiseFilterService(config['noise_filter'], db)
        self.breakout = BreakoutService(config['breakout'], db)
        self.momentum = MomentumService(config['momentum'], db)
        self.volume = VolumeAnomalyService(config['volume'], db)
        self.market_regime = MarketRegimeService(config['market_regime'], db)
        self.confidence = ConfidenceEngine(config['confidence'], db)
        self.risk = RiskManagementService(config['risk'], db)
        
        self.metrics = MetricsCollector('orchestrator')
    
    def generate_prediction(self, symbol: str) -> dict | None:
        """
        Generate prediction for symbol.
        
        Returns:
            Dict with prediction and execution details
        """
        start_time = datetime.utcnow()
        
        try:
            self.metrics.increment("pipeline_starts")
            
            self.logger.info("Starting prediction pipeline", extra={
                "symbol": symbol
            })
            
            # 1. Filter noise
            self.logger.debug("Step 1: Filtering noise")
            filtered_data = self.noise_filter.filter_moves(symbol)
            if not filtered_data:
                self.logger.warning("No filtered data", extra={"symbol": symbol})
                return None
            
            # 2. Generate signals (parallel)
            self.logger.debug("Step 2: Generating signals")
            breakout_signal = self.breakout.detect(symbol)
            momentum_signal = self.momentum.detect(symbol)
            volume_signal = self.volume.detect(symbol)
            
            signals = {
                'breakout': breakout_signal,
                'momentum': momentum_signal,
                'volume': volume_signal
            }
            
            # Filter out None signals
            signals = {k: v for k, v in signals.items() if v is not None}
            
            if not signals:
                self.logger.warning("No signals generated", extra={"symbol": symbol})
                return None
            
            # 3. Get market regime
            self.logger.debug("Step 3: Detecting market regime")
            regime = self.market_regime.get_current_regime(symbol)
            if not regime:
                self.logger.warning("No regime found", extra={"symbol": symbol})
                return None
            
            # 4. Calculate confidence
            self.logger.debug("Step 4: Calculating confidence")
            prediction = self.confidence.calculate_confidence(symbol)
            if not prediction:
                self.logger.warning("Confidence calculation failed", extra={"symbol": symbol})
                return None
            
            # 5. Apply risk filters
            self.logger.debug("Step 5: Applying risk filters")
            risk_validation = self.risk.validate_prediction(prediction)
            
            if not risk_validation['is_valid']:
                self.logger.info("Risk filter rejected trade", extra={
                    "symbol": symbol,
                    "reason": risk_validation['reason']
                })
                prediction['action'] = 'HOLD'
                prediction['reason'] = f"Risk filter: {risk_validation['reason']}"
            
            # Calculate execution time
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                'prediction': prediction,
                'signals': signals,
                'regime': regime,
                'risk_validation': risk_validation,
                'execution_time_seconds': execution_time,
                'status': 'success'
            }
            
            self.metrics.increment("pipeline_success")
            self.logger.info("Prediction pipeline complete", extra={
                "symbol": symbol,
                "action": prediction['action'],
                "confidence": prediction['confidence'],
                "execution_time": execution_time
            })
            
            return result
            
        except Exception as e:
            self.logger.error("Prediction pipeline failed", extra={
                "symbol": symbol,
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            self.metrics.increment("pipeline_errors")
            return None
    
    def generate_predictions_batch(self, symbols: list[str]) -> dict:
        """
        Generate predictions for multiple symbols.
        
        Returns:
            Dict with results for each symbol
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed
        
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.config.get('parallel_workers', 4)) as executor:
            futures = {
                executor.submit(self.generate_prediction, symbol): symbol
                for symbol in symbols
            }
            
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    result = future.result()
                    results[symbol] = result
                except Exception as e:
                    self.logger.error(f"Failed to generate prediction for {symbol}", extra={
                        "error": str(e)
                    })
                    results[symbol] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def get_health_status(self) -> dict:
        """Get health status of all services"""
        return {
            'noise_filter': self.noise_filter.health_check(),
            'breakout': self.breakout.health_check(),
            'momentum': self.momentum.health_check(),
            'volume': self.volume.health_check(),
            'market_regime': self.market_regime.health_check(),
            'confidence': self.confidence.health_check(),
            'risk': self.risk.health_check()
        }
```

---

## ⚙️ Configuration

```yaml
# config/confidence_engine.yaml

signal_weights:
  breakout: 0.40      # Breakout signals are strongest
  momentum: 0.35      # Momentum signals are moderate
  volume_anomaly: 0.25  # Volume signals are weaker

thresholds:
  min_confidence: 0.30    # Minimum to consider
  buy_threshold: 0.60     # Confidence needed for BUY
  sell_threshold: 0.60    # Confidence needed for SELL
  hold_threshold: 0.40    # Below this = HOLD

# Orchestrator configuration
orchestrator:
  parallel_workers: 4
  timeout_seconds: 30
  
  # Service execution order
  execution_order:
    - noise_filter
    - signal_services  # Parallel: breakout, momentum, volume
    - market_regime
    - confidence_engine
    - risk_management
  
  # Retry configuration
  retry:
    max_attempts: 2
    backoff_multiplier: 2
  
  # Caching
  cache:
    regime_ttl_hours: 24
    signal_ttl_minutes: 15
```

---

## 🧪 Testing

```python
def test_confidence_calculation():
    """Test confidence calculation"""
    engine = ConfidenceEngine(config, mock_db)
    
    # Mock signals
    signals = {
        'breakout': {'strength': 0.8, 'direction': 'BUY'},
        'momentum': {'strength': 0.7, 'direction': 'BUY'},
        'volume': {'strength': 0.6, 'direction': 'BUY'}
    }
    
    prediction = engine.calculate_confidence('AAPL')
    
    assert prediction is not None
    assert prediction.action == 'BUY'
    assert 0.6 <= prediction.confidence <= 1.0

def test_ensemble_scoring():
    """Test ensemble scoring"""
    scorer = EnsembleScorer(config)
    
    signal_scores = {
        'breakout': 0.8,
        'momentum': 0.7,
        'volume_anomaly': 0.6
    }
    
    result = scorer.combine(signal_scores)
    
    assert result['direction'] == 'BUY'
    assert 0.6 <= result['confidence'] <= 0.8

def test_decision_making():
    """Test decision making"""
    maker = DecisionMaker(config)
    
    # High confidence BUY
    action = maker.decide(
        confidence=0.75,
        direction='BUY',
        regime={'regime': 'bullish'}
    )
    assert action == 'BUY'
    
    # Low confidence
    action = maker.decide(
        confidence=0.35,
        direction='BUY',
        regime={'regime': 'bullish'}
    )
    assert action == 'HOLD'

def test_prediction_pipeline():
    """Test full prediction pipeline"""
    pipeline = PredictionPipeline(test_db, config)
    
    result = pipeline.generate_prediction('AAPL')
    
    assert result is not None
    assert result['status'] == 'success'
    assert 'prediction' in result
    assert 'signals' in result
    assert 'regime' in result
    assert 'execution_time_seconds' in result

def test_batch_predictions():
    """Test batch prediction generation"""
    pipeline = PredictionPipeline(test_db, config)
    
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    results = pipeline.generate_predictions_batch(symbols)
    
    assert len(results) == 3
    assert all(s in results for s in symbols)
```

---

## ✅ Success Criteria

- [ ] Confidence engine runs independently
- [ ] Orchestrator coordinates all services correctly
- [ ] Confidence scores in valid range (0.0-1.0)
- [ ] Decisions (BUY/SELL/HOLD) generated correctly
- [ ] Weights configurable via config
- [ ] Regime multiplier applied correctly
- [ ] Pipeline handles service failures gracefully
- [ ] Batch processing works efficiently
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Confidence engine service class
- [ ] Signal scorer
- [ ] Ensemble scorer
- [ ] Decision maker
- [ ] Repository implementation

**Phase 2: Orchestrator (Days 3-4)**
- [ ] Orchestrator class
- [ ] Service coordination
- [ ] Error handling
- [ ] Batch processing

**Phase 3: Polish (Day 5)**
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Design Decisions

1. **Weighted Ensemble** - Different signals have different weights
2. **Regime Multiplier** - Regime adjusts confidence, not decision
3. **Parallel Execution** - Signal services run in parallel
4. **Graceful Degradation** - Works with partial signals
5. **Configurable Thresholds** - Easy to tune without code changes

---

This specification provides a production-ready confidence engine and orchestrator.
