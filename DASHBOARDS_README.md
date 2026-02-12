# Predictions Dashboards - User Guide

## Available Dashboards

### 1. **predictions_dashboard.html** (Static with Sample Data)
- **Location**: `dashboards/predictions_dashboard.html`
- **URL**: `http://localhost:8000/dashboards/predictions_dashboard.html`
- **Features**:
  - Pre-loaded with sample Nifty 50 predictions
  - Grid and Table view modes
  - Filter by action (BUY/SELL/HOLD)
  - Filter by confidence level
  - Real-time statistics
  - Detailed signal breakdown
  - Market regime analysis

### 2. **predictions_live_dashboard.html** (Dynamic with Real Data)
- **Location**: `dashboards/predictions_live_dashboard.html`
- **URL**: `http://localhost:8000/dashboards/predictions_live_dashboard.html`
- **Features**:
  - Fetches live predictions from API
  - Same features as static dashboard
  - Updates with real data from server

---

## Quick Start

### Step 1: Start the Server
```bash
python main.py
```

### Step 2: View the Dashboard
Open in browser:
- **Static Dashboard**: `http://localhost:8000/dashboards/predictions_dashboard.html`
- **Live Dashboard**: `http://localhost:8000/dashboards/predictions_live_dashboard.html`

### Step 3: Interact with Dashboard
- Switch between Grid and Table views
- Filter by action (BUY/SELL/HOLD)
- Adjust confidence threshold
- Click refresh to reload data

---

## Dashboard Features

### Statistics Panel
Shows real-time metrics:
- **Total Predictions**: Number of predictions displayed
- **Buy Signals**: Count of BUY predictions
- **Sell Signals**: Count of SELL predictions
- **Hold Signals**: Count of HOLD predictions
- **Avg Confidence**: Average confidence level across all predictions

### Grid View
Card-based layout showing:
- Stock symbol and action
- Confidence level with visual bar
- Signal strengths (Breakout, Momentum, Volume)
- Market regime and multiplier
- Prediction reason
- Detailed signal breakdown:
  - Breakout touches
  - RSI value
  - MACD signal
  - ADX value
  - Volume spike ratio
- Prediction timestamp

### Table View
Tabular layout showing:
- Symbol
- Action (BUY/SELL/HOLD)
- Confidence percentage
- Individual signal strengths
- Market regime
- Regime multiplier
- Prediction reason

### Filters
- **Action Filter**: Show only BUY, SELL, or HOLD predictions
- **Confidence Filter**: Show predictions above minimum confidence threshold
- **Refresh Button**: Reload data from server

---

## Data Structure

Each prediction includes:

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
      "breakout_level": 2850.5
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

---

## Nifty 50 Stocks Covered

1. RELIANCE - Reliance Industries
2. TCS - Tata Consultancy Services
3. INFY - Infosys
4. WIPRO - Wipro
5. HDFC - HDFC Bank
6. ICICIBANK - ICICI Bank
7. SBIN - State Bank of India
8. MARUTI - Maruti Suzuki
9. BAJAJFINSV - Bajaj Finserv
10. LT - Larsen & Toubro

---

## Generating Live Dashboard

To generate a live dashboard with real predictions from the API:

```bash
# Start the server first
python main.py

# In another terminal, generate the dashboard
python generate_predictions_dashboard.py
```

This will:
1. Fetch predictions from the API
2. Generate `predictions_live_dashboard.html`
3. Display the URL to open in browser

---

## Color Coding

### Action Badges
- **BUY**: Green background (#d4edda)
- **SELL**: Red background (#f8d7da)
- **HOLD**: Yellow background (#fff3cd)

### Confidence Bars
- Gradient from purple to violet
- Width represents confidence percentage
- Longer bar = higher confidence

---

## Signal Interpretation

### Confidence Levels
- **0.0 - 0.35**: Low confidence (SELL signal)
- **0.35 - 0.65**: Medium confidence (HOLD signal)
- **0.65 - 1.0**: High confidence (BUY signal)

### Signal Strengths (0-1)
- **0.0 - 0.33**: Weak signal
- **0.33 - 0.66**: Moderate signal
- **0.66 - 1.0**: Strong signal

### Market Regimes
- **UPTREND**: Market moving up (multiplier > 1.0)
- **DOWNTREND**: Market moving down (multiplier > 1.0)
- **SIDEWAYS**: Market consolidating (multiplier < 1.0)

---

## Troubleshooting

### Dashboard Not Loading
1. Ensure server is running: `python main.py`
2. Check URL is correct
3. Clear browser cache (Ctrl+Shift+Delete)
4. Try different browser

### No Data Showing
1. For static dashboard: Data is pre-loaded, should show immediately
2. For live dashboard: Ensure server is running and API is responding
3. Check browser console for errors (F12)

### API Connection Error
1. Verify server is running on port 8000
2. Check firewall settings
3. Verify database is accessible
4. Check server logs for errors

---

## Customization

### Modify Sample Data
Edit `predictions_dashboard.html`:
- Find `const samplePredictions = [...]`
- Update prediction objects with your data
- Save and refresh browser

### Change Colors
Edit CSS in dashboard HTML:
- `.action.buy` - BUY color
- `.action.sell` - SELL color
- `.action.hold` - HOLD color
- `.confidence-fill` - Confidence bar color

### Add More Stocks
Edit `generate_predictions_dashboard.py`:
- Update symbols list in `fetch_predictions()`
- Add more stocks to Nifty 50 list

---

## API Integration

The live dashboard fetches data from:
```
POST /api/predictions/batch
```

Request:
```json
{
  "symbols": ["RELIANCE", "TCS", "INFY", ...]
}
```

Response:
```json
[
  {
    "symbol": "RELIANCE",
    "action": "BUY",
    "confidence": 0.78,
    ...
  }
]
```

---

## Performance Tips

- **Grid View**: Better for visual analysis (default)
- **Table View**: Better for data comparison
- **Filters**: Use to reduce number of cards displayed
- **Refresh**: Only when you need latest data

---

## Related Files

- `main.py` - Server with API endpoints
- `prediction_pipeline.py` - Prediction generation
- `metrics_routes.py` - API endpoints
- `generate_predictions_dashboard.py` - Dashboard generator
- `models.py` - Database schema

---

## Next Steps

1. Open dashboard in browser
2. Explore different views and filters
3. Check individual predictions for details
4. Use data for trading decisions
5. Monitor predictions over time

---

**Questions?** Check the main documentation or run `python PREDICTIONS_GUIDE.py`
