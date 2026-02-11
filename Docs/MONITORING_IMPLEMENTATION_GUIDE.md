# 🛠️ Monitoring Implementation Guide

## Quick Implementation (Copy-Paste Ready)

### **1. Update docker-compose.yml**

Add these services to your existing docker-compose.yml:

```yaml
  prometheus:
    image: prom/prometheus:latest
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - ./monitoring/alerts.yml:/etc/prometheus/alerts.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--storage.tsdb.retention.time=15d'
    restart: always
    networks:
      - stock-network

  grafana:
    image: grafana/grafana:latest
    ports:
      - "3000:3000"
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/provisioning/datasources:/etc/grafana/provisioning/datasources
      - ./monitoring/grafana/provisioning/dashboards:/etc/grafana/provisioning/dashboards
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - GF_USERS_ALLOW_SIGN_UP=false
      - GF_INSTALL_PLUGINS=grafana-piechart-panel
    depends_on:
      - prometheus
    restart: always
    networks:
      - stock-network

volumes:
  prometheus_data:
  grafana_data:

networks:
  stock-network:
    driver: bridge
```

### **2. Create Prometheus Configuration**

File: `monitoring/prometheus.yml`

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    monitor: 'stock-prediction-system'

alerting:
  alertmanagers:
    - static_configs:
        - targets: []

rule_files:
  - '/etc/prometheus/alerts.yml'

scrape_configs:
  - job_name: 'stock-prediction-system'
    static_configs:
      - targets: ['app:8000']
    metrics_path: '/metrics/prometheus'
    scrape_interval: 15s
    scrape_timeout: 10s
```

### **3. Create Alert Rules**

File: `monitoring/alerts.yml`

```yaml
groups:
  - name: stock_prediction_system
    interval: 30s
    rules:
      # Service Health Alerts
      - alert: ServiceUnhealthy
        expr: stock_prediction_system_health_status == 0
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.service }} is unhealthy"
          description: "Service has been unhealthy for 5 minutes"

      # Error Rate Alerts
      - alert: HighErrorRate
        expr: (rate(requests_error_total[5m]) / rate(requests_total[5m])) > 0.05
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value | humanizePercentage }}"

      # Latency Alerts
      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(latency_ms_bucket[5m])) > 1000
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"
          description: "P95 latency is {{ $value }}ms"

      # Data Processing Alerts
      - alert: LowDataThroughput
        expr: rate(data_processed_total[5m]) < 100
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Low data throughput"
          description: "Processing rate is {{ $value }} items/min"

      # Prediction Quality Alerts
      - alert: LowWinRate
        expr: win_rate < 0.45
        for: 1h
        labels:
          severity: warning
        annotations:
          summary: "Win rate below threshold"
          description: "Current win rate: {{ $value | humanizePercentage }}"

      - alert: HighDrawdown
        expr: max_drawdown > 0.25
        for: 1h
        labels:
          severity: critical
        annotations:
          summary: "High drawdown detected"
          description: "Max drawdown: {{ $value | humanizePercentage }}"

      - alert: LowProfitFactor
        expr: profit_factor < 1.2
        for: 1h
        labels:
          severity: warning
        annotations:
          summary: "Low profit factor"
          description: "Profit factor: {{ $value }}"
```

### **4. Create Grafana Datasource Configuration**

File: `monitoring/grafana/provisioning/datasources/prometheus.yml`

```yaml
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
    editable: true
```

### **5. Create Grafana Dashboard Provisioning**

File: `monitoring/grafana/provisioning/dashboards/dashboards.yml`

```yaml
apiVersion: 1

providers:
  - name: 'Stock Prediction Dashboards'
    orgId: 1
    folder: 'Stock Prediction'
    type: file
    disableDeletion: false
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: /etc/grafana/provisioning/dashboards
```

### **6. Implement MetricsCollector**

File: `common/metrics.py`

```python
from prometheus_client import Counter, Histogram, Gauge, CollectorRegistry
from typing import Dict, Optional
import time

