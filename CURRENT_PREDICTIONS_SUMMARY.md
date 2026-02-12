# Current Predictions in Database - Summary

## System Status

The stock prediction system is configured to generate predictions for **10 major Indian stocks**:

1. **RELIANCE** - Reliance Industries
2. **TCS** - Tata Consultancy Services
3. **INFY** - Infosys
4. **WIPRO** - Wipro
5. **HDFC** - HDFC Bank
6. **ICICIBANK** - ICICI Bank
7. **SBIN** - State Bank of India
8. **MARUTI** - Maruti Suzuki
9. **BAJAJFINSV** - Bajaj Finserv
10. **LT** - Larsen & Toubro

## How Predictions Are Generated

### Prediction Pipeline
The system generates predictions through a multi-stage pipeline:

1. **Data Ingestion** (Every 5 minutes during market hours)
   - Fetches price data from NSE/BSE
   - Fallback to Yahoo Finance if needed
   - Stores raw price data in database

2. **Signal Generation**
   - **Breakout Signal**: Detects price breakouts from support/resistance
   - **Momentum Signal**: Analyzes RSI, MACD, ADX indicators
   - **Volume Signal**: Detects unusual volume spikes

3. **Confidence Calculation**
   - Combines signals with weights:
     - Breakout: 40%
     - Momentum: 35%
     - Volume: 25%
   - Applies market regime multiplier

4. **Decision Making**
   - BUY: Confidence > 65%
   - SELL: Confidence < 35%
   - HOLD: Confidence 35-65%

## Accessing Current Predictions

### Quick Start (3 Steps)

**Step 1: Start the server**
```bash
python main.py
```

**Step 2: In another terminal, query predictions**
```bash
# Get single prediction
curl http://localhost:8000/api/predictions/RELIANCE

# Get batch predictions
curl -X POST http://localhost:8000/api/predictions/batch \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["RELIANCE", "TCS", "INFY", "WIPRO", "HDFC"]}'

# Get prediction metrics
curl http://localhost:8000/metrics/predictions
```

**Step 3: View dashboards**
- Open: `http://localhost:8000/dashboards/dashboard_sprint14.html`
- Or: `http://localhost:8000/dashboards/dashboard_sprint15.html`

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/predictions/{symbol}` | GET | Get prediction for a symbol |
| `/api/predictions/batch` | POST | Get predictions for multiple symbols |
| `/metrics/predictions` | GET | Get prediction quality metrics |
| `/metrics/signals` | GET | Get signal analysis metrics |
| `/metrics/performance` | GET | Get performance tracking metrics |
| `/metrics/test/verify-metrics` | GET | Verify raw counter values |

### Database Queries

**Get all predictions (most recent first)**
```sql
SELECT symbol, action, confidence, predicted_at 
FROM predictions 
ORDER BY created_at DESC 
LIMIT 20;
```

**Get predictions for specific symbol**
```sql
SELECT * FROM predictions 
WHERE symbol = 'RELIANCE' 
ORDER BY created_at DESC 
LIMIT 10;
```

**Get high confidence predictions**
```sql
SELECT symbol, action, confidence, regime, predicted_at
FROM predictions 
WHERE confidence > 0.65
ORDER BY created_at DESC;
```

**Get prediction statistics**
```sql
SELECT 
    symbol,
    COUNT(*) as total,
    AVG(confidence) as avg_conf,
    SUM(CASE WHEN action = 'BUY' THEN 1 ELSE 0 END) as buys,
    SUM(CASE WHEN action = 'SELL' THEN 1 ELSE 0 END) as sells,
    SUM(CASE WHEN action = 'HOLD' THEN 1 ELSE 0 END) as holds
FROM predictions
GROUP BY symbol
ORDER BY total DESC;
```

## Sample Prediction Response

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

## Prediction Metrics Available

### Via `/metrics/predictions` endpoint:
- `total_predictions` - Total predictions generated
- `average_confidence` - Average confidence level
- `confidence_distribution` - Breakdown by confidence ranges
- `action_distribution` - Count of BUY/SELL/HOLD predictions
- `recent_predictions` - Last 10 predictions

### Via `/metrics/signals` endpoint:
- `breakout_signal_avg` - Average breakout signal strength
- `momentum_signal_avg` - Average momentum signal strength
- `volume_signal_avg` - Average volume signal strength
- `signal_weights` - Current weights for each signal
- `signals_by_type` - Count of each signal type

### Via `/metrics/performance` endpoint:
- `win_rate` - Percentage of winning predictions
- `profit_factor` - Ratio of gains to losses
- `average_trade_duration` - Average holding period
- `risk_adjusted_returns` - Sharpe ratio equivalent

## Data Storage

### Database Tables Related to Predictions

1. **predictions** - Main prediction records
2. **signals** - Individual signal records
3. **market_regime** - Market regime analysis
4. **signal_performance** - Prediction outcomes
5. **prices_raw** - Raw price data
6. **filtered_moves** - Processed price movements

### Database Connection
```
Host: localhost
Port: 5432
Database: stock_predictions
User: user
Password: password
```

## Scheduler Configuration

The system automatically ingests data and generates predictions:

- **Frequency**: Every 5 minutes
- **Market Hours**: 09:15 - 15:30 IST (Indian market hours)
- **Stocks**: 10 major Indian stocks
- **Data Sources**: NSE → BSE → Yahoo Finance

### Scheduler Status
- Auto-starts when server starts
- Runs in background
- Logs all activities

## Dashboards

### Sprint 14 - Monitoring Dashboard
- Real-time system health
- Service status
- Performance metrics
- Clickable metrics for inspection

### Sprint 15 - Analysis Dashboard
- Executive-level insights
- Recommendations
- Performance analysis
- Detailed metric breakdowns

### Metrics Inspector
- Click any metric to inspect
- View raw calculations
- See API responses
- Verify data authenticity

## Troubleshooting

### No predictions showing?
1. Ensure server is running: `python main.py`
2. Wait for scheduler to run (every 5 minutes)
3. Check market hours (09:15-15:30 IST)
4. Manually trigger: `curl -X POST http://localhost:8000/metrics/test/simulate-activity`

### Database connection error?
1. Ensure PostgreSQL is running
2. Check credentials in `.env`
3. Verify database exists
4. Check firewall settings

### API not responding?
1. Check server is running on port 8000
2. Verify no port conflicts
3. Check logs for errors
4. Restart server if needed

## Next Steps

1. **Start the system**: `python main.py`
2. **Query predictions**: Use API endpoints or database queries
3. **View dashboards**: Open browser to `http://localhost:8000/dashboards/`
4. **Analyze data**: Use provided scripts or custom queries
5. **Monitor performance**: Check metrics endpoints regularly

## Related Documentation

- `PREDICTIONS_GUIDE.py` - Interactive guide to accessing predictions
- `PREDICTIONS_DATABASE_GUIDE.md` - Detailed database access guide
- `query_predictions_api.py` - Script to query via API
- `query_predictions.py` - Script to query database directly
- `models.py` - Database schema definitions
- `prediction_pipeline.py` - Prediction generation logic

## Key Files

- `main.py` - Server entry point with scheduler
- `prediction_pipeline.py` - Prediction generation
- `metrics_routes.py` - API endpoints
- `services/system_metrics_collector.py` - Metrics collection
- `dashboards/dashboard_sprint14.html` - Monitoring dashboard
- `dashboards/dashboard_sprint15.html` - Analysis dashboard
- `dashboards/metrics_inspector.html` - Metrics inspector popup
