# 🏗️ Modular Monolith Architecture

## 📋 Overview

This system uses a **Modular Monolith** architecture - independent, testable service modules within a single codebase sharing a database. This provides the benefits of microservices (modularity, testability) without the complexity (network overhead, distributed transactions, deployment complexity).

---

## 🎯 Architecture Principles

1. **Service Independence** - Each service is self-contained with clear boundaries
2. **Shared Database** - Single PostgreSQL instance, logical table ownership
3. **Direct Communication** - Services call each other via function calls (no HTTP)
4. **Single Deployment** - One Docker container, simple deployment
5. **Testability** - Each service can be tested in isolation
6. **Evolvability** - Services can be extracted to microservices later if needed

---

## 📁 Project Structure

```
stock-prediction-system/
├── services/                      # Independent service modules
│   ├── __init__.py
│   ├── base_service.py           # Base class for all services
│   │
│   ├── ingestion/                # Data ingestion service
│   │   ├── __init__.py
│   │   ├── service.py            # IngestionService class
│   │   ├── repository.py         # Owns: prices_raw, news_raw
│   │   ├── models.py             # Pydantic models
│   │   ├── config.py             # Service config
│   │   ├── sources/              # Data source adapters
│   │   │   ├── alpha_vantage.py
│   │   │   ├── yahoo_finance.py
│   │   │   └── news_api.py
│   │   └── tests/
│   │       ├── test_service.py
│   │       └── test_integration.py
│   │
│   ├── noise_filter/             # Noise filtering service
│   │   ├── service.py            # NoiseFilterService
│   │   ├── repository.py         # Owns: filtered_moves
│   │   ├── models.py
│   │   ├── config.py
│   │   └── tests/
│   │
│   ├── breakout/                 # Breakout signal detection
│   │   ├── service.py            # BreakoutService
│   │   ├── repository.py         # Reads: prices, Writes: signals
│   │   ├── models.py
│   │   └── tests/
│   │
│   ├── momentum/                 # Momentum signal detection
│   │   ├── service.py            # MomentumService
│   │   ├── repository.py
│   │   └── tests/
│   │
│   ├── volume_anomaly/           # Volume anomaly detection
│   │   ├── service.py            # VolumeAnomalyService
│   │   ├── repository.py
│   │   └── tests/
│   │
│   ├── market_regime/            # Market regime detection
│   │   ├── service.py            # MarketRegimeService
│   │   ├── repository.py         # Owns: market_regime
│   │   ├── models.py
│   │   └── tests/
│   │
│   ├── confidence_engine/        # Decision engine
│   │   ├── service.py            # ConfidenceEngine
│   │   ├── repository.py         # Owns: predictions
│   │   ├── models.py
│   │   ├── config.py             # Weights, thresholds
│   │   └── tests/
│   │
│   ├── risk_management/          # Risk filters
│   │   ├── service.py            # RiskManagementService
│   │   ├── repository.py
│   │   ├── models.py
│   │   └── tests/
│   │
│   ├── performance_tracking/     # Performance analytics
│   │   ├── service.py            # PerformanceTrackingService
│   │   ├── repository.py         # Owns: signal_performance
│   │   ├── models.py
│   │   └── tests/
│   │
│   └── learning_engine/          # Weight optimization
│       ├── service.py            # LearningEngine
│       ├── repository.py         # Owns: signal_weights
│       ├── models.py
│       └── tests/
│
├── common/                        # Shared utilities
│   ├── __init__.py
│   ├── database.py               # DB connection pool
│   ├── logging.py                # Structured logging
│   ├── config.py                 # Global config
│   ├── exceptions.py             # Base exceptions
│   ├── retry.py                  # Retry logic
│   ├── metrics.py                # Metrics collection
│   ├── repository.py             # Base repository
│   └── validators.py             # Common validators
│
├── orchestrator/                  # Service coordination
│   ├── __init__.py
│   ├── prediction_pipeline.py    # Main prediction flow
│   ├── scheduler.py              # APScheduler jobs
│   └── tests/
│
├── api/                           # HTTP interface (optional)
│   ├── __init__.py
│   ├── main.py                   # FastAPI app
│   ├── routes/
│   │   ├── health.py
│   │   ├── predictions.py
│   │   ├── metrics.py
│   │   └── admin.py
│   └── tests/
│
├── alembic/                       # Database migrations
│   ├── versions/
│   └── env.py
│
├── config/                        # Configuration files
│   ├── default.yaml
│   ├── production.yaml
│   └── test.yaml
│
├── tests/                         # Integration tests
│   ├── integration/
│   └── e2e/
│
├── scripts/                       # Utility scripts
│   ├── backup_db.sh
│   ├── restore_db.sh
│   └── run_backtest.py
│
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .ruff.toml
└── README.md
```

