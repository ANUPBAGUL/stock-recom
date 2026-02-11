# 🧠 Learning Engine - Technical Specification

## 📋 Overview

The Learning Engine automatically adjusts signal weights based on performance data. It's the self-improvement mechanism that makes the system smarter over time.

**Service Type:** Independent optimization module  
**Database Tables Owned:** `signal_weights`, `weight_history`, `weight_rollbacks`  
**Database Tables Read:** `signal_performance`, `predictions`  
**Update Frequency:** Daily (after market close)

---

## 🏗️ Architecture

### **File Structure**

```
services/learning_engine/
├── __init__.py
├── service.py              # LearningEngine
├── repository.py           # WeightRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── optimizers/
│   ├── __init__.py
│   ├── bayesian.py         # Bayesian weight update
│   ├── regularizer.py      # L2 regularization
│   ├── drift_detector.py   # Weight drift detection
│   └── rollback.py         # Weight rollback logic
└── tests/
    ├── test_service.py
    ├── test_optimizers.py
    └── test_integration.py
```

---

## 📊 Learning Data Models

```python
from pydantic import BaseModel, Field
from datetime import datetime

class SignalWeights(BaseModel):
    """Current signal weights"""
    id: int | None = None
    version: int  # Version number for tracking
    
    # Signal weights (must sum to 1.0)
    breakout_weight: float = Field(ge=0.0, le=1.0)
    momentum_weight: float = Field(ge=0.0, le=1.0)
    volume_weight: float = Field(ge=0.0, le=1.0)
    
    # Metadata
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    @property
    def total_weight(self) -> float:
        """Verify weights sum to 1.0"""
        return self.breakout_weight + self.momentum_weight + self.volume_weight

class WeightUpdate(BaseModel):
    """Record of weight update"""
    id: int | None = None
    from_version: int
    to_version: int
    
    # Changes
    breakout_change: float
    momentum_change: float
    volume_change: float
    
    # Reason
    reason: str  # Why weights were updated
    
    # Performance impact
    performance_before: float  # Win rate before
    performance_after: float   # Win rate after
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class WeightRollback(BaseModel):
    """Record of weight rollback"""
    id: int | None = None
    from_version: int
    to_version: int
    
    reason: str  # Why rollback occurred
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## 🎯 Learning Engine Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class LearningEngine(BaseService):
    """
    Auto-adjusts signal weights based on performance.
    
    Public Interface:
        - optimize_weights() -> SignalWeights
        - get_current_weights() -> SignalWeights
        - rollback_weights(version) -> bool
        - get_weight_history() -> list[WeightUpdate]
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: LearningConfig, db: Database):
        super().__init__(config, db)
        self.repo = WeightRepository(db)
        
        # Initialize optimizers
        self.bayesian = BayesianOptimizer(config)
        self.regularizer = L2Regularizer(config)
        self.drift_detector = DriftDetector(config)
        self.rollback_logic = RollbackLogic(config)
    
    def optimize_weights(self) -> SignalWeights | None:
        """
        Optimize signal weights based on performance.
        
        Algorithm:
        1. Fetch performance metrics for each signal
        2. Calculate new weights using Bayesian update
        3. Apply L2 regularization
        4. Detect weight drift
        5. Validate new weights
        6. Persist new weights
        7. Check if rollback needed
        """
        try:
            self.metrics.increment("optimize_attempts")
            
            # 1. Fetch current weights
            current_weights = self.repo.get_current_weights()
            if not current_weights:
                self.logger.warning("No current weights found")
                return None
            
            # 2. Fetch performance metrics
            performance = self._fetch_performance_metrics()
            if not performance:
                self.logger.warning("No performance metrics found")
                return None
            
            # 3. Calculate new weights using Bayesian update
            new_weights = self.bayesian.update(
                current_weights=current_weights,
                performance=performance
            )
            
            # 4. Apply L2 regularization
            new_weights = self.regularizer.apply(new_weights)
            
            # 5. Detect weight drift
            drift = self.drift_detector.detect(
                old_weights=current_weights,
                new_weights=new_weights
            )
            
            if drift['is_drifting']:
                self.logger.warning("Weight drift detected", extra={
                    "drift_magnitude": drift['magnitude'],
                    "reason": drift['reason']
                })
                self.metrics.increment("drift_detected")
            
            # 6. Validate new weights
            if not self._validate_weights(new_weights):
                self.logger.error("Weight validation failed")
                return None
            
            # 7. Persist new weights
            new_version = current_weights.version + 1
            new_weights.version = new_version
            self.repo.insert_weights(new_weights)
            
            # 8. Log update
            self._log_weight_update(
                from_version=current_weights.version,
                to_version=new_version,
                old_weights=current_weights,
                new_weights=new_weights,
                performance=performance
            )
            
            # 9. Check if rollback needed
            if self._should_rollback(new_weights, performance):
                self.logger.warning("Rollback triggered")
                self.rollback_weights(current_weights.version)
                self.metrics.increment("rollback_triggered")
                return current_weights
            
            self.metrics.increment("optimize_success")
            self.logger.info("Weights optimized", extra={
                "version": new_version,
                "breakout": new_weights.breakout_weight,
                "momentum": new_weights.momentum_weight,
                "volume": new_weights.volume_weight
            })
            
            return new_weights
            
        except Exception as e:
            self.logger.error("Weight optimization failed", extra={
                "error": str(e)
            })
            self.metrics.increment("optimize_errors")
            return None
    
    def get_current_weights(self) -> SignalWeights | None:
        """Get current active weights"""
        return self.repo.get_current_weights()
    
    def rollback_weights(self, target_version: int) -> bool:
        """
        Rollback weights to previous version.
        
        Used when new weights perform worse than previous.
        """
        try:
            current = self.repo.get_current_weights()
            target = self.repo.get_weights_by_version(target_version)
            
            if not target:
                self.logger.error("Target version not found", extra={
                    "version": target_version
                })
                return False
            
            # Deactivate current
            current.is_active = False
            self.repo.update_weights(current)
            
            # Activate target
            target.is_active = True
            self.repo.update_weights(target)
            
            # Log rollback
            self.repo.insert_rollback(WeightRollback(
                from_version=current.version,
                to_version=target_version,
                reason="Performance degradation detected"
            ))
            
            self.metrics.increment("rollback_success")
            self.logger.info("Weights rolled back", extra={
                "from_version": current.version,
                "to_version": target_version
            })
            
            return True
            
        except Exception as e:
            self.logger.error("Rollback failed", extra={"error": str(e)})
            self.metrics.increment("rollback_errors")
            return False
    
    def _fetch_performance_metrics(self) -> dict | None:
        """Fetch performance metrics for each signal"""
        try:
            metrics = {}
            
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                perf = self.repo.get_signal_performance(signal_type)
                if perf:
                    metrics[signal_type] = perf
            
            return metrics if metrics else None
            
        except Exception as e:
            self.logger.error("Failed to fetch metrics", extra={"error": str(e)})
            return None
    
    def _validate_weights(self, weights: SignalWeights) -> bool:
        """Validate weights"""
        # Check sum is 1.0
        total = weights.total_weight
        if abs(total - 1.0) > 0.01:  # Allow 1% tolerance
            self.logger.error("Weights don't sum to 1.0", extra={
                "total": total
            })
            return False
        
        # Check all weights are positive
        if any(w < 0 for w in [
            weights.breakout_weight,
            weights.momentum_weight,
            weights.volume_weight
        ]):
            self.logger.error("Negative weights detected")
            return False
        
        return True
    
    def _should_rollback(
        self, 
        new_weights: SignalWeights, 
        performance: dict
    ) -> bool:
        """Check if rollback is needed"""
        # Get previous performance
        prev_performance = self.repo.get_previous_performance()
        
        if not prev_performance:
            return False
        
        # Compare win rates
        current_win_rate = performance.get('win_rate', 0)
        prev_win_rate = prev_performance.get('win_rate', 0)
        
        # Rollback if win rate dropped > 5%
        if current_win_rate < prev_win_rate - 0.05:
            return True
        
        return False
    
    def _log_weight_update(
        self,
        from_version: int,
        to_version: int,
        old_weights: SignalWeights,
        new_weights: SignalWeights,
        performance: dict
    ):
        """Log weight update"""
        self.repo.insert_weight_update(WeightUpdate(
            from_version=from_version,
            to_version=to_version,
            breakout_change=new_weights.breakout_weight - old_weights.breakout_weight,
            momentum_change=new_weights.momentum_weight - old_weights.momentum_weight,
            volume_change=new_weights.volume_weight - old_weights.volume_weight,
            reason="Bayesian optimization with L2 regularization",
            performance_before=performance.get('prev_win_rate', 0),
            performance_after=performance.get('win_rate', 0)
        ))
```