class MetricsCollector:
    """Collects and exposes Prometheus metrics for a service."""
    
    def __init__(self, service_name: str, registry: Optional[CollectorRegistry] = None):
        self.service_name = service_name
        self.registry = registry
        
        # Counters
        self.requests_total = Counter(
            f'{service_name}_requests_total',
            'Total requests',
            ['status'],
            registry=registry
        )
        self.data_processed_total = Counter(
            f'{service_name}_data_processed_total',
            'Total data items processed',
            registry=registry
        )
        self.data_errors_total = Counter(
            f'{service_name}_data_errors_total',
            'Total data processing errors',
            registry=registry
        )
        
        # Histograms
        self.latency_ms = Histogram(
            f'{service_name}_latency_ms',
            'Request latency in milliseconds',
            buckets=[10, 50, 100, 250, 500, 1000, 2500, 5000],
            registry=registry
        )
        
        # Gauges
        self.health_status = Gauge(
            f'{service_name}_health_status',
            'Health status (1=healthy, 0=unhealthy)',
            registry=registry
        )
        self.last_execution_timestamp = Gauge(
            f'{service_name}_last_execution_timestamp',
            'Timestamp of last execution',
            registry=registry
        )
        self.data_processed_gauge = Gauge(
            f'{service_name}_data_processed_gauge',
            'Current data processed count',
            registry=registry
        )
    
    def record_request(self, status: str, latency_ms: float):
        """Record a request with status and latency."""
        self.requests_total.labels(status=status).inc()
        self.latency_ms.observe(latency_ms)
    
    def record_data_processed(self, count: int):
        """Record data items processed."""
        self.data_processed_total.inc(count)
        self.data_processed_gauge.set(count)
    
    def record_data_error(self):
        """Record a data processing error."""
        self.data_errors_total.inc()
    
    def set_health(self, healthy: bool):
        """Set service health status."""
        self.health_status.set(1 if healthy else 0)
    
    def set_last_execution(self, timestamp: float):
        """Set last execution timestamp."""
        self.last_execution_timestamp.set(timestamp)
    
    def get_all(self) -> Dict:
        """Return all metrics as dictionary."""
        return {
            "service_name": self.service_name,
            "health_status": self.health_status._value.get(),
            "requests_total": self.requests_total._metrics[('success',)]._value.get() if ('success',) in self.requests_total._metrics else 0,
            "requests_error": self.requests_total._metrics[('error',)]._value.get() if ('error',) in self.requests_total._metrics else 0,
            "data_processed": self.data_processed_total._value.get(),
            "data_errors": self.data_errors_total._value.get(),
            "last_execution": self.last_execution_timestamp._value.get()
        }
```

### **7. Add Metrics to Base Service**

File: `services/base_service.py`

```python
from common.metrics import MetricsCollector
from common.logging import get_logger
from common.database import Database
import time

class BaseService:
    """Base class for all services with metrics collection."""
    
    def __init__(self, config: dict, db: Database):
        self.config = config
        self.db = db
        self.logger = get_logger(self.__class__.__name__)
        self.metrics = MetricsCollector(self.__class__.__name__.lower())
    
    def _record_operation(self, operation_name: str, success: bool, latency_ms: float, data_count: int = 0):
        """Record operation metrics."""
        status = "success" if success else "error"
        self.metrics.record_request(status, latency_ms)
        
        if data_count > 0:
            self.metrics.record_data_processed(data_count)
        
        if not success:
            self.metrics.record_data_error()
        
        self.logger.info(f"{operation_name} completed", extra={
            "status": status,
            "latency_ms": latency_ms,
            "data_count": data_count
        })
    
    def health_check(self) -> bool:
        """Check if service is healthy."""
        try:
            result = self._health_check_impl()
            self.metrics.set_health(result)
            return result
        except Exception as e:
            self.logger.error("Health check failed", extra={"error": str(e)})
            self.metrics.set_health(False)
            return False
    
    def _health_check_impl(self) -> bool:
        """Override in subclass."""
        return True
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return self.metrics.get_all()
```

### **8. Add Metrics Endpoints to API**

File: `api/routes/metrics.py`

```python
from fastapi import APIRouter, Depends
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from datetime import datetime
from typing import Dict

router = APIRouter(prefix="/metrics", tags=["metrics"])

@router.get("/prometheus")
async def prometheus_metrics():
    """Prometheus scrape endpoint."""
    return generate_latest(CONTENT_TYPE_LATEST)

@router.get("/health")
async def health_check(pipeline = Depends(get_pipeline)) -> Dict:
    """System health check."""
    services_health = {}
    all_healthy = True
    
    for service_name in ['ingestion', 'noise_filter', 'breakout', 'momentum', 'volume', 'market_regime', 'confidence', 'risk']:
        service = getattr(pipeline, service_name, None)
        if service:
            is_healthy = service.health_check()
            services_health[service_name] = {
                "status": "healthy" if is_healthy else "unhealthy",
                "metrics": service.get_metrics()
            }
            all_healthy = all_healthy and is_healthy
    
    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "timestamp": datetime.now().isoformat(),
        "services": services_health
    }

@router.get("/services")
async def service_metrics(pipeline = Depends(get_pipeline)) -> Dict:
    """All service metrics."""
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
        "learning": pipeline.learning.get_metrics(),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/service/{service_name}")
async def service_detail(service_name: str, pipeline = Depends(get_pipeline)) -> Dict:
    """Metrics for specific service."""
    service = getattr(pipeline, service_name, None)
    if not service:
        return {"error": f"Service {service_name} not found"}
    
    return {
        "service": service_name,
        "metrics": service.get_metrics(),
        "health": service.health_check(),
        "timestamp": datetime.now().isoformat()
    }
