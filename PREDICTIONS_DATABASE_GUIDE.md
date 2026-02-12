# Predictions from Database - Complete Guide

## Overview
The stock prediction system stores all predictions in a PostgreSQL database. This guide shows you how to access and query predictions.

## Database Schema

### Predictions Table
The `predictions` table contains all generated predictions with the following structure:

```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    action VARCHAR(10) NOT NULL,           -- BUY, SELL, HOLD
    confidence FLOAT NOT NULL,              -- 0.0 to 1.0
    breakout_signal FLOAT,                  -- Signal strength 0-1
    momentum_signal FLOAT,                  -- Signal strength 0-1
    volume_signal FLOAT,                    -- Signal strength 0-1
    regime VARCHAR(20),                     -- Market regime (UPTREND, DOWNTREND, SIDEWAYS)
    regime_multiplier FLOAT,                -- Confidence multiplier based on regime
    reason VARCHAR(500),                    -- Explanation of prediction
    signal_breakdown JSON,                  -- Detailed signal analysis
    predicted_at TIMESTAMP NOT NULL,        -- When prediction was made
    created_at TIMESTAMP DEFAULT NOW()      -- When record was created
);
```

## How to Access Predictions

### Option 1: Via REST API (Recommended for Development)

#### Get Single Prediction
```bash
curl http://localhost:8000/api/predictions/RELIANCE
```

Response:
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

#### Get Batch Predictions
```bash
curl -X POST http://localhost:8000/api/predictions/batch \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["RELIANCE", "TCS", "INFY", "WIPRO", "HDFC"]}'
```

#### Get Prediction Metrics
```bash
curl http://localhost:8000/metrics/predictions
```

Response includes:
- Total predictions generated
- Average confidence
- Prediction distribution by action (BUY/SELL/HOLD)
- Performance statistics

### Option 2: Direct Database Query

#### Setup PostgreSQL Connection
```bash
# Windows
psql -U user -d stock_predictions -h localhost

# Linux/macOS
psql -U user -d stock_predictions -h localhost
```

#### Query All Predictions
```sql
SELECT * FROM predictions 
ORDER BY created_at DESC 
LIMIT 20;
```

#### Query Predictions for Specific Symbol
```sql
SELECT symbol, action, confidence, predicted_at, reason
FROM predictions 
WHERE symbol = 'RELIANCE'
ORDER BY created_at DESC 
LIMIT 10;
```

#### Query High Confidence Predictions
```sql
SELECT symbol, action, confidence, regime, predicted_at
FROM predictions 
WHERE confidence > 0.65
ORDER BY created_at DESC 
LIMIT 20;
```

#### Get Prediction Statistics by Symbol
```sql
SELECT 
    symbol,
    COUNT(*) as total_predictions,
    AVG(confidence) as avg_confidence,
    MAX(confidence) as max_confidence,
    MIN(confidence) as min_confidence,
    SUM(CASE WHEN action = 'BUY' THEN 1 ELSE 0 END) as buy_count,
    SUM(CASE WHEN action = 'SELL' THEN 1 ELSE 0 END) as sell_count,
    SUM(CASE WHEN action = 'HOLD' THEN 1 ELSE 0 END) as hold_count
FROM predictions
GROUP BY symbol
ORDER BY total_predictions DESC;
```

#### Get Predictions by Action
```sql
SELECT 
    action,
    COUNT(*) as count,
    AVG(confidence) as avg_confidence,
    MIN(confidence) as min_confidence,
    MAX(confidence) as max_confidence
FROM predictions
GROUP BY action;
```

#### Get Recent Predictions with Signal Breakdown
```sql
SELECT 
    symbol,
    action,
    confidence,
    breakout_signal,
    momentum_signal,
    volume_signal,
    regime,
    reason,
    predicted_at
FROM predictions
WHERE created_at > NOW() - INTERVAL '1 day'
ORDER BY created_at DESC;
```

### Option 3: Python Script

#### Using SQLAlchemy ORM
```python
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import Prediction

# Setup
engine = create_engine('postgresql://user:password@localhost:5432/stock_predictions')
Session = sessionmaker(bind=engine)
db = Session()

# Get all predictions
all_predictions = db.query(Prediction).order_by(desc(Prediction.created_at)).all()

# Get predictions for symbol
reliance_preds = db.query(Prediction).filter(
    Prediction.symbol == 'RELIANCE'
).order_by(desc(Prediction.created_at)).limit(10).all()

# Get high confidence predictions
high_conf = db.query(Prediction).filter(
    Prediction.confidence > 0.65
).order_by(desc(Prediction.created_at)).all()

# Print results
for pred in high_conf:
    print(f"{pred.symbol}: {pred.action} ({pred.confidence:.2%})")
    print(f"  Reason: {pred.reason}")
    print(f"  Regime: {pred.regime}")
    print()
```

