# 📊 Monitoring & Dashboards Strategy

## Overview

Real-time dashboards for monitoring service health, data processing, and behavior validation using Prometheus + Grafana + custom metrics.

---

## 🏗️ Architecture

```
Services (Prometheus metrics)
    ↓
Prometheus (scrapes every 15s)
    ↓
Grafana (visualizes)
    ↓
Dashboards (real-time monitoring)
```

---

## 📈 Metrics Collection Strategy

### **1. Service-Level Metrics (All Services)**

Every service exposes these via `get_metrics()`:

```python
{
    "service_name": "noise_filter",
    "status": "healthy",
    "requests_total": 1250,
    "requests_success": 1240,
    "requests_error": 10,
    "requests_latency_ms": 125,
    "last_execution": "2024-01-15T10:30:00Z",
    "execution_duration_ms": 1250,
    "data_processed": 1000,
    "data_errors": 5
}
```

### **2. Data Processing Metrics**

Track what each service processes:

```python
# Ingestion Service
{
    "symbols_fetched": 500,
    "symbols_failed": 5,
    "data_points_ingested": 50000,
    "api_calls": 1500,
    "api_failures": 15,
    "fallback_activations": 3,
    "stale_data_detected": 2
}

# Noise Filter Service
{
    "raw_moves_processed": 5000,
    "filtered_moves_output": 1200,
    "filter_ratio": 0.24,
    "confidence_avg": 0.72,
    "confidence_min": 0.15,
    "confidence_max": 0.98
}

# Signal Services
{
    "signals_generated": 450,
    "breakout_signals": 150,
    "momentum_signals": 180,
    "volume_signals": 120,
    "signal_strength_avg": 0.68
}
```

### **3. Behavior Validation Metrics**

Track if services behave correctly:

```python
# Confidence Engine
{
    "predictions_generated": 500,
    "buy_signals": 120,
    "sell_signals": 130,
    "hold_signals": 250,
    "confidence_avg": 0.65,
    "confidence_distribution": {
        "0-0.3": 50,
        "0.3-0.6": 200,
        "0.6-0.9": 200,
        "0.9-1.0": 50
    }
}

# Risk Management
{
    "predictions_validated": 500,
    "predictions_approved": 450,
    "predictions_rejected": 50,
    "rejection_reasons": {
        "high_volatility": 20,
        "poor_reward_risk": 15,
        "no_trade_zone": 10,
        "daily_loss_limit": 5
    }
}

# Performance Tracking
{
    "predictions_tracked": 500,
    "predictions_correct": 280,
    "win_rate": 0.56,
    "profit_factor": 1.8,
    "sharpe_ratio": 1.2,
    "max_drawdown": 0.18
}
```

---

## 🎯 Dashboard Design

### **Dashboard 1: System Health Overview**

**Purpose:** Quick health check of entire system

**Panels:**
- System Status (green/yellow/red)
- Services Health (table: service name, status, uptime, last execution)
- Error Rate (% errors across all services)
- Average Latency (ms)
- Data Throughput (items/min)

### **Dashboard 2: Service Performance**

**Purpose:** Deep dive into individual service performance

**Panels (per service):**
- Requests/min (success vs error)
- Latency (p50, p95, p99)
- Error Rate (%)
- Data Processed (items/min)
- Last Execution Time
- Execution Duration (ms)

### **Dashboard 3: Data Processing Pipeline**

**Purpose:** Track data flow through system

**Panels:**
- Ingestion: Symbols fetched, API calls, failures
- Noise Filter: Raw moves → Filtered moves (ratio)
- Signals: Breakout/Momentum/Volume distribution
- Confidence: Predictions generated, action distribution
- Risk: Approval rate, rejection reasons

### **Dashboard 4: Prediction Quality**

**Purpose:** Monitor prediction accuracy and behavior

**Panels:**
- Win Rate (%)
- Profit Factor
- Sharpe Ratio
- Max Drawdown (%)
- Confidence Distribution (histogram)
- Signal Strength Distribution (histogram)
- Prediction Action Distribution (pie: BUY/SELL/HOLD)

### **Dashboard 5: Risk Management**

**Purpose:** Monitor risk controls

**Panels:**
- Predictions Approved vs Rejected (%)
- Rejection Reasons (breakdown)
- Daily Loss Tracking (% of limit)
- No-Trade Zone Activations
- High Volatility Detections
- Position Sizing Distribution

### **Dashboard 6: Learning Engine**

**Purpose:** Monitor self-learning system

