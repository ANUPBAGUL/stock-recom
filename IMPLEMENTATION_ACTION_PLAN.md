# Implementation Action Plan: Production Readiness

## Phase 1: Database Integration (Week 1)

### 1.1 Create SQLAlchemy Models

**File:** `models.py`

```python
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Boolean, Index
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Signal(Base):
    __tablename__ = 'signals'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False, index=True)
    signal_type = Column(String(50), nullable=False)
    direction = Column(String(10), nullable=False)
    strength = Column(Float, nullable=False)
    reason = Column(String(500))
    metadata = Column(JSON)
    detected_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False, index=True)
    
    __table_args__ = (
        Index('idx_symbol_created', 'symbol', 'created_at'),
    )

class Prediction(Base):
    __tablename__ = 'predictions'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False, index=True)
    action = Column(String(10), nullable=False)
    confidence = Column(Float, nullable=False)
    signal_breakdown = Column(JSON)
    regime = Column(String(20))
    regime_multiplier = Column(Float)
    created_at = Column(DateTime, nullable=False, index=True)
    outcome = Column(String(10))
    actual_return = Column(Float)
    outcome_timestamp = Column(DateTime)

class SignalPerformance(Base):
    __tablename__ = 'signal_performance'
    
    id = Column(Integer, primary_key=True)
    signal_type = Column(String(50), nullable=False)
    date = Column(DateTime, nullable=False, index=True)
    win_rate = Column(Float)
    profit_factor = Column(Float)
    sharpe_ratio = Column(Float)
    max_drawdown = Column(Float)
    total_trades = Column(Integer)
    winning_trades = Column(Integer)
    losing_trades = Column(Integer)

class SignalWeights(Base):
    __tablename__ = 'signal_weights'
    
    id = Column(Integer, primary_key=True)
    version = Column(Integer, nullable=False, index=True)
    breakout_weight = Column(Float, nullable=False)
    momentum_weight = Column(Float, nullable=False)
    volume_weight = Column(Float, nullable=False)
    created_at = Column(DateTime, nullable=False)
    performance_metrics = Column(JSON)
    is_active = Column(Boolean, default=True)
```

### 1.2 Create Alembic Migrations

```bash
alembic init alembic
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

### 1.3 Fix Database Repository

**File:** `services/signal_repository.py`

```python
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from models import Signal as SignalModel, Prediction as PredictionModel
from common.repository import BaseRepository

class SignalRepository(BaseRepository):
    def __init__(self, db: Session):
        super().__init__(db)
    
    def save(self, signal_data: dict) -> SignalModel:
        try:
            signal = SignalModel(**signal_data)
            self.db.add(signal)
            self.db.commit()
            return signal
        except SQLAlchemyError as e:
            self.db.rollback()
            self.logger.error("Save failed", extra={"error": str(e)})
            raise
    
    def health_check(self) -> bool:
        try:
            self.db.query(SignalModel).limit(1).all()
            return True
        except Exception:
            return False
```

---

## Phase 2: Scheduler Integration (Week 1)

### 2.1 Update Orchestrator

**File:** `orchestrator.py`

```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.logging import get_logger
from common.timezone import IST

logger = get_logger(__name__)

class ServiceOrchestrator:
    def __init__(self, db):
        self.services = {}
        self.db = db
        self.scheduler = BackgroundScheduler(timezone=IST)
        self._setup_jobs()
    
    def _setup_jobs(self):
        # Every 5 minutes during market hours (9:15-15:30 IST)
        self.scheduler.add_job(
            self.run_prediction_pipeline,
            CronTrigger(minute='*/5', hour='9-15', day_of_week='mon-fri'),
            id='prediction_pipeline',
            name='Prediction Pipeline'
        )
        
        # Daily after market close (16:00 IST)
        self.scheduler.add_job(
            self.run_daily_batch,
            CronTrigger(hour=16, minute=0, day_of_week='mon-fri'),
            id='daily_batch',
            name='Daily Batch Jobs'
        )
        
        self.scheduler.start()
        logger.info("Scheduler started with jobs")
    
    def run_prediction_pipeline(self):
        """Execute full prediction pipeline."""
        try:
            logger.info("Starting prediction pipeline")
            # Fetch symbols
            symbols = self._get_active_symbols()
            
            for symbol in symbols:
                prediction = self._generate_prediction(symbol)
                if prediction:
                    self._store_prediction(prediction)
            
            logger.info("Prediction pipeline complete")
        except Exception as e:
            logger.error("Pipeline failed", extra={"error": str(e)})
    
    def run_daily_batch(self):
        """Execute daily batch jobs."""
        try:
            logger.info("Starting daily batch")
            # Performance tracking
            # Learning engine
            # AI analyzer
            logger.info("Daily batch complete")
        except Exception as e:
            logger.error("Daily batch failed", extra={"error": str(e)})