#### Using requests library (API)
```python
import requests
import json

# Get single prediction
response = requests.get('http://localhost:8000/api/predictions/RELIANCE')
prediction = response.json()
print(f"Action: {prediction['action']}, Confidence: {prediction['confidence']:.2%}")

# Get batch predictions
response = requests.post(
    'http://localhost:8000/api/predictions/batch',
    json={'symbols': ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC']}
)
predictions = response.json()

for symbol, pred in predictions.items():
    print(f"{symbol}: {pred['action']} ({pred['confidence']:.2%})")

# Get metrics
response = requests.get('http://localhost:8000/metrics/predictions')
metrics = response.json()
print(f"Total predictions: {metrics['total_predictions']}")
print(f"Average confidence: {metrics['average_confidence']:.2%}")
```

## Sample Prediction Data

### Example 1: Strong Buy Signal
```json
{
  "id": 1,
  "symbol": "RELIANCE",
  "action": "BUY",
  "confidence": 0.78,
  "breakout_signal": 0.85,
  "momentum_signal": 0.72,
  "volume_signal": 0.68,
  "regime": "UPTREND",
  "regime_multiplier": 1.2,
  "reason": "Strong breakout with volume confirmation and positive momentum",
  "signal_breakdown": {
    "breakout": {
      "strength": 0.85,
      "touches": 3,
      "breakout_level": 2850.50
    },
    "momentum": {
      "rsi": 68,
      "macd_signal": "bullish",
      "adx": 35
    },
    "volume": {
      "spike_ratio": 2.3,
      "volume_confirmed": true
    }
  },
  "predicted_at": "2024-01-15T14:30:00+05:30",
  "created_at": "2024-01-15T14:30:05+05:30"
}
```

### Example 2: Weak Hold Signal
```json
{
  "id": 2,
  "symbol": "TCS",
  "action": "HOLD",
  "confidence": 0.52,
  "breakout_signal": 0.45,
  "momentum_signal": 0.55,
  "volume_signal": 0.50,
  "regime": "SIDEWAYS",
  "regime_multiplier": 0.8,
  "reason": "Mixed signals in sideways market - waiting for clearer direction",
  "signal_breakdown": {
    "breakout": {
      "strength": 0.45,
      "touches": 1,
      "breakout_level": null
    },
    "momentum": {
      "rsi": 50,
      "macd_signal": "neutral",
      "adx": 20
    },
    "volume": {
      "spike_ratio": 1.1,
      "volume_confirmed": false
    }
  },
  "predicted_at": "2024-01-15T14:35:00+05:30",
  "created_at": "2024-01-15T14:35:05+05:30"
}
```

## Accessing via Dashboards

### Sprint 14 - Monitoring Dashboard
- URL: `http://localhost:8000/dashboards/dashboard_sprint14.html`
- Shows real-time prediction metrics
- Click any metric to inspect raw data

### Sprint 15 - Analysis Dashboard
- URL: `http://localhost:8000/dashboards/dashboard_sprint15.html`
- Shows executive-level analysis
- Click metrics to see calculation details

### Metrics Inspector
- URL: `http://localhost:8000/dashboards/metrics_inspector.html`
- Popup showing detailed metric calculations
- Displays raw counters and API responses

## Key Metrics Available

### Prediction Metrics
- Total predictions generated
- Average confidence level
- Distribution by action (BUY/SELL/HOLD)
- Confidence percentiles

### Signal Metrics
- Breakout signal strength
- Momentum signal strength
- Volume signal strength
- Signal weights and contributions

### Performance Metrics
- Win rate
- Profit factor
- Average trade duration
- Risk-adjusted returns

## Database Connection Details

```
Type: PostgreSQL
Host: localhost
Port: 5432
Database: stock_predictions
User: user
Password: password
```

## Troubleshooting

### Connection Failed
If you get "connection refused" error:
1. Ensure PostgreSQL is running
2. Check credentials in `.env` file
3. Verify database exists: `createdb stock_predictions`

### No Predictions Found
If queries return empty results:
1. Start the server: `python main.py`
2. Wait for scheduler to run (every 5 minutes during market hours)
3. Or manually trigger: `curl -X POST http://localhost:8000/metrics/test/simulate-activity`

### API Not Responding
If API endpoints return errors:
1. Check server is running: `python main.py`
2. Verify port 8000 is available
3. Check logs for errors

## Next Steps

1. **Start the server**: `python main.py`
2. **Query predictions**: Use any of the methods above
3. **View dashboards**: Open browser to `http://localhost:8000/dashboards/`
4. **Inspect metrics**: Click any metric on dashboards to see details
5. **Analyze data**: Use SQL queries or Python scripts for custom analysis

## Related Files

- `models.py` - Database schema definitions
- `prediction_pipeline.py` - Prediction generation logic
- `metrics_routes.py` - API endpoints for metrics
- `query_predictions_api.py` - Script to query via API
- `PREDICTIONS_GUIDE.py` - Interactive guide (this file)
