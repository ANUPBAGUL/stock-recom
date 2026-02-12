# 🚀 Sprint 14 Quick Reference - Monitoring & Dashboards

## 📊 System Overview

**Monitoring Stack:**
- Prometheus (metrics collection)
- Grafana (visualization)
- 7 Dashboards (real-time monitoring)
- 18 Alert Rules (critical areas)

---

## 🎯 Key Metrics

### Service Health
- `stock_prediction_system_health_status` - 1=healthy, 0=unhealthy
- `stock_prediction_system_active_requests` - Current active requests
- `stock_prediction_system_last_execution_timestamp` - Last execution time

### Performance
- `stock_prediction_system_requests_total` - Total requests by status
- `stock_prediction_system_request_duration_seconds` - Request latency
- `stock_prediction_system_errors_total` - Total errors by type

### Data Processing
- `stock_prediction_system_data_processed_total` - Items processed
- `stock_prediction_system_data_errors_total` - Processing errors

---

## 📈 Dashboards

| # | Name | Purpose | Refresh |
|---|------|---------|---------|
| 1 | System Health Overview | Overall status | 30s |
| 2 | Service Performance | Per-service metrics | 30s |
| 3 | Data Processing Pipeline | Data flow tracking | 30s |
| 4 | Prediction Quality | Accuracy metrics | 30s |
| 5 | Risk Management | Risk controls | 30s |
| 6 | Learning Engine | Weight updates | 30s |
| 7 | Alerts & Anomalies | Active alerts | 10s |

---

## 🚨 Alert Rules

### Critical Alerts (Immediate Action)
- **ServiceDown** - System offline >5 min
- **CriticalErrorRate** - Error rate >10%
- **CriticalLatency** - P95 latency >5s
- **HighDailyLoss** - Daily loss >2%
- **CriticalDailyLoss** - Daily loss >3%

### Warning Alerts (Monitor)
- **ServiceUnhealthy** - Health check failed
- **HighErrorRate** - Error rate >5%
- **HighLatency** - P95 latency >1s
- **LowDataThroughput** - <1 item/sec
- **HighDataErrorRate** - Data error >5%
- **LowWinRate** - Win rate <45%
- **LowProfitFactor** - Profit factor <1.0
- **HighDrawdown** - Max drawdown >25%
- **LowApprovalRate** - Approval rate <70%
- **WeightDrift** - Weight change >10%
- **RollbackEvent** - Weights rolled back

---

## 🔗 API Endpoints

```
GET /metrics/prometheus          # Prometheus scrape endpoint
GET /metrics/health              # System health check
GET /metrics/services            # All service metrics
GET /metrics/service/{name}      # Specific service metrics
GET /metrics/predictions         # Prediction quality metrics
GET /metrics/risk                # Risk management metrics
GET /metrics/performance         # Performance tracking metrics
```

---

## 🚀 Quick Start

### Start Monitoring
```bash
docker-compose up -d
```

### Access Dashboards
- **Grafana:** http://localhost:3000 (admin/admin)
- **Prometheus:** http://localhost:9090
- **API Metrics:** http://localhost:8000/metrics/health

### Check System Health
```bash
curl http://localhost:8000/metrics/health
```

### View Prometheus Metrics
```bash
curl http://localhost:8000/metrics/prometheus
```

---

## 📊 Metric Thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| Error Rate | >5% | >10% |
| Latency P95 | >1s | >5s |
| Data Throughput | <1/sec | N/A |
| Data Error Rate | >5% | N/A |
| Win Rate | <45% | N/A |
| Profit Factor | <1.0 | N/A |
| Max Drawdown | >25% | N/A |
| Approval Rate | <70% | N/A |
| Daily Loss | >2% | >3% |
| Weight Change | >10% | N/A |

---

## 🔍 Troubleshooting

### Prometheus Not Scraping
1. Check `prometheus.yml` configuration
2. Verify app is running on port 8000
3. Check `/metrics/prometheus` endpoint
4. Review Prometheus logs

### Grafana Dashboards Not Showing Data
1. Verify Prometheus datasource is configured
2. Check dashboard queries
3. Ensure metrics are being collected
4. Review Grafana logs

### Alerts Not Firing
1. Check alert rules in `monitoring/alert_rules.yml`
2. Verify Prometheus evaluation interval
3. Check alert thresholds
4. Review Prometheus alerts page

---

## 📈 Performance Baseline

| Metric | Target | Warning | Critical |
|--------|--------|---------|----------|
| Requests/sec | 100+ | <50 | <10 |
| Latency P95 | <100ms | >500ms | >1s |
| Error Rate | <1% | >5% | >10% |
| Data Throughput | 1000+/sec | <500/sec | <100/sec |
| Win Rate | >55% | <50% | <45% |
| Profit Factor | >1.5 | <1.2 | <1.0 |
| Sharpe Ratio | >1.0 | >0.5 | <0.5 |
| Max Drawdown | <15% | >20% | >25% |

---

## 🎯 Monitoring Checklist

### Daily
- [ ] Check System Health dashboard
- [ ] Review active alerts
- [ ] Monitor error rates
- [ ] Check data throughput

### Weekly
- [ ] Review prediction quality trends
- [ ] Analyze risk management metrics
- [ ] Check learning engine updates
- [ ] Review performance baseline

### Monthly
- [ ] Analyze long-term trends
- [ ] Tune alert thresholds
- [ ] Review dashboard effectiveness
- [ ] Plan capacity upgrades

---

## 📚 Files Reference

| File | Purpose |
|------|---------|
| common/metrics.py | Metrics collection |
| metrics_routes.py | API endpoints |
| main.py | Application setup |
| prometheus.yml | Prometheus config |
| monitoring/dashboards/*.json | Grafana dashboards |
| monitoring/alert_rules.yml | Alert rules |

---

## 🔐 Security Notes

- Prometheus endpoint is internal only
- Change Grafana admin password in production
- Metrics don't expose sensitive data
- Use network policies to restrict access

---

## 📞 Support

For issues or questions:
1. Check Prometheus targets page
2. Review Grafana datasource configuration
3. Check application logs
4. Verify metrics are being collected

---

**Last Updated:** Sprint 14 Complete  
**Status:** Production Ready ✅
