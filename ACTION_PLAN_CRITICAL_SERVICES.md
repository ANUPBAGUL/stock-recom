# 🚀 Action Plan: Critical Services Implementation

**Priority:** CRITICAL  
**Timeline:** 4 weeks  
**Target:** Production-ready system

---

## Phase 1: Market Regime Service (Week 1)

### Why Critical
- Confidence engine needs regime multiplier to boost/reduce signals
- Without it, all signals treated equally regardless of market condition
- Bullish signals should be boosted in bullish market, reduced in bearish

### Implementation Steps

**Step 1: Create Service Structure**
```
services/market_regime/
├── __init__.py
├── service.py           # MarketRegimeService
├── repository.py        # RegimeRepository
├── models.py            # Pydantic models
├── config.py            # Configuration
├── detectors/
│   ├── __init__.py
│   ├── trend_detector.py    # SMA-based
│   ├── volatility.py        # ATR-based
│   ├── strength.py          # ADX-based
│   └── support_resistance.py
└── tests/
    ├── __init__.py
    ├── test_service.py
    └── test_integration.py
```

**Step 2: Implement Models**
```python
# services/market_regime/models.py
from pydantic import BaseModel
from enum import Enum

class RegimeType(str, Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    SIDEWAYS = "sideways"

class MarketRegime(BaseModel):
    symbol: str
    regime: RegimeType
    trend_strength: float  # 0-1
    volatility_percentile: float  # 0-100
    support_level: float
    resistance_level: float
    sma_short: float  # 20-day
    sma_long: float   # 50-day
    atr: float
    adx: float
    confidence: float  # 0-1
    updated_at: datetime
```

**Step 3: Implement Service**
```python
# services/market_regime/service.py
class MarketRegimeService(BaseService):
    def detect_regime(self, symbol: str) -> MarketRegime:
        """Detect market regime for symbol."""
        prices = self.repo.get_recent_prices(symbol, lookback=100)
        
        # Calculate indicators
        trend = self.trend_detector.detect(prices)
        volatility = self.volatility_detector.detect(prices)
        strength = self.strength_detector.detect(prices)
        
        # Classify regime
        regime = self._classify_regime(trend, volatility, strength)
        
        # Store in database
        self.repo.save_regime(regime)
        
        return regime
    
    def get_regime_multiplier(self, regime: MarketRegime, direction: str) -> float:
        """Get multiplier for signal based on regime alignment."""
        if regime.regime == RegimeType.SIDEWAYS:
            return 0.8
        
        is_aligned = (
            (regime.regime == RegimeType.BULLISH and direction == "BUY") or
            (regime.regime == RegimeType.BEARISH and direction == "SELL")
        )
        
        if is_aligned:
            return 1.0 + (regime.trend_strength * 0.5)  # 1.0-1.5
        else:
            return 0.5 + (regime.trend_strength * 0.3)  # 0.5-0.8
```

**Step 4: Add Scheduler Job**
```python
# orchestrator/scheduler.py
scheduler.add_job(
    func=market_regime_service.detect_regime_batch,
    trigger="cron",
    hour=16,  # 4:00 PM EST = 1:30 AM IST next day
    minute=0,
    id="market_regime_daily"
)
```

---

## Phase 2: Scheduler Integration (Week 1)

### Why Critical
- Services need to run on schedule (every 5 minutes, daily, etc.)
- Without scheduler, system is manual only

### Implementation Steps

**Step 1: Configure APScheduler**
```python
# orchestrator/scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.timezone import IST

scheduler = BackgroundScheduler(timezone=IST)

# 5-minute jobs during market hours (09:15-15:30 IST)
scheduler.add_job(
    func=ingestion_service.ingest_all_symbols,
    trigger="cron",
    day_of_week="0-4",  # Mon-Fri
    hour="9-15",
    minute="*/5",
    second=0,
    id="ingestion_5min"
)

scheduler.add_job(
    func=pipeline.generate_predictions_batch,
    trigger="cron",
    day_of_week="0-4",
    hour="9-15",
    minute="*/5",
    second=30,
    id="predictions_5min"
)

# Daily jobs after market close
scheduler.add_job(
    func=performance_tracking_service.track_daily,
    trigger="cron",
    day_of_week="0-4",
    hour=16,  # 4:00 PM EST = 1:30 AM IST next day
    minute=0,
    id="performance_tracking_daily"
)

scheduler.start()
```

