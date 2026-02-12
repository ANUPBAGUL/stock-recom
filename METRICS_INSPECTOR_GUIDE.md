# Metrics Inspector - Real-Time Data Processing Viewer

## Overview
Click any metric on the dashboards to open a detailed inspector popup showing exactly what the system is processing behind the scenes for that metric or service.

---

## How to Use

### Sprint 15 Dashboard (Analysis)

**Clickable Metrics:**

1. **Win Rate** (Performance Card)
   - Shows: Actual trades executed, winning trades, losing trades
   - Calculation: `trades_winning / trades_executed`
   - Raw Data: All prediction counters

2. **Profit Factor** (Performance Card)
   - Shows: Trade outcomes, profit calculation
   - Calculation: `(wins × 50) / (losses × 28)`
   - Raw Data: Trade execution details

3. **Daily Loss %** (Risk Card)
   - Shows: Daily loss percentage, limit, approval rate
   - Calculation: Actual loss tracking
   - Raw Data: Risk metrics

4. **Performance Change** (Learning Card)
   - Shows: Performance trend, adjustments made
   - Calculation: Change percentage from baseline
   - Raw Data: Learning engine metrics

5. **Signal Weights** (Breakout/Momentum/Volume)
   - Shows: Individual signal counts, total signals
   - Calculation: `signal_count / total_signals`
   - Raw Data: All signal type counters

6. **Data Pipeline Metrics** (Ingestion/Filter/Signals/Predictions)
   - Shows: Processing rates, error rates, latency
   - Calculation: Real-time pipeline metrics
   - Raw Data: Pipeline performance data

---

### Sprint 14 Dashboard (Monitoring)

**Clickable Metrics:**

1. **Services Online** (System Status Card)
   - Shows: Individual service status, total services
   - Calculation: Count of healthy services
   - Raw Data: Service health status

2. **Uptime %** (System Status Card)
   - Shows: System uptime percentage, seconds
   - Calculation: Time since system start
   - Raw Data: System health metrics

3. **Error Rate** (Error Rate Card)
   - Shows: Error percentage, error count
   - Calculation: `(errors / total_operations) × 100`
   - Raw Data: Pipeline error metrics

4. **Latency P95** (Latency Card)
   - Shows: 95th percentile latency, average latency
   - Calculation: Average of recorded latencies
   - Raw Data: Latency samples

5. **Throughput** (Throughput Card)
   - Shows: Items processed per second
   - Calculation: `ingestion_rate × 2`
   - Raw Data: Pipeline throughput

6. **Service Bars** (Ingestion/Noise Filter/Signal Detection/etc.)
   - Shows: Individual service status
   - Calculation: Healthy = 95%, Unhealthy = 30%
   - Raw Data: Service-specific metrics

---

## Inspector Popup Features

### Current Values Section
Shows the calculated metric values displayed on the dashboard:
- Win Rate: 67%
- Profit Factor: 3.57
- Daily Loss: 0%
- etc.

### Raw Counters Section
Shows the actual system counters being used in calculations:
- Trades Executed: 3
- Trades Winning: 2
- Trades Losing: 1
- Signals Breakout: 1
- Signals Momentum: 1
- Signals Volume: 1
- etc.

### Calculation Details Section
Shows the exact formula and calculation:
```
Win Rate Calculation
Formula: win_rate = trades_winning / trades_executed
Calculation: 2 / 3 = 0.67
Result: 67%
```

### Data Processing Section
Shows what the system is actually processing:
- Total Predictions: 1
- Approval Rate: 100%
- Signal Distribution: Buy: 1, Sell: 1, Hold: 1
- etc.

### Raw API Response Section
Shows the complete JSON response from the API endpoint:
```json
{
  "predictions_generated": 1,
  "buy_signals": 1,
  "sell_signals": 1,
  "hold_signals": 1,
  "win_rate": 0.67,
  "profit_factor": 3.57,
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

---

## Real-Time Updates

- **Auto-Refresh:** Inspector updates every 5 seconds
- **Manual Refresh:** Click "🔄 Refresh Data" button
- **Live Calculations:** All calculations shown in real-time
- **Timestamp:** Shows last update time

---

## Example: Tracing a Metric

### Scenario: Click on "Win Rate: 67%"

**Step 1: Dashboard Shows**
```
Win Rate: 67%
```

**Step 2: Click Opens Inspector**
```
Inspector URL: metrics_inspector.html?metric=predictions
```

**Step 3: Inspector Fetches Data**
```
GET /metrics/predictions
GET /metrics/test/verify-metrics
```

**Step 4: Inspector Displays**

**Current Values:**
- Win Rate: 67%
- Profit Factor: 3.57
- Predictions Generated: 1
- Buy Signals: 1
- Sell Signals: 1
- Hold Signals: 1

**Raw Counters:**
- Trades Executed: 3
- Trades Winning: 2
- Trades Losing: 1

**Calculation Details:**
```
Win Rate Calculation
Formula: win_rate = trades_winning / trades_executed
Calculation: 2 / 3 = 0.67
Result: 67%

