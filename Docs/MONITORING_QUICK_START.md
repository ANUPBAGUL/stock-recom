# 🚀 Monitoring Quick Start Guide

## What You Get

Real-time dashboards showing:
- ✅ Service health (green/yellow/red)
- ✅ Data processing metrics (items/min)
- ✅ Prediction quality (win rate, profit factor, Sharpe ratio)
- ✅ Risk management (approval rate, rejection reasons)
- ✅ Error rates and latency
- ✅ Alerts for anomalies

---

## 3-Step Implementation

### **Step 1: Add Monitoring to docker-compose.yml** (5 min)

```yaml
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
      - '--storage.tsdb.retention.time=15d'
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
    depends_on:
      - prometheus
    restart: always

volumes:
  prometheus_data:
  grafana_data:
```

### **Step 2: Implement Metrics in Services** (30 min)

```python
# common/metrics.py - Copy from MONITORING_IMPLEMENTATION_GUIDE.md

# services/base_service.py - Add metrics collection
class BaseService:
    def __init__(self, config, db):
        self.metrics = MetricsCollector(self.__class__.__name__.lower())
    
    def _record_operation(self, name, success, latency_ms, data_count=0):
        self.metrics.record_request("success" if success else "error", latency_ms)
        if data_count > 0:
            self.metrics.record_data_processed(data_count)
```

### **Step 3: Add API Endpoints** (10 min)

```python
# api/routes/metrics.py - Copy from MONITORING_IMPLEMENTATION_GUIDE.md

@router.get("/metrics/prometheus")
async def prometheus_metrics():
    return generate_latest(CONTENT_TYPE_LATEST)

@router.get("/metrics/health")
async def health_check(pipeline):
    return {"status": "healthy", "services": {...}}
```

---

## Access Dashboards

After `docker-compose up -d`:

| Service | URL | Credentials |
|---------|-----|-------------|
| Grafana | http://localhost:3000 | admin/admin |
| Prometheus | http://localhost:9090 | - |
| API Health | http://localhost:8000/metrics/health | - |

---

## What Each Dashboard Shows

### **Dashboard 1: System Health**
- Overall system status
- Service health (table)
- Error rate (%)
- Data throughput (items/min)
- Average latency (ms)

### **Dashboard 2: Service Performance**
- Requests/min per service
- Error rate per service
- Latency (p50, p95, p99)
- Data processed per service

### **Dashboard 3: Data Pipeline**
- Ingestion: symbols fetched, API calls
- Noise Filter: raw → filtered ratio
- Signals: breakout/momentum/volume distribution
- Confidence: predictions generated, action distribution
- Risk: approval rate, rejection reasons

### **Dashboard 4: Prediction Quality**
- Win rate (%)
- Profit factor
- Sharpe ratio
- Max drawdown (%)
- Confidence distribution (histogram)
- Signal strength distribution

### **Dashboard 5: Risk Management**
- Predictions approved vs rejected
- Rejection reasons breakdown
- Daily loss tracking
- No-trade zone activations
- High volatility detections

---

## Key Metrics Explained

### **Service Metrics**
- **Requests/min:** How many operations per minute
- **Error Rate:** % of failed operations
- **Latency:** How long operations take (p95 = 95th percentile)
- **Data Processed:** Items processed per minute
- **Health:** 1=healthy, 0=unhealthy

### **Data Pipeline Metrics**
- **Filter Ratio:** filtered_moves / raw_moves (should be 20-30%)
- **Signal Generation:** signals generated per minute
- **Confidence Avg:** average confidence score (0-1)
- **Approval Rate:** % of predictions approved by risk management

### **Prediction Quality Metrics**
- **Win Rate:** % of profitable predictions (target: >50%)
- **Profit Factor:** gross_profit / gross_loss (target: >1.5)
- **Sharpe Ratio:** return / volatility (target: >1.0)
- **Max Drawdown:** largest peak-to-trough decline (target: <20%)

---

## Alert Rules (Automatic)

System automatically alerts when:

| Alert | Threshold | Action |
|-------|-----------|--------|
| Service Down | Health = 0 for 5 min | Critical |
| High Error Rate | >5% for 5 min | Warning |
| High Latency | P95 > 1000ms for 5 min | Warning |
| Low Data Throughput | <100 items/min for 10 min | Warning |
| Low Win Rate | <45% for 1 hour | Warning |
| High Drawdown | >25% for 1 hour | Critical |

---

## Metrics Collection Overhead

- **CPU:** <1% (minimal)
- **Memory:** ~50MB for Prometheus
- **Disk:** ~1GB per week (15-day retention)
- **Network:** Negligible

---

## Files to Create/Update

```
monitoring/
├── prometheus.yml          # Prometheus config
├── alerts.yml              # Alert rules
└── grafana/
    └── provisioning/
        ├── datasources/
        │   └── prometheus.yml
        └── dashboards/
            ├── dashboards.yml
            ├── 01-system-health.json
            ├── 02-service-performance.json
            ├── 03-data-pipeline.json
            ├── 04-prediction-quality.json
            └── 05-risk-management.json

common/
└── metrics.py              # MetricsCollector class

api/routes/
└── metrics.py              # Metrics endpoints

services/
└── base_service.py         # Add metrics collection
```

---

## Integration with Sprint Plan

- **Sprint 0:** Add Prometheus & Grafana to docker-compose.yml
- **Sprint 1:** Implement MetricsCollector in common/metrics.py
- **Sprint 2+:** Each service calls `self.metrics.record_*()`
- **Sprint 6:** Add `/metrics/` API endpoints
- **Sprint 14:** Create Grafana dashboards and alert rules

---

## Troubleshooting

### **Prometheus not scraping metrics**
```bash
# Check Prometheus targets
curl http://localhost:9090/api/v1/targets
```

### **Grafana not showing data**
- Verify Prometheus datasource: http://localhost:3000/datasources
- Check Prometheus is running: http://localhost:9090

### **High memory usage**
- Reduce retention: `--storage.tsdb.retention.time=7d`
- Reduce scrape interval: `scrape_interval: 30s`

### **Metrics not appearing**
- Verify service is exposing metrics: `curl http://localhost:8000/metrics/prometheus`
- Check service is calling `self.metrics.record_*()`

---

## Next Steps

1. Copy monitoring files from MONITORING_IMPLEMENTATION_GUIDE.md
2. Update docker-compose.yml with Prometheus & Grafana
3. Implement MetricsCollector in common/metrics.py
4. Add metrics calls to each service
5. Create API endpoints
6. Start system: `docker-compose up -d`
7. Access Grafana: http://localhost:3000
8. Create dashboards from JSON templates

---

## References

- **Strategy:** [MONITORING_DASHBOARDS_STRATEGY.md](./MONITORING_DASHBOARDS_STRATEGY.md)
- **Implementation:** [MONITORING_IMPLEMENTATION_GUIDE.md](./MONITORING_IMPLEMENTATION_GUIDE.md)
- **Sprint Plan:** [SPRINT_PLAN.md](./SPRINT_PLAN.md) (Sprint 14)

---

**Result: Complete real-time visibility into system behavior, data processing, and prediction quality!**