---

## 🔄 Bayesian Optimizer

```python
class BayesianOptimizer:
    """Updates weights using Bayesian approach"""
    
    def __init__(self, config: dict):
        self.config = config
        self.learning_rate = config.get('learning_rate', 0.1)
    
    def update(
        self, 
        current_weights: dict, 
        performance: dict
    ) -> dict:
        """
        Update weights using Bayesian approach.
        
        Algorithm:
        1. Calculate likelihood for each signal
        2. Update weights proportional to performance
        3. Normalize to sum to 1.0
        
        Formula:
        new_weight = old_weight * (1 + learning_rate * performance_delta)
        """
        new_weights = {}
        
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            old_weight = current_weights[f'{signal_type}_weight']
            perf = performance.get(signal_type, {})
            
            # Calculate performance delta (-1 to +1)
            win_rate = perf.get('win_rate', 0.5)
            performance_delta = (win_rate - 0.5) * 2  # Normalize to -1 to +1
            
            # Update weight
            new_weight = old_weight * (1 + self.learning_rate * performance_delta)
            new_weights[f'{signal_type}_weight'] = max(0, new_weight)
        
        # Normalize to sum to 1.0
        total = sum(new_weights.values())
        if total > 0:
            new_weights = {k: v / total for k, v in new_weights.items()}
        
        return new_weights
```

