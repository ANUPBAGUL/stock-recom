# Metrics Integration - Developer Quick Reference

## Quick Start

### Import Metrics Collector
```python
from services.system_metrics_collector import get_metrics_collector

metrics = get_metrics_collector()
```

### Record Operations

```python
# Record a prediction
metrics.record_prediction(confidence=0.75)

# Record a signal detection
metrics.record_signal()

# Record data processing
metrics.record_data_processed(count=100)

# Record an error
metrics.record_error()

# Record operation latency
metrics.record_latency(latency_ms=125)

# Record a trade
metrics.record_trade(winning=True)

# Record prediction approval
metrics.record_approval(approved=True)

# Record learning adjustment
metrics.record_weight_adjustment(positive=True)
```

## Service Integration Examples

### Signal Detection Service
```python
def detect(self, symbol: str) -> Signal | None:
    try:
        metrics = get_metrics_collector()
        
        # ... detection logic ...
        
        if signal_detected:
            metrics.record_signal()
            return signal
        
        return None
    except Exception as e:
        metrics.record_error()
        raise
```

### Risk Management Service
```python
def validate_prediction(self, prediction: dict) -> bool:
    metrics = get_metrics_collector()
    
    is_valid = self._validate(prediction)
    
    if is_valid:
        metrics.record_approval(approved=True)
    else:
        metrics.record_approval(approved=False)
    
    return is_valid
```

### Data Processing Service
```python
def process_data(self, data: list) -> dict:
    metrics = get_metrics_collector()
    
    # ... processing logic ...
    
    metrics.record_data_processed(count=len(data))
    return result
```

### Prediction Service
```python
def generate_prediction(self, symbol: str) -> dict:
    start = time.time()
    metrics = get_metrics_collector()
    
    try:
        # ... prediction logic ...
        
        confidence = 0.75
        metrics.record_prediction(confidence)
        metrics.record_latency((time.time() - start) * 1000)
        
        return prediction
    except Exception as e:
        metrics.record_error()
        raise
```

## Available Metrics Methods

| Method | Purpose | Example |
|--------|---------|---------|
| `record_prediction(confidence)` | Track predictions | `metrics.record_prediction(0.75)` |
| `record_signal()` | Track signal detection | `metrics.record_signal()` |
| `record_data_processed(count)` | Track data ingestion | `metrics.record_data_processed(100)` |
| `record_error()` | Track errors | `metrics.record_error()` |
| `record_latency(ms)` | Track operation timing | `metrics.record_latency(125)` |
| `record_trade(winning)` | Track trade execution | `metrics.record_trade(True)` |
| `record_approval(approved)` | Track approvals | `metrics.record_approval(True)` |
| `record_weight_adjustment(positive)` | Track learning | `metrics.record_weight_adjustment(True)` |
| `set_service_health(name, healthy)` | Update service status | `metrics.set_service_health("ingestion", True)` |

## Metrics Endpoints

All metrics are exposed via REST API:

```
GET /metrics/health              # System status
GET /metrics/predictions         # Prediction metrics
GET /metrics/risk                # Risk metrics
GET /metrics/learning            # Learning metrics
GET /metrics/performance         # Performance metrics
GET /metrics/data-pipeline       # Pipeline metrics
GET /metrics/services            # All services status
GET /metrics/service/{name}      # Specific service
```

## Dashboard Access

- **Monitoring**: `http://localhost:8000/dashboards/dashboard_sprint14.html`
- **Analysis**: `http://localhost:8000/dashboards/dashboard_sprint15.html`

Both dashboards refresh every 5 seconds with live metrics.

## Thread Safety

All metrics operations are thread-safe. You can call them from multiple threads without synchronization:

```python
# Safe to call from multiple threads
metrics.record_prediction(0.75)
metrics.record_signal()
metrics.record_error()
```

## Performance Impact

- Minimal CPU overhead (<1%)
- Memory usage: <5MB
- API response time: <100ms
- No database writes (in-memory only)

## Best Practices

1. **Always record errors**
   ```python
   try:
       # ... operation ...
   except Exception as e:
       metrics.record_error()
       raise
   ```

2. **Record latency for critical operations**
   ```python
   start = time.time()
   # ... operation ...
   metrics.record_latency((time.time() - start) * 1000)
   ```

3. **Record counts for batch operations**
   ```python
   processed = process_batch(items)
   metrics.record_data_processed(count=len(processed))
   ```

4. **Use approval tracking for validations**
   ```python
   is_valid = validate(data)
   metrics.record_approval(approved=is_valid)
   ```

## Testing

Simulate activity for testing:

```bash
curl -X POST http://localhost:8000/metrics/test/simulate-activity
```

This will:
- Record a prediction
- Record a signal
- Process 5 data items
- Record latency
- Record an approval
- Record a weight adjustment

## Troubleshooting

### Metrics not updating?
1. Check if service is calling `get_metrics_collector()`
2. Verify metrics methods are being called
3. Check `/metrics/health` endpoint

### Dashboard showing old data?
1. Hard refresh browser (Ctrl+F5)
2. Check browser console for errors
3. Verify API endpoints are responding

### High latency?
1. Check system load
2. Verify database performance
3. Check network connectivity

## Integration Checklist

- [ ] Import metrics collector
- [ ] Call appropriate `record_*()` methods
- [ ] Test with simulate-activity endpoint
- [ ] Verify metrics in dashboard
- [ ] Monitor for 24 hours
- [ ] Adjust thresholds if needed

## Support

For issues or questions:
1. Check `METRICS_INTEGRATION_COMPLETE.md`
2. Review service examples in this file
3. Check dashboard for real-time status
4. Review API endpoints for raw data