```

---

## Phase 3: Missing Services (Weeks 2-3)

### 3.1 Performance Tracking Service

**File:** `services/performance_tracking/service.py`

```python
from datetime import datetime, timedelta
from services.base_service import BaseService
from models import Prediction, SignalPerformance

class PerformanceTrackingService(BaseService):
    def __init__(self, config: dict, db):
        super().__init__(config, db)
    
    def track_outcome(self, prediction_id: int, actual_price: float):
        """Track prediction outcome."""
        try:
            prediction = self.db.query(Prediction).filter_by(id=prediction_id).first()
            if not prediction:
                return None
            
            entry_price = prediction.entry_price
            actual_return = (actual_price - entry_price) / entry_price * 100
            
            prediction.outcome = 'WIN' if actual_return > 0 else 'LOSS'
            prediction.actual_return = actual_return
            prediction.outcome_timestamp = datetime.utcnow()
            
            self.db.commit()
            self.metrics.increment("outcomes_tracked")
            
            return prediction
        except Exception as e:
            self.logger.error("Outcome tracking failed", extra={"error": str(e)})
            self.metrics.increment("tracking_errors")
            return None
    
    def calculate_daily_metrics(self, signal_type: str) -> dict:
        """Calculate daily performance metrics."""
        today = datetime.utcnow().date()
        
        predictions = self.db.query(Prediction).filter(
            Prediction.signal_type == signal_type,
            Prediction.outcome_timestamp >= today
        ).all()
        
        if not predictions:
            return None
        
        wins = sum(1 for p in predictions if p.outcome == 'WIN')
        losses = sum(1 for p in predictions if p.outcome == 'LOSS')
        
        win_rate = wins / len(predictions) if predictions else 0
        profit_factor = sum(p.actual_return for p in predictions if p.actual_return > 0) / abs(sum(p.actual_return for p in predictions if p.actual_return < 0)) if any(p.actual_return < 0 for p in predictions) else 0
        
        return {
            'signal_type': signal_type,
            'date': today,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': len(predictions),
            'winning_trades': wins,
            'losing_trades': losses
        }
    
    def health_check(self) -> bool:
        try:
            self.db.query(Prediction).limit(1).all()
            return True
        except:
            return False
```

### 3.2 Learning Engine Service

**File:** `services/learning_engine/service.py`

```python
from services.base_service import BaseService
from models import SignalWeights, SignalPerformance
from common.signal_strength import SignalStrengthWeights
import numpy as np

class LearningEngine(BaseService):
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.learning_rate = config.get('learning_rate', 0.1)
        self.regularization = config.get('regularization', 0.01)
        self.min_samples = config.get('min_samples', 30)
    
    def update_weights(self, performance_metrics: dict) -> SignalStrengthWeights:
        """Update weights based on performance."""
        try:
            # Get current weights
            current = self.db.query(SignalWeights).filter_by(is_active=True).first()
            
            if not current:
                return SignalStrengthWeights()
            
            # Calculate performance delta
            breakout_perf = performance_metrics.get('breakout', {}).get('win_rate', 0.5)
            momentum_perf = performance_metrics.get('momentum', {}).get('win_rate', 0.5)
            volume_perf = performance_metrics.get('volume', {}).get('win_rate', 0.5)
            
            # Update weights using Bayesian approach
            new_breakout = current.breakout_weight * (1 + self.learning_rate * (breakout_perf - 0.5))
            new_momentum = current.momentum_weight * (1 + self.learning_rate * (momentum_perf - 0.5))
            new_volume = current.volume_weight * (1 + self.learning_rate * (volume_perf - 0.5))
            
            # Normalize
            total = new_breakout + new_momentum + new_volume
            new_breakout /= total
            new_momentum /= total
            new_volume /= total
            
            # Apply regularization
            new_breakout = 0.4 + (new_breakout - 0.4) * (1 - self.regularization)
            new_momentum = 0.35 + (new_momentum - 0.35) * (1 - self.regularization)
            new_volume = 0.25 + (new_volume - 0.25) * (1 - self.regularization)
            
            # Create new version
            new_weights = SignalWeights(
                version=current.version + 1,
                breakout_weight=new_breakout,
                momentum_weight=new_momentum,
                volume_weight=new_volume,
                performance_metrics=performance_metrics,
                is_active=True
            )
            
            # Deactivate old weights
            current.is_active = False
            
            self.db.add(new_weights)
            self.db.commit()
            
            self.logger.info("Weights updated", extra={
                "version": new_weights.version,
                "breakout": new_breakout,
                "momentum": new_momentum,
                "volume": new_volume
            })
            
            return SignalStrengthWeights(
                breakout_magnitude=new_breakout,
                momentum_rsi=new_momentum,
                volume_ratio=new_volume
            )
        
        except Exception as e:
            self.logger.error("Weight update failed", extra={"error": str(e)})
            self.metrics.increment("update_errors")
            return None
    
    def health_check(self) -> bool:
        try:
            self.db.query(SignalWeights).limit(1).all()
            return True
        except:
            return False