---

## 🔧 Service Design Pattern

### **Base Service Template**

```python
# services/base_service.py

from abc import ABC, abstractmethod
from common.logging import get_logger
from common.metrics import MetricsCollector
from common.database import Database

class BaseService(ABC):
    """Base class for all services"""
    
    def __init__(self, config: dict, db: Database):
        self.config = config
        self.db = db
        self.logger = get_logger(self.__class__.__name__)
        self.metrics = MetricsCollector(self.__class__.__name__)
    
    @abstractmethod
    def health_check(self) -> bool:
        """Check if service is healthy"""
        pass
    
    def get_metrics(self) -> dict:
        """Get service metrics"""
        return self.metrics.get_all()
```

### **Example Service Implementation**

```python
# services/noise_filter/service.py

from datetime import datetime
from services.base_service import BaseService
from .repository import FilteredMoveRepository
from .models import FilteredMove, NoiseFilterConfig

class NoiseFilterService(BaseService):
    """
    Independent service for filtering market noise.
    Owns: filtered_moves table
    Reads: prices_raw table
    """
    
    def __init__(self, config: NoiseFilterConfig, db: Database):
        super().__init__(config, db)
        self.repo = FilteredMoveRepository(db)
    
    # Public interface
    def filter_moves(
        self, 
        symbol: str, 
        start: datetime,
        end: datetime
    ) -> list[FilteredMove]:
        """
        Main entry point - filters noise from price data.
        Can be called directly or via API.
        """
        try:
            self.metrics.increment("filter_requests")
            self.logger.info("Filtering moves", extra={
                "symbol": symbol,
                "start": start,
                "end": end
            })
            
            # 1. Fetch raw data
            raw_data = self.repo.get_raw_prices(symbol, start, end)
            
            # 2. Validate
            self._validate_data(raw_data)
            
            # 3. Apply filters
            filtered = self._apply_filters(raw_data)
            
            # 4. Persist
            self.repo.save_filtered_moves(filtered)
            
            self.metrics.increment("filter_success")
            self.logger.info("Filtering complete", extra={
                "filtered_count": len(filtered)
            })
            
            return filtered
            
        except Exception as e:
            self.logger.error("Filter failed", extra={"error": str(e)})
            self.metrics.increment("filter_errors")
            raise
    
    def health_check(self) -> bool:
        """Check if service is healthy"""
        try:
            return self.repo.health_check()
        except:
            return False
    
    # Private methods
    def _validate_data(self, data): ...
    def _apply_filters(self, data): ...
```

---

## 🔄 Service Communication

### **Orchestrator Pattern**

```python
# orchestrator/prediction_pipeline.py

from common.database import Database
from services.noise_filter.service import NoiseFilterService
from services.breakout.service import BreakoutService
from services.momentum.service import MomentumService
from services.market_regime.service import MarketRegimeService
from services.confidence_engine.service import ConfidenceEngine
from services.risk_management.service import RiskManagementService

class PredictionPipeline:
    """
    Orchestrates all services to generate predictions.
    This is the main entry point for the system.
    """
    
    def __init__(self, db: Database, config: dict):
        # Initialize all services
        self.noise_filter = NoiseFilterService(config['noise_filter'], db)
        self.breakout = BreakoutService(config['breakout'], db)
        self.momentum = MomentumService(config['momentum'], db)
        self.market_regime = MarketRegimeService(config['market_regime'], db)
        self.confidence = ConfidenceEngine(config['confidence'], db)
        self.risk = RiskManagementService(config['risk'], db)
        
        self.logger = get_logger(__name__)
    
    def generate_prediction(self, symbol: str) -> Prediction:
        """
        Main prediction pipeline.
        Coordinates all services to generate a prediction.
        """
        try:
            self.logger.info("Starting prediction", extra={"symbol": symbol})
            
            # 1. Filter noise
            filtered_data = self.noise_filter.filter_moves(symbol, ...)
            
            # 2. Generate signals (parallel)
            breakout_signal = self.breakout.detect(symbol, ...)
            momentum_signal = self.momentum.detect(symbol, ...)
            
            # 3. Get market regime
            regime = self.market_regime.get_current_regime(symbol)
            
            # 4. Calculate confidence
            prediction = self.confidence.calculate_confidence(
                signals=[breakout_signal, momentum_signal],
                regime=regime
            )
            
            # 5. Apply risk filters
            if not self.risk.should_trade(prediction):
                prediction.action = "HOLD"
                prediction.reason = "Risk filter rejected"
            
            self.logger.info("Prediction complete", extra={
                "symbol": symbol,
                "action": prediction.action,
                "confidence": prediction.confidence
            })
            
            return prediction
            
        except Exception as e:
            self.logger.error("Prediction failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            raise
```

---