**Step 2: Add to FastAPI Startup**
```python
# main.py
from contextlib import asynccontextmanager
from orchestrator.scheduler import scheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler.start()
    yield
    # Shutdown
    scheduler.shutdown()

app = FastAPI(lifespan=lifespan)
```

---

## Phase 3: Performance Tracking Service (Week 2)

### Why Critical
- Needed to track prediction accuracy
- Foundation for learning engine
- Enables performance-based weight updates

### Implementation Steps

**Step 1: Create Service Structure**
```
services/performance_tracking/
├── __init__.py
├── service.py           # PerformanceTrackingService
├── repository.py        # PerformanceRepository
├── models.py            # Performance models
├── config.py
└── tests/
```

**Step 2: Implement Models**
```python
# services/performance_tracking/models.py
class SignalPerformance(BaseModel):
    signal_type: str  # 'breakout', 'momentum', 'volume'
    date: date
    total_signals: int
    winning_signals: int
    losing_signals: int
    win_rate: float  # 0-1
    profit_factor: float  # gross_profit / gross_loss
    avg_win: float
    avg_loss: float
    sharpe_ratio: float
    max_drawdown: float
    total_return: float
```

**Step 3: Implement Service**
```python
# services/performance_tracking/service.py
class PerformanceTrackingService(BaseService):
    def track_daily(self):
        """Track performance for all signals from yesterday."""
        yesterday = date.today() - timedelta(days=1)
        
        # Get all predictions from yesterday
        predictions = self.repo.get_predictions_by_date(yesterday)
        
        # Match to actual outcomes
        for prediction in predictions:
            outcome = self._get_actual_outcome(prediction)
            if outcome:
                self.repo.record_outcome(prediction.id, outcome)
        
        # Calculate metrics per signal type
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            metrics = self._calculate_metrics(signal_type, yesterday)
            self.repo.save_performance(metrics)
    
    def _calculate_metrics(self, signal_type: str, date: date) -> SignalPerformance:
        """Calculate performance metrics for signal type."""
        outcomes = self.repo.get_outcomes_by_signal_type(signal_type, date)
        
        winning = [o for o in outcomes if o.is_winning]
        losing = [o for o in outcomes if not o.is_winning]
        
        return SignalPerformance(
            signal_type=signal_type,
            date=date,
            total_signals=len(outcomes),
            winning_signals=len(winning),
            losing_signals=len(losing),
            win_rate=len(winning) / len(outcomes) if outcomes else 0,
            profit_factor=self._calculate_profit_factor(winning, losing),
            avg_win=sum(o.return_pct for o in winning) / len(winning) if winning else 0,
            avg_loss=sum(o.return_pct for o in losing) / len(losing) if losing else 0,
            sharpe_ratio=self._calculate_sharpe_ratio(outcomes),
            max_drawdown=self._calculate_max_drawdown(outcomes),
            total_return=sum(o.return_pct for o in outcomes)
        )
```

---

## Phase 4: Learning Engine (Week 2-3)

### Why Critical
- Enables self-improvement
- Adjusts weights based on performance
- Prevents overfitting with regularization

### Implementation Steps

**Step 1: Create Service Structure**
```
services/learning_engine/
├── __init__.py
├── service.py           # LearningEngine
├── repository.py        # WeightRepository
├── models.py            # Learning models
├── algorithms/
│   ├── __init__.py
│   ├── bayesian_updater.py
│   ├── regularization.py
│   └── drift_detector.py
└── tests/
```