```

---

## Phase 4: Testing & QA (Week 3)

### 4.1 Unit Test Template

**File:** `services/breakout/tests/test_service.py`

```python
import pytest
from services.breakout_service import BreakoutService
from unittest.mock import Mock, MagicMock

@pytest.fixture
def mock_db():
    return Mock()

@pytest.fixture
def breakout_service(mock_db):
    config = {
        'lookback_candles': 100,
        'min_touches': 2,
        'base_tolerance': 0.01
    }
    return BreakoutService(config, mock_db)

def test_detect_resistance_breakout(breakout_service):
    # Arrange
    mock_prices = [Mock(close=100 + i) for i in range(100)]
    breakout_service.repo.get_recent_prices = Mock(return_value=mock_prices)
    
    # Act
    signal = breakout_service.detect('AAPL', '5m')
    
    # Assert
    assert signal is not None
    assert signal.direction in ['BUY', 'SELL']
    assert 0 <= signal.strength <= 1

def test_insufficient_data(breakout_service):
    # Arrange
    mock_prices = [Mock(close=100) for _ in range(10)]
    breakout_service.repo.get_recent_prices = Mock(return_value=mock_prices)
    
    # Act
    signal = breakout_service.detect('AAPL', '5m')
    
    # Assert
    assert signal is None
```

### 4.2 Integration Test Template

**File:** `tests/integration/test_prediction_pipeline.py`

```python
import pytest
from orchestrator import ServiceOrchestrator
from common.database import get_db

@pytest.fixture
def test_db():
    db = get_db('sqlite:///:memory:')
    yield db
    db.close()

def test_full_prediction_pipeline(test_db):
    # Arrange
    orchestrator = ServiceOrchestrator(test_db)
    
    # Act
    orchestrator.run_prediction_pipeline()
    
    # Assert
    predictions = test_db.query(Prediction).all()
    assert len(predictions) > 0
```

---

## Phase 5: Production Hardening (Week 4)

### 5.1 Add Circuit Breaker

**File:** `common/circuit_breaker.py`

```python
from enum import Enum
from datetime import datetime, timedelta

class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout_seconds=60):
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.failure_count = 0
        self.last_failure_time = None
        self.state = CircuitState.CLOSED
    
    def call(self, func, *args, **kwargs):
        if self.state == CircuitState.OPEN:
            if datetime.utcnow() - self.last_failure_time > timedelta(seconds=self.timeout_seconds):
                self.state = CircuitState.HALF_OPEN
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise
    
    def _on_success(self):
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
```

### 5.2 Add Retry Logic

**File:** `common/retry.py`

```python
import time
from functools import wraps

def retry(max_attempts=3, backoff_factor=2, exceptions=(Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    if attempt >= max_attempts:
                        raise
                    wait_time = backoff_factor ** attempt
                    time.sleep(wait_time)
        return wrapper
    return decorator
```

---

## Completion Checklist

- [ ] Database models created
- [ ] Alembic migrations working
- [ ] Scheduler integrated
- [ ] Performance tracking service implemented
- [ ] Learning engine service implemented
- [ ] Unit tests for all services (80%+ coverage)
- [ ] Integration tests passing
- [ ] Circuit breaker implemented
- [ ] Retry logic implemented
- [ ] Production deployment tested
- [ ] Monitoring/alerting configured
- [ ] Documentation updated

**Estimated Timeline:** 4-5 weeks to production-ready