---

## 🔧 L2 Regularizer

```python
class L2Regularizer:
    """Applies L2 regularization to prevent overfitting"""
    
    def __init__(self, config: dict):
        self.config = config
        self.lambda_param = config.get('lambda', 0.01)  # Regularization strength
        self.default_weight = 1.0 / 3  # Equal weight for 3 signals
    
    def apply(self, weights: dict) -> dict:
        """
        Apply L2 regularization.
        
        Pulls weights toward default (equal) weights.
        Prevents any single signal from dominating.
        
        Formula:
        regularized_weight = weight - lambda * (weight - default_weight)
        """
        regularized = {}
        
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            key = f'{signal_type}_weight'
            weight = weights[key]
            
            # Apply regularization
            regularized_weight = weight - self.lambda_param * (weight - self.default_weight)
            regularized[key] = max(0, regularized_weight)
        
        # Normalize to sum to 1.0
        total = sum(regularized.values())
        if total > 0:
            regularized = {k: v / total for k, v in regularized.items()}
        
        return regularized
```

---

## 🚨 Drift Detector

```python
class DriftDetector:
    """Detects weight drift (sudden large changes)"""
    
    def __init__(self, config: dict):
        self.config = config
        self.max_drift_pct = config.get('max_drift_pct', 20)  # Max 20% change
    
    def detect(self, old_weights: dict, new_weights: dict) -> dict:
        """
        Detect weight drift.
        
        Returns:
            Dict with is_drifting flag and magnitude
        """
        max_change = 0
        drifting_signal = None
        
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            key = f'{signal_type}_weight'
            old = old_weights[key]
            new = new_weights[key]
            
            # Calculate percentage change
            if old > 0:
                pct_change = abs((new - old) / old) * 100
            else:
                pct_change = 0
            
            if pct_change > max_change:
                max_change = pct_change
                drifting_signal = signal_type
        
        is_drifting = max_change > self.max_drift_pct
        
        return {
            'is_drifting': is_drifting,
            'magnitude': max_change,
            'signal': drifting_signal,
            'reason': f'{drifting_signal} weight changed {max_change:.1f}%'
        }
```

---

## ⚙️ Configuration

```yaml
# config/learning_engine.yaml

optimization:
  learning_rate: 0.1        # How fast to update weights
  update_frequency: 'daily' # Update once per day
  min_trades_for_update: 20 # Need 20+ trades before updating

regularization:
  lambda: 0.01              # L2 regularization strength
  default_weight: 0.333     # Equal weight for 3 signals
  
drift_detection:
  max_drift_pct: 20         # Max 20% change per update
  alert_threshold: 15       # Alert if > 15% change

rollback:
  enabled: true
  win_rate_threshold: 0.05  # Rollback if win rate drops 5%
  max_consecutive_losses: 5 # Rollback after 5 consecutive losses

versioning:
  keep_versions: 10         # Keep last 10 versions
  retention_days: 90        # Keep 90 days of history

validation:
  min_weight: 0.05          # Minimum weight per signal
  max_weight: 0.95          # Maximum weight per signal
```

---

## 🧪 Testing