**Panels:**
- Weight Updates (per signal type)
- Weight Changes (% change from previous)
- Performance Before/After Update
- Rollback Events (count, reasons)
- Signal Performance Trends (30-day)

### **Dashboard 7: Alerts & Anomalies**

**Purpose:** Real-time alerts for issues

**Panels:**
- Active Alerts (table: service, issue, severity, time)
- Error Logs (recent errors)
- Anomalies Detected (unusual patterns)
- Service Downtime Events
- Data Quality Issues

---

## 🔧 Implementation

### **Step 1: Add Prometheus Metrics to Services**

```python
# common/metrics.py

from prometheus_client import Counter, Histogram, Gauge
from typing import Dict

class MetricsCollector:
    def __init__(self, service_name: str):
        self.service_name = service_name
        
        # Counters
        self.requests = Counter(
            f'{service_name}_requests_total',
            'Total requests',
            ['status']  # success, error
        )
        self.data_processed = Counter(
            f'{service_name}_data_processed_total',
            'Total data items processed'
        )
        self.data_errors = Counter(
            f'{service_name}_data_errors_total',
            'Total data processing errors'
        )
        
        # Histograms
        self.latency = Histogram(
            f'{service_name}_latency_ms',
            'Request latency in milliseconds',
            buckets=[10, 50, 100, 250, 500, 1000, 2500]
        )
        
        # Gauges
        self.last_execution = Gauge(
            f'{service_name}_last_execution_timestamp',
            'Timestamp of last execution'
        )
        self.health_status = Gauge(
            f'{service_name}_health_status',
            'Health status (1=healthy, 0=unhealthy)'
        )
    
    def record_request(self, status: str, latency_ms: float):
        self.requests.labels(status=status).inc()
        self.latency.observe(latency_ms)
    
    def record_data_processed(self, count: int):
        self.data_processed.inc(count)
    
    def record_data_error(self):
        self.data_errors.inc()
    
    def set_health(self, healthy: bool):
        self.health_status.set(1 if healthy else 0)
    
    def get_all(self) -> Dict:
        """Return all metrics as dict for API endpoint"""
        return {
            "service_name": self.service_name,
            "requests_total": self.requests._value.get(),
            "data_processed": self.data_processed._value.get(),
            "data_errors": self.data_errors._value.get(),
            "health": self.health_status._value.get()
        }
```

### **Step 2: Expose Metrics Endpoint**

```python
# api/routes/metrics.py

from fastapi import APIRouter
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/prometheus")
async def prometheus_metrics():
    """Prometheus scrape endpoint"""
    return generate_latest(CONTENT_TYPE_LATEST)

@router.get("/health")
async def health_check(pipeline):
    """System health check"""
    return {
        "status": "healthy" if pipeline.get_health_status() else "unhealthy",
        "services": pipeline.get_all_service_metrics(),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/services")
async def service_metrics(pipeline):
    """All service metrics"""
    return {
        "ingestion": pipeline.ingestion.get_metrics(),
        "noise_filter": pipeline.noise_filter.get_metrics(),
        "breakout": pipeline.breakout.get_metrics(),
        "momentum": pipeline.momentum.get_metrics(),
        "volume": pipeline.volume.get_metrics(),
        "market_regime": pipeline.market_regime.get_metrics(),
        "confidence": pipeline.confidence.get_metrics(),
        "risk": pipeline.risk.get_metrics(),
        "performance": pipeline.performance.get_metrics(),
        "learning": pipeline.learning.get_metrics()
    }
```

### **Step 3: Docker Compose with Prometheus & Grafana**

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
      - prometheus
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

  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    restart: always

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning:/etc/grafana/provisioning
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
    depends_on:
      - prometheus
    restart: always

volumes:
  postgres_data:
  prometheus_data:
  grafana_data:
```

### **Step 4: Prometheus Configuration**

```yaml
# monitoring/prometheus.yml