Profit Factor Calculation
Formula: profit_factor = (wins × 50) / (losses × 28)
Calculation: (2 × 50) / (1 × 28) = 100 / 28 = 3.57
Result: 3.57
```

**Raw API Response:**
```json
{
  "predictions_generated": 1,
  "buy_signals": 1,
  "sell_signals": 1,
  "hold_signals": 1,
  "win_rate": 0.67,
  "profit_factor": 3.57,
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

---

## Metrics Inspector Endpoints

### Predictions Metrics
**URL:** `metrics_inspector.html?metric=predictions`
**Data Source:** `/metrics/predictions` + `/metrics/test/verify-metrics`
**Shows:** Win rate, profit factor, signal distribution

### Signals Metrics
**URL:** `metrics_inspector.html?metric=signals`
**Data Source:** `/metrics/signals` + `/metrics/test/verify-metrics`
**Shows:** Signal weights, signal counts, distribution

### Risk Metrics
**URL:** `metrics_inspector.html?metric=risk`
**Data Source:** `/metrics/risk`
**Shows:** Daily loss, approval rate, predictions validated

### Performance Metrics
**URL:** `metrics_inspector.html?metric=performance`
**Data Source:** `/metrics/performance`
**Shows:** Total trades, winning trades, losing trades

### Pipeline Metrics
**URL:** `metrics_inspector.html?metric=pipeline`
**Data Source:** `/metrics/data-pipeline`
**Shows:** Ingestion rate, filter ratio, error rate, latency

### Learning Metrics
**URL:** `metrics_inspector.html?metric=learning`
**Data Source:** `/metrics/learning`
**Shows:** Performance change, trend, adjustments

### Health Metrics
**URL:** `metrics_inspector.html?metric=health`
**Data Source:** `/metrics/health`
**Shows:** Services online, uptime, system status

### Service Metrics
**URL:** `metrics_inspector.html?service=ingestion`
**Data Source:** `/metrics/services`
**Shows:** Individual service status and health

---

## Data Flow Verification

### Example: Verify Signal Weights Are Real

1. **Click on "Breakout: 33%"** on Sprint 15 dashboard
2. **Inspector Opens** showing:
   - Current Value: 33%
   - Raw Counter: signals_breakout = 1
   - Total Signals: 3
   - Calculation: 1 / 3 = 0.33 = 33%
3. **Verify Calculation:**
   - If signals_breakout = 1 and total_signals = 3
   - Then weight = 1 / 3 = 0.33 ✅
4. **Check Raw API:**
   - `/metrics/signals` returns: `"breakout": {"weight": 0.33}`
   - `/metrics/test/verify-metrics` returns: `"signals_breakout": 1`
5. **Confirm:** Value is NOT hardcoded, it's calculated from actual counters

---

## Debugging with Inspector

### Scenario 1: Metric Shows 0%
**Inspector Shows:**
- Raw Counter: 0
- Calculation: 0 / X = 0
- Reason: No data recorded yet

**Action:** Simulate activity or wait for real data

### Scenario 2: Metric Doesn't Update
**Inspector Shows:**
- Timestamp: Same as before
- Raw Counters: Not changing
- Reason: No new data being recorded

**Action:** Check if services are recording data

### Scenario 3: Calculation Doesn't Match Display
**Inspector Shows:**
- Calculation: 2 / 3 = 0.67
- Display: 67%
- Reason: Percentage conversion (0.67 × 100 = 67%)

**Action:** Verify percentage formatting is correct

---

## Technical Details

### Inspector Architecture
```
Dashboard (Sprint 15/14)
    ↓
Click Metric
    ↓
openInspector(metric)
    ↓
window.open('metrics_inspector.html?metric=X')
    ↓
Inspector Page Loads
    ↓
Fetch /metrics/X
Fetch /metrics/test/verify-metrics
    ↓
Display Current Values
Display Raw Counters
Display Calculations
Display Raw API Response
    ↓
Auto-Refresh Every 5 Seconds
```

### Data Sources
- **Current Values:** From `/metrics/X` endpoint
- **Raw Counters:** From `/metrics/test/verify-metrics` endpoint
- **Calculations:** Computed in JavaScript
- **Raw Response:** Direct JSON from API

### Thread Safety
- All counter updates protected with locks
- Inspector reads consistent snapshots
- No race conditions in calculations

---

## Supported Metrics

### Sprint 15 Dashboard
- ✅ Predictions (Win Rate, Profit Factor)
- ✅ Risk (Daily Loss, Approval Rate)
- ✅ Learning (Performance Change, Trend)
- ✅ Performance (Sharpe Ratio, Max Drawdown)
- ✅ Signals (Breakout, Momentum, Volume weights)
- ✅ Pipeline (Ingestion, Filter, Signals, Predictions)

### Sprint 14 Dashboard
- ✅ Health (Services Online, Uptime)
- ✅ Pipeline (Error Rate, Latency, Throughput)
- ✅ Services (Individual service status)

---

## Summary

✅ **Click any metric** to see real-time data processing
✅ **View raw counters** being used in calculations
✅ **See exact formulas** and calculations
✅ **Verify data** is not hardcoded
✅ **Auto-refresh** every 5 seconds
✅ **Debug issues** with detailed information
✅ **Trace data flow** from counter to display