## 🗄️ Database Strategy

### **Shared Database with Logical Ownership**

```sql
-- Each service owns specific tables
-- But all in same PostgreSQL database

-- Ingestion service owns:
CREATE TABLE prices_raw (...);
CREATE TABLE news_raw (...);

-- Noise filter service owns:
CREATE TABLE filtered_moves (...);

-- Signal services share:
CREATE TABLE signals (
    signal_type VARCHAR(50),  -- 'breakout', 'momentum', 'volume'
    ...
);

-- Market regime service owns:
CREATE TABLE market_regime (...);

-- Confidence engine owns:
CREATE TABLE predictions (...);

-- Performance tracking owns:
CREATE TABLE signal_performance (...);

-- Learning engine owns:
CREATE TABLE signal_weights (...);
```

### **Table Ownership Rules**

1. **Write Access:** Only owning service writes to its tables
2. **Read Access:** Any service can read from any table
3. **Transactions:** Use DB transactions for consistency
4. **Migrations:** Alembic manages all schema changes

---

## 🧪 Testing Strategy

### **Unit Tests (Per Service)**

```python
# services/noise_filter/tests/test_service.py

def test_filter_moves_basic():
    # Arrange
    config = NoiseFilterConfig(threshold=0.5)
    db = MockDatabase()
    service = NoiseFilterService(config, db)
    
    # Act
    result = service.filter_moves("AAPL", start, end)
    
    # Assert
    assert len(result) > 0
    assert all(m.confidence > 0 for m in result)
```

### **Integration Tests (Service + DB)**

```python
# services/noise_filter/tests/test_integration.py

def test_filter_moves_integration(test_db):
    # Use real test database
    service = NoiseFilterService(config, test_db)
    
    # Insert test data
    test_db.insert_raw_prices(test_data)
    
    # Run service
    result = service.filter_moves("AAPL", start, end)
    
    # Verify DB state
    assert test_db.count_filtered_moves() > 0
```

### **End-to-End Tests**

```python
# tests/e2e/test_prediction_pipeline.py

def test_full_prediction_pipeline(test_db):
    pipeline = PredictionPipeline(test_db, config)
    prediction = pipeline.generate_prediction("AAPL")
    
    assert prediction.confidence > 0
    assert prediction.action in ["BUY", "SELL", "HOLD"]
```

---

## 📊 Monitoring & Metrics

### **Per-Service Metrics**

```python
# Each service exposes metrics

@app.get("/metrics")
def get_all_metrics():
    return {
        "noise_filter": noise_filter_service.get_metrics(),
        "breakout": breakout_service.get_metrics(),
        "momentum": momentum_service.get_metrics(),
        "confidence": confidence_service.get_metrics(),
        "risk": risk_service.get_metrics()
    }
```

### **Prometheus Integration**

```python
# common/metrics.py

from prometheus_client import Counter, Histogram

class MetricsCollector:
    def __init__(self, service_name: str):
        self.requests = Counter(
            f'{service_name}_requests_total',
            'Total requests'
        )
        self.errors = Counter(
            f'{service_name}_errors_total',
            'Total errors'
        )
        self.duration = Histogram(
            f'{service_name}_duration_seconds',
            'Request duration'
        )
```

---

## 🚀 Deployment

### **Docker Compose (Single Container)**

```yaml
# docker-compose.yml

version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/stocks
    depends_on:
      - db
      - redis
    restart: always
  
  db:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=stocks
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
  
  redis:
    image: redis:7
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"

volumes:
  postgres_data:
```

---

## 🔄 Migration Path (If Needed)

### **Phase 1: Modular Monolith (Current)**
- All services in one process
- Shared database
- Direct function calls

### **Phase 2: Add API Layer (Optional)**
- Services expose HTTP endpoints
- Still same process
- Can be called remotely

### **Phase 3: Extract Heavy Services (If Needed)**
- Extract ingestion → Separate container
- Extract learning engine → Separate container
- Others stay in monolith

### **Phase 4: Full Microservices (Probably Never)**
- Each service → Separate container
- Separate databases
- Message queue communication

---

## ✅ Benefits of This Architecture

1. **Simple Deployment** - One container, one database
2. **Fast Communication** - No network overhead
3. **ACID Transactions** - Database transactions work
4. **Easy Debugging** - Single process, simple logs
5. **Testable** - Each service tested independently
6. **Maintainable** - Clear boundaries, modular code
7. **Evolvable** - Can extract services later
8. **Cost Effective** - Single server, no orchestration overhead

---

## 🎯 Key Takeaways

- **Services are independent modules**, not separate processes
- **Shared database** for efficiency and consistency
- **Direct function calls** for speed
- **Clear boundaries** for maintainability
- **Can evolve** to microservices if needed
- **90% of benefits, 10% of complexity**