global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'stock-prediction-system'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: '/metrics/prometheus'
```

### **Step 5: Grafana Dashboards (JSON)**

Create dashboard JSON files in `monitoring/grafana/dashboards/`:

```json
{
  "dashboard": {
    "title": "System Health Overview",
    "panels": [
      {
        "title": "Services Status",
        "targets": [
          {
            "expr": "stock_prediction_system_health_status"
          }
        ],
        "type": "stat"
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(requests_error_total[5m])"
          }
        ],
        "type": "graph"
      },
      {
        "title": "Data Throughput",
        "targets": [
          {
            "expr": "rate(data_processed_total[5m])"
          }
        ],
        "type": "graph"
      }
    ]
  }
}
```

---

## 📊 Key Metrics to Monitor

### **Per Service:**
- Requests/min (success, error)
- Latency (p50, p95, p99)
- Error rate (%)
- Data processed (items/min)
- Health status (1=healthy, 0=unhealthy)

### **Data Pipeline:**
- Ingestion rate (symbols/min)
- Noise filter ratio (filtered/raw)
- Signal generation rate (signals/min)
- Prediction generation rate (predictions/min)
- Risk approval rate (%)

### **Prediction Quality:**
- Win rate (%)
- Profit factor
- Sharpe ratio
- Max drawdown (%)
- Confidence distribution

### **System Health:**
- Overall uptime (%)
- Service availability (%)
- Database connection pool usage (%)
- Redis memory usage (%)
- API response time (ms)

---

## 🚨 Alert Rules

```yaml
# monitoring/prometheus/alerts.yml

groups:
  - name: stock_prediction_alerts
    rules:
      - alert: ServiceDown
        expr: stock_prediction_system_health_status == 0
        for: 5m
        annotations:
          summary: "Service {{ $labels.service }} is down"
      
      - alert: HighErrorRate
        expr: rate(requests_error_total[5m]) > 0.05
        for: 5m
        annotations:
          summary: "Error rate > 5%"
      
      - alert: HighLatency
        expr: histogram_quantile(0.95, latency_ms) > 1000
        for: 5m
        annotations:
          summary: "P95 latency > 1000ms"
      
      - alert: LowWinRate
        expr: win_rate < 0.45
        for: 1h
        annotations:
          summary: "Win rate dropped below 45%"
      
      - alert: HighDrawdown
        expr: max_drawdown > 0.25
        for: 1h
        annotations:
          summary: "Max drawdown > 25%"
```

---

## 🎯 Monitoring Checklist

### **Real-Time Monitoring:**
- ✅ Service health (green/yellow/red)
- ✅ Request rate and latency
- ✅ Error rate and error logs
- ✅ Data throughput
- ✅ Active alerts

### **Data Quality Monitoring:**
- ✅ Data processed vs expected
- ✅ Filter ratios (noise filter)
- ✅ Signal generation rate
- ✅ Confidence distribution
- ✅ Data anomalies

### **Behavior Validation:**
- ✅ Win rate tracking
- ✅ Profit factor
- ✅ Sharpe ratio
- ✅ Max drawdown
- ✅ Prediction distribution (BUY/SELL/HOLD)

### **Risk Management:**
- ✅ Approval rate
- ✅ Rejection reasons
- ✅ Daily loss tracking
- ✅ No-trade zone activations
- ✅ Position sizing distribution

### **System Health:**
- ✅ Service uptime
- ✅ Database health
- ✅ Redis health
- ✅ API response time
- ✅ Resource usage

---

## 📱 Access Dashboards

- **Grafana:** http://localhost:3000 (admin/admin)
- **Prometheus:** http://localhost:9090
- **API Metrics:** http://localhost:8000/metrics/health
- **Prometheus Metrics:** http://localhost:8000/metrics/prometheus

---

## 🔄 Integration with Sprints

### **Sprint 0:** Add Prometheus & Grafana to docker-compose.yml
### **Sprint 1:** Implement MetricsCollector in common/metrics.py
### **Sprint 2+:** Each service calls `self.metrics.record_*()` in operations
### **Sprint 6:** Add `/metrics/` API endpoints
### **Sprint 14 (New):** Create Grafana dashboards and alert rules

---

## 💡 Best Practices

1. **Minimal Overhead** - Metrics collection should be <1% CPU
2. **Real-Time** - Scrape interval 15s for near real-time monitoring
3. **Retention** - Keep 15 days of metrics data
4. **Alerting** - Alert on anomalies, not just thresholds
5. **Dashboards** - One dashboard per concern (health, data, quality, risk)
6. **Documentation** - Document what each metric means
7. **Testing** - Test metrics collection in unit tests

---

## 🚀 Quick Start

1. Add Prometheus & Grafana to docker-compose.yml
2. Implement MetricsCollector in common/metrics.py
3. Add metrics calls to each service
4. Expose /metrics endpoints in API
5. Create Grafana dashboards
6. Set up alert rules
7. Monitor in real-time

**Result:** Complete visibility into system behavior, data processing, and prediction quality.