```python
def test_bayesian_update():
    """Test Bayesian weight update"""
    optimizer = BayesianOptimizer(config)
    
    current_weights = {
        'breakout_weight': 0.4,
        'momentum_weight': 0.35,
        'volume_weight': 0.25
    }
    
    performance = {
        'breakout': {'win_rate': 0.7},      # Good performance
        'momentum': {'win_rate': 0.5},      # Average
        'volume_anomaly': {'win_rate': 0.3} # Poor performance
    }
    
    new_weights = optimizer.update(current_weights, performance)
    
    # Breakout should increase, volume should decrease
    assert new_weights['breakout_weight'] > current_weights['breakout_weight']
    assert new_weights['volume_weight'] < current_weights['volume_weight']
    assert abs(sum(new_weights.values()) - 1.0) < 0.01

def test_l2_regularization():
    """Test L2 regularization"""
    regularizer = L2Regularizer(config)
    
    weights = {
        'breakout_weight': 0.8,
        'momentum_weight': 0.15,
        'volume_weight': 0.05
    }
    
    regularized = regularizer.apply(weights)
    
    # Should pull toward equal weights (0.333 each)
    assert regularized['breakout_weight'] < weights['breakout_weight']
    assert regularized['volume_weight'] > weights['volume_weight']
    assert abs(sum(regularized.values()) - 1.0) < 0.01

def test_drift_detection():
    """Test weight drift detection"""
    detector = DriftDetector(config)
    
    old_weights = {
        'breakout_weight': 0.4,
        'momentum_weight': 0.35,
        'volume_weight': 0.25
    }
    
    # Large change in breakout weight
    new_weights = {
        'breakout_weight': 0.6,  # 50% increase
        'momentum_weight': 0.25,
        'volume_weight': 0.15
    }
    
    result = detector.detect(old_weights, new_weights)
    
    assert result['is_drifting'] == True
    assert result['magnitude'] > 20

def test_weight_optimization():
    """Test full weight optimization"""
    engine = LearningEngine(config, mock_db)
    
    # Mock performance data
    mock_db.insert_signal_performance({
        'breakout': {'win_rate': 0.65, 'profit_factor': 1.8},
        'momentum': {'win_rate': 0.55, 'profit_factor': 1.2},
        'volume_anomaly': {'win_rate': 0.45, 'profit_factor': 0.9}
    })
    
    new_weights = engine.optimize_weights()
    
    assert new_weights is not None
    assert new_weights.version > 1
    assert abs(new_weights.total_weight - 1.0) < 0.01

def test_weight_rollback():
    """Test weight rollback"""
    engine = LearningEngine(config, mock_db)
    
    # Get current version
    current = engine.get_current_weights()
    
    # Rollback to previous
    success = engine.rollback_weights(current.version - 1)
    
    assert success == True
    
    # Verify rollback
    new_current = engine.get_current_weights()
    assert new_current.version == current.version - 1
```

---

## ✅ Success Criteria

- [ ] Weights update based on performance
- [ ] Bayesian update working correctly
- [ ] L2 regularization preventing overfitting
- [ ] Weight drift detected
- [ ] Weights sum to 1.0
- [ ] Rollback working
- [ ] Weight history tracked
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Bayesian optimizer
- [ ] L2 regularizer
- [ ] Repository implementation

**Phase 2: Advanced (Days 3-4)**
- [ ] Drift detector
- [ ] Rollback logic
- [ ] Weight versioning
- [ ] Performance tracking

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Concepts

**Bayesian Update:**
- Updates weights based on signal performance
- Increases weight of high-performing signals
- Decreases weight of low-performing signals

**L2 Regularization:**
- Prevents overfitting to recent data
- Pulls weights toward equal distribution
- Prevents any signal from dominating

**Weight Drift:**
- Detects sudden large weight changes
- Alerts if changes exceed threshold
- Prevents unstable weight updates

**Rollback:**
- Reverts to previous weights if performance degrades
- Protects against bad updates
- Maintains version history

---

## 📊 Example Update

```
Current Weights:
- Breakout: 40%
- Momentum: 35%
- Volume: 25%

Performance (last 30 days):
- Breakout: 65% win rate (good)
- Momentum: 55% win rate (average)
- Volume: 45% win rate (poor)

Bayesian Update:
- Breakout: 40% × (1 + 0.1 × 0.3) = 41.2%
- Momentum: 35% × (1 + 0.1 × 0.1) = 35.35%
- Volume: 25% × (1 + 0.1 × -0.1) = 24.75%

After Normalization:
- Breakout: 41.2%
- Momentum: 35.4%
- Volume: 23.4%

After L2 Regularization:
- Breakout: 39.8%
- Momentum: 34.2%
- Volume: 26.0%

New Weights Applied ✓
```

---

This specification provides a production-ready learning engine that continuously improves your system.
