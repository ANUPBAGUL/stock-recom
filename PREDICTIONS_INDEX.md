# Predictions Documentation Index

## Quick Answer: What Predictions Are Available?

The system generates predictions for **10 major Indian stocks** (RELIANCE, TCS, INFY, WIPRO, HDFC, ICICIBANK, SBIN, MARUTI, BAJAJFINSV, LT).

Each prediction includes:
- **Action**: BUY, SELL, or HOLD
- **Confidence**: 0.0 to 1.0
- **Signals**: Breakout, Momentum, Volume strength
- **Market Regime**: UPTREND, DOWNTREND, or SIDEWAYS
- **Reason**: Explanation of the prediction

---

## Documentation Files

### 1. **PREDICTIONS_SUMMARY.txt** ⭐ START HERE
   - Quick overview of what predictions are available
   - 4 ways to access predictions
   - Sample prediction data
   - Quick start guide (5 minutes)
   - Troubleshooting tips

### 2. **PREDICTIONS_QUICK_REFERENCE.md**
   - One-page quick reference card
   - 3 ways to access predictions
   - API endpoints summary
   - Python examples
   - Database connection details

### 3. **PREDICTIONS_GUIDE.py** (Interactive)
   - Run: `python PREDICTIONS_GUIDE.py`
   - Shows all available methods
   - API endpoints with examples
   - Sample prediction structure
   - Python code examples
   - Dashboard access guide

### 4. **PREDICTIONS_DATABASE_GUIDE.md**
   - Detailed database access guide
   - SQL query examples
   - Python script examples
   - Database connection details
   - Troubleshooting guide

### 5. **CURRENT_PREDICTIONS_SUMMARY.md**
   - System overview
   - How predictions are generated
   - Scheduler configuration
   - Accessing predictions via API
   - Dashboard information

### 6. **DATABASE_PREDICTIONS_REFERENCE.md**
   - Complete database schema
   - Table definitions
   - Sample data with examples
   - Common SQL queries
   - Data types reference
   - Backup and maintenance

---

## Query Scripts

### 1. **query_predictions_api.py**
   - Query predictions via REST API
   - Fetches metrics from running server
   - Shows prediction metrics, signals, performance

### 2. **query_predictions.py**
   - Query predictions directly from database
   - Requires PostgreSQL connection
   - Shows all prediction details

---

## How to Access Predictions

### Option 1: REST API (Easiest)
```bash
# Start server
python main.py

# Query predictions
curl http://localhost:8000/api/predictions/RELIANCE
```

### Option 2: Web Dashboards (Visual)
```
http://localhost:8000/dashboards/dashboard_sprint14.html
http://localhost:8000/dashboards/dashboard_sprint15.html
```

### Option 3: Database Queries (Advanced)
```bash
psql -U user -d stock_predictions -h localhost
SELECT * FROM predictions LIMIT 10;
```

### Option 4: Python Scripts
```python
import requests
r = requests.get('http://localhost:8000/api/predictions/RELIANCE')
pred = r.json()
print(f"{pred['symbol']}: {pred['action']} ({pred['confidence']:.0%})")
```

---

## Database Connection

```
Type: PostgreSQL
Host: localhost
Port: 5432
Database: stock_predictions
User: user
Password: password
```

---

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/predictions/{symbol}` | GET | Single prediction |
| `/api/predictions/batch` | POST | Multiple predictions |
| `/metrics/predictions` | GET | Prediction metrics |
| `/metrics/signals` | GET | Signal analysis |
| `/metrics/performance` | GET | Performance stats |

---

## Prediction Generation

- **Frequency**: Every 5 minutes
- **Market Hours**: 09:15 - 15:30 IST
- **Data Sources**: NSE → BSE → Yahoo Finance
- **Stocks**: 10 major Indian companies

---

## Sample Prediction

```json
{
  "symbol": "RELIANCE",
  "action": "BUY",
  "confidence": 0.78,
  "timestamp": "2024-01-15T14:30:00+05:30",
  "signals": {
    "breakout": 0.85,
    "momentum": 0.72,
    "volume": 0.68
  }
}
```

---

## Quick Start (5 Minutes)

1. **Start the server**
   ```bash
   python main.py
   ```

2. **Query predictions**
   ```bash
   curl http://localhost:8000/api/predictions/RELIANCE
   ```

3. **View dashboards**
   - Open: `http://localhost:8000/dashboards/dashboard_sprint14.html`

4. **Click metrics to inspect**
   - See raw data and calculations

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No predictions | Start server, wait 5 min, or trigger manually |
| Connection refused | Start PostgreSQL service |
| API not responding | Check server running on port 8000 |
| Database error | Verify credentials in `.env` |

---

## Key Files in System

- `main.py` - Server entry point with scheduler
- `prediction_pipeline.py` - Prediction generation logic
- `metrics_routes.py` - API endpoints
- `models.py` - Database schema
- `services/system_metrics_collector.py` - Metrics collection
- `dashboards/dashboard_sprint14.html` - Monitoring dashboard
- `dashboards/dashboard_sprint15.html` - Analysis dashboard

---

## Next Steps

1. Read **PREDICTIONS_SUMMARY.txt** for overview
2. Run `python PREDICTIONS_GUIDE.py` for interactive guide
3. Start server: `python main.py`
4. Query predictions using any method above
5. View dashboards and click metrics to inspect

---

## Related Documentation

- `INTEGRATION_VERIFICATION.md` - System integration status
- `INDIAN_MARKET_IMPLEMENTATION.md` - Indian market setup
- `SERVER_RESTART_GUIDE.md` - Server restart instructions
- `METRICS_INSPECTOR_GUIDE.md` - Metrics inspection guide

---

**Questions?** Check the relevant guide above or run `python PREDICTIONS_GUIDE.py`