```

### **9. Example Service Implementation**

File: `services/noise_filter/service.py`

```python
from services.base_service import BaseService
import time

class NoiseFilterService(BaseService):
    """Filter price moves to remove noise."""
    
    def filter_moves(self, symbol: str, start, end):
        """Filter moves with metrics collection."""
        start_time = time.time()
        
        try:
            # Get raw data
            raw_data = self.repo.get_prices(symbol, start, end)
            raw_count = len(raw_data)
            
            # Apply filters
            filtered = self._apply_filters(raw_data)
            filtered_count = len(filtered)
            
            # Record metrics
            latency_ms = (time.time() - start_time) * 1000
            self._record_operation(
                "filter_moves",
                success=True,
                latency_ms=latency_ms,
                data_count=raw_count
            )
            
            self.logger.info("Filtering complete", extra={
                "symbol": symbol,
                "raw_count": raw_count,
                "filtered_count": filtered_count,
                "filter_ratio": filtered_count / raw_count if raw_count > 0 else 0
            })
            
            return filtered
            
        except Exception as e:
            latency_ms = (time.time() - start_time) * 1000
            self._record_operation("filter_moves", success=False, latency_ms=latency_ms)
            self.logger.error("Filter failed", extra={"error": str(e)})
            raise
    
    def _health_check_impl(self) -> bool:
        """Check if service is healthy."""
        try:
            return self.repo.health_check()
        except:
            return False
```

---

## 📊 Dashboard JSON Templates

### **Dashboard 1: System Health Overview**

Create file: `monitoring/grafana/provisioning/dashboards/01-system-health.json`

```json
{
  "dashboard": {
    "title": "System Health Overview",
    "tags": ["stock-prediction"],
    "timezone": "browser",
    "panels": [
      {
        "title": "System Status",
        "type": "stat",
        "targets": [
          {
            "expr": "stock_prediction_system_health_status",
            "legendFormat": "{{ service }}"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "mappings": [
              {
                "type": "value",
                "options": {
                  "1": {"text": "Healthy", "color": "green"},
                  "0": {"text": "Unhealthy", "color": "red"}
                }
              }
            ]
          }
        }
      },
      {
        "title": "Error Rate (5m)",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(requests_error_total[5m])"
          }
        ]
      },
      {
        "title": "Data Throughput (items/min)",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(data_processed_total[5m]) * 60"
          }
        ]
      },
      {
        "title": "Average Latency (ms)",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(latency_ms_sum[5m]) / rate(latency_ms_count[5m])"
          }
        ]
      }
    ]
  }
}
```

### **Dashboard 2: Service Performance**

Create file: `monitoring/grafana/provisioning/dashboards/02-service-performance.json`

```json
{
  "dashboard": {
    "title": "Service Performance",
    "tags": ["stock-prediction"],
    "panels": [
      {
        "title": "Requests per Service",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(requests_total[5m])",
            "legendFormat": "{{ job }}"
          }
        ]
      },
      {
        "title": "Error Rate per Service",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(requests_error_total[5m]) / rate(requests_total[5m])",
            "legendFormat": "{{ job }}"
          }
        ]
      },
      {
        "title": "P95 Latency per Service",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(latency_ms_bucket[5m]))",
            "legendFormat": "{{ job }}"
          }
        ]
      }
    ]
  }
}
```

---

## 🚀 Deployment Steps

1. **Create monitoring directory:**
   ```bash
   mkdir -p monitoring/grafana/provisioning/{datasources,dashboards}
   ```

2. **Copy configuration files:**
   - prometheus.yml → monitoring/
   - alerts.yml → monitoring/
   - datasources.yml → monitoring/grafana/provisioning/datasources/
   - dashboards.yml → monitoring/grafana/provisioning/dashboards/

3. **Update docker-compose.yml** with Prometheus and Grafana services

4. **Implement MetricsCollector** in common/metrics.py

5. **Add metrics endpoints** to api/routes/metrics.py

6. **Update each service** to use metrics collection

7. **Start system:**
   ```bash
   docker-compose up -d
   ```

8. **Access dashboards:**
   - Grafana: http://localhost:3000 (admin/admin)
   - Prometheus: http://localhost:9090
   - API Health: http://localhost:8000/metrics/health

---

## 📋 Monitoring Checklist

- ✅ Prometheus scraping metrics
- ✅ Grafana connected to Prometheus
- ✅ System Health dashboard created
- ✅ Service Performance dashboard created
- ✅ Alert rules configured
- ✅ Metrics endpoints working
- ✅ Real-time monitoring active

**Result:** Complete visibility into system behavior and performance!
