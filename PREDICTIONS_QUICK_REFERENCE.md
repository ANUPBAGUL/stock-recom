# PREDICTIONS - QUICK REFERENCE CARD

## What Predictions Are Available?

The system generates predictions for **10 major Indian stocks**:
- RELIANCE, TCS, INFY, WIPRO, HDFC, ICICIBANK, SBIN, MARUTI, BAJAJFINSV, LT

Each prediction includes:
- **Action**: BUY, SELL, or HOLD
- **Confidence**: 0.0 to 1.0 (higher = more confident)
- **Signals**: Breakout, Momentum, Volume strength
- **Regime**: Market condition (UPTREND, DOWNTREND, SIDEWAYS)
- **Reason**: Explanation of the prediction

---

## 3 Ways to Access Predictions

### 1. REST API (Easiest)

```bash
# Single prediction
curl http://localhost:8000/api/predictions/RELIANCE

# Multiple predictions
curl -X POST http://localhost:8000/api/predictions/batch \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["RELIANCE", "TCS", "INFY"]}'

# Metrics
curl http://localhost:8000/metrics/predictions
```

### 2. Web Dashboards (Visual)

Open in browser:
- `http://localhost:8000/dashboards/dashboard_sprint14.html` (Monitoring)
- `http://localhost:8000/dashboards/dashboard_sprint15.html` (Analysis)

Click any metric to inspect details!

### 3. Database Queries (Advanced)

```sql
-- All predictions
SELECT * FROM predictions ORDER BY created_at DESC LIMIT 20;

-- For specific symbol
SELECT * FROM predictions WHERE symbol = 'RELIANCE' LIMIT 10;

-- High confidence only
SELECT * FROM predictions WHERE confidence > 0.65 LIMIT 20;

-- Statistics
SELECT symbol, COUNT(*), AVG(confidence) FROM predictions GROUP BY symbol;
```

---

## Getting Started (5 Minutes)

### Step 1: Start Server
```bash
python main.py
```

### Step 2: Query Predictions
```bash
# Option A: API
curl http://localhost:8000/api/predictions/RELIANCE

# Option B: Dashboard
# Open http://localhost:8000/dashboards/dashboard_sprint14.html

# Option C: Database
psql -U user -d stock_predictions -h localhost
SELECT * FROM predictions LIMIT 5;
```

### Step 3: View Results
- API returns JSON with prediction details
- Dashboard shows real-time metrics
- Database shows all historical predictions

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

## API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/predictions/{symbol}` | GET | Single prediction |
| `/api/predictions/batch` | POST | Multiple predictions |
| `/metrics/predictions` | GET | Prediction metrics |
| `/metrics/signals` | GET | Signal analysis |
| `/metrics/performance` | GET | Performance stats |

---

## Database Connection

```
Host: localhost
Port: 5432
Database: stock_predictions
User: user
Password: password
```

---

## Prediction Generation

- **Frequency**: Every 5 minutes
- **Market Hours**: 09:15 - 15:30 IST
- **Data Sources**: NSE → BSE → Yahoo Finance
- **Stocks**: 10 major Indian companies

---

## Metrics Available

### Prediction Metrics
- Total predictions generated
- Average confidence level
- Distribution by action (BUY/SELL/HOLD)

### Signal Metrics
- Breakout signal strength
- Momentum signal strength
- Volume signal strength

### Performance Metrics
- Win rate
- Profit factor
- Average trade duration

---

## Python Examples

### Using requests library
```python
import requests

# Get prediction
r = requests.get('http://localhost:8000/api/predictions/RELIANCE')
pred = r.json()
print(f"{pred['symbol']}: {pred['action']} ({pred['confidence']:.0%})")
```

### Using SQLAlchemy
```python
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import Prediction

engine = create_engine('postgresql://user:password@localhost:5432/stock_predictions')
Session = sessionmaker(bind=engine)
db = Session()

preds = db.query(Prediction).order_by(desc(Prediction.created_at)).limit(10).all()
for p in preds:
    print(f"{p.symbol}: {p.action} ({p.confidence:.0%})")
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Connection refused | Start PostgreSQL service |
| No predictions | Wait 5 min or run `/metrics/test/simulate-activity` |
| API not responding | Check server running on port 8000 |
| Database error | Verify credentials in `.env` |

---

## Files Created for You

1. **PREDICTIONS_GUIDE.py** - Interactive guide (run it!)
2. **PREDICTIONS_DATABASE_GUIDE.md** - Detailed database guide
3. **CURRENT_PREDICTIONS_SUMMARY.md** - System overview
4. **query_predictions_api.py** - Query via API script
5. **query_predictions.py** - Query database script

---

## Next Steps

1. Start server: `python main.py`
2. Query predictions using any method above
3. View dashboards at `http://localhost:8000/dashboards/`
4. Click metrics to inspect details
5. Use database queries for custom analysis

---

**Questions?** Check the detailed guides or run `python PREDICTIONS_GUIDE.py`