**Step 2: Implement Bayesian Weight Update**
```python
# services/learning_engine/algorithms/bayesian_updater.py
class BayesianWeightUpdater:
    def update_weights(
        self,
        current_weights: dict,
        performance_metrics: dict,
        learning_rate: float = 0.1
    ) -> dict:
        """Update weights using Bayesian approach."""
        new_weights = {}
        
        for signal_type, weight in current_weights.items():
            performance = performance_metrics.get(signal_type, {})
            win_rate = performance.get('win_rate', 0.5)
            
            # Bayesian update: weight * (1 + learning_rate * (win_rate - 0.5))
            delta = win_rate - 0.5  # -0.5 to +0.5
            new_weight = weight * (1 + learning_rate * delta)
            
            # Apply regularization
            new_weight = self._apply_regularization(new_weight)
            
            # Clamp to valid range
            new_weight = max(0.1, min(0.9, new_weight))
            
            new_weights[signal_type] = new_weight
        
        # Normalize to sum to 1.0
        total = sum(new_weights.values())
        new_weights = {k: v / total for k, v in new_weights.items()}
        
        return new_weights
    
    def _apply_regularization(self, weight: float, lambda_reg: float = 0.01) -> float:
        """Apply L2 regularization to prevent overfitting."""
        return weight * (1 - lambda_reg)
```

**Step 3: Implement Learning Engine Service**
```python
# services/learning_engine/service.py
class LearningEngine(BaseService):
    def update_weights(self):
        """Update signal weights based on performance."""
        # Get performance metrics from yesterday
        performance = self.repo.get_performance_metrics(days=30)
        
        # Get current weights
        current_weights = self.repo.get_current_weights()
        
        # Update using Bayesian algorithm
        new_weights = self.updater.update_weights(current_weights, performance)
        
        # Check for drift
        drift = self._calculate_drift(current_weights, new_weights)
        if drift > 0.2:  # >20% change
            self.logger.warning("Large weight drift detected", extra={"drift": drift})
        
        # Check if performance improved
        old_performance = self.repo.get_performance_metrics(days=30, version=-1)
        new_performance = self._simulate_performance(new_weights, performance)
        
        if new_performance['win_rate'] < old_performance['win_rate'] - 0.05:
            self.logger.warning("Performance degraded, rolling back")
            return False
        
        # Save new weights
        self.repo.save_weights(new_weights, version=self.repo.get_next_version())
        
        return True
```

---

## Phase 5: Integration Testing (Week 3)

### Why Critical
- Verify end-to-end functionality
- Catch integration issues before production
- Ensure all services work together

### Implementation Steps

**Step 1: Create Integration Test Suite**
```python
# tests/integration/test_prediction_pipeline.py

def test_full_prediction_pipeline(test_db):
    """Test complete prediction pipeline."""
    # Setup
    pipeline = PredictionPipeline(test_db, config)
    test_data = load_test_data()
    
    # Insert raw prices
    test_db.insert_raw_prices(test_data)
    
    # Run pipeline
    prediction = pipeline.generate_prediction("AAPL")
    
    # Verify
    assert prediction is not None
    assert prediction.action in ["BUY", "SELL", "HOLD"]
    assert 0 <= prediction.confidence <= 1
    assert prediction.stop_loss is not None
    assert prediction.take_profit is not None
    assert prediction.position_size > 0

def test_noise_filter_to_signals(test_db):
    """Test noise filter → signal generation."""
    # Insert raw prices
    test_db.insert_raw_prices(test_data)
    
    # Filter noise
    filtered = noise_filter.filter_moves("AAPL", start, end)
    assert len(filtered) > 0
    
    # Generate signals
    breakout = breakout_service.detect("AAPL")
    momentum = momentum_service.detect("AAPL")
    
    # Verify signals
    assert breakout is not None or momentum is not None

def test_performance_tracking(test_db):
    """Test performance tracking."""
    # Insert predictions
    test_db.insert_predictions(test_predictions)
    
    # Track performance
    performance_tracking.track_daily()
    
    # Verify metrics
    metrics = test_db.get_performance_metrics()
    assert metrics['win_rate'] > 0
    assert metrics['profit_factor'] > 0
```

**Step 2: Add End-to-End Tests**
```python
# tests/e2e/test_system.py

def test_system_24_hour_cycle(test_db):
    """Test complete 24-hour system cycle."""
    # 1. Ingest data (5-min cycle)
    ingestion.ingest_all_symbols(symbols)
    
    # 2. Generate predictions (5-min cycle)
    predictions = pipeline.generate_predictions_batch(symbols)
    assert len(predictions) > 0
    
    # 3. Track performance (daily)
    performance_tracking.track_daily()
    
    # 4. Update weights (daily)
    learning_engine.update_weights()
    
    # 5. Verify system state
    assert test_db.count_predictions() > 0
    assert test_db.count_performance_records() > 0
    assert test_db.get_current_weights() is not None
```

---

## Phase 6: Monitoring Setup (Week 3)

### Why Important
- Observe system health
- Detect issues early
- Track performance metrics

### Implementation Steps

**Step 1: Add Prometheus to docker-compose.yml**
```yaml
prometheus:
  image: prom/prometheus:latest
  ports:
    - "9090:9090"
  volumes:
    - ./prometheus.yml:/etc/prometheus/prometheus.yml
    - prometheus_data:/prometheus
  command:
    - '--config.file=/etc/prometheus/prometheus.yml'
    - '--storage.tsdb.path=/prometheus'
    - '--storage.tsdb.retention.time=15d'

grafana:
  image: grafana/grafana:latest
  ports:
    - "3000:3000"
  environment:
    - GF_SECURITY_ADMIN_PASSWORD=admin
  volumes:
    - grafana_data:/var/lib/grafana

volumes:
  prometheus_data:
  grafana_data:
```

**Step 2: Create prometheus.yml**
```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'stock-prediction-system'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics'
```

**Step 3: Add Metrics Endpoint**
```python
# main.py
from prometheus_client import generate_latest

@app.get("/metrics")
async def metrics():
    return generate_latest()
```

---

## Implementation Checklist

### Week 1
- [ ] Market Regime Service implemented
- [ ] Scheduler configured
- [ ] Services running on schedule
- [ ] Market regime multiplier working

### Week 2
- [ ] Performance Tracking Service implemented
- [ ] Learning Engine implemented
- [ ] Weight updates working
- [ ] Rollback capability tested

### Week 3
- [ ] Integration tests written
- [ ] All tests passing
- [ ] Monitoring set up
- [ ] Dashboards displaying data

### Week 4
- [ ] Load testing completed
- [ ] Stress testing completed
- [ ] Security review completed
- [ ] Documentation updated
- [ ] Ready for production

---

## Success Criteria

- ✅ All critical services implemented
- ✅ Scheduler running all jobs on time
- ✅ Integration tests passing (>80% coverage)
- ✅ Monitoring showing real-time metrics
- ✅ System running 24/7 without manual intervention
- ✅ Predictions generating every 5 minutes
- ✅ Performance tracking daily
- ✅ Weights updating daily
- ✅ Zero critical bugs
- ✅ Production-ready

---

## Risk Mitigation

**Risk:** Market Regime Service not ready in time
- **Mitigation:** Use default regime (sideways) with 0.8 multiplier as fallback

**Risk:** Scheduler jobs fail
- **Mitigation:** Add job failure alerts, implement retry logic

**Risk:** Performance tracking inaccurate
- **Mitigation:** Manual verification of metrics, add data validation

**Risk:** Learning engine causes performance degradation
- **Mitigation:** Implement rollback, add performance monitoring

---

## Next Steps

1. **Today:** Start Market Regime Service implementation
2. **Tomorrow:** Configure Scheduler
3. **This Week:** Complete Performance Tracking Service
4. **Next Week:** Implement Learning Engine
5. **Week 3:** Add integration tests and monitoring
6. **Week 4:** Production hardening and deployment

---

**Status:** Ready to implement  
**Effort:** 4 weeks  
**Team Size:** 1-2 developers  
**Target:** Production deployment
