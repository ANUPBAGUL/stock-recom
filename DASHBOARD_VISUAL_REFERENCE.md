# Dashboard Visual Reference Guide

## Sprint 14 - Monitoring Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SPRINT 14 MONITORING DASHBOARD                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  [● Connected]                              [HH:MM:SS]              │
│                                             [MM/DD/YYYY]             │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────┐│
│  │ System Status│  │ Error Rate   │  │ Latency P95  │  │Throughput││
│  │     ✅       │  │    0.02%     │  │    125ms     │  │  1,250   ││
│  │ Services:    │  │ % errors     │  │ milliseconds │  │ items/sec││
│  │  10/10       │  │              │  │              │  │          ││
│  │ Uptime:      │  │              │  │              │  │          ││
│  │  99.9%       │  │              │  │              │  │          ││
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────┘│
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                    SERVICE PERFORMANCE                               │
│                                                                       │
│  Ingestion      [████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 95%
│  Noise Filter   [███████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 92%
│  Signals        [██████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 88%
│  Confidence     [███████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 90%
│  Risk Mgmt      [████████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 94%
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                      ACTIVE ALERTS                                   │
│                                                                       │
│  ✅ System Healthy                                                   │
│     All services online and operating normally                       │
│                                                                       │
│  ⚠️  High Latency Detected                                           │
│     P95 latency at 850ms (threshold: 1000ms)                        │
│                                                                       │
│  📊 Data Quality Good                                                │
│     Ingestion success rate: 99.2%                                    │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│  Last updated: HH:MM:SS                                              │
└─────────────────────────────────────────────────────────────────────┘
```

## Sprint 15 - Analysis Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│                    SPRINT 15 ANALYSIS DASHBOARD                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  [● Connected]                              [HH:MM:SS]              │
│                                             [MM/DD/YYYY]             │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────┐│
│  │System Status │  │Performance   │  │Risk Assess   │  │Learning  ││
│  │     ✅       │  │     56%      │  │    0.8%      │  │  +2.1%   ││
│  │ Healthy      │  │ Win Rate     │  │ Daily Loss   │  │ Change   ││
│  │ 10/10 Online │  │ PF: 1.8      │  │ Safe         │  │ Improving││
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────┘│
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                      SIGNAL ANALYSIS                                 │
│                                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │
│  │  Breakout    │  │  Momentum    │  │   Volume     │               │
│  │     40%      │  │     35%      │  │     25%      │               │
│  │ WR: 58%      │  │ WR: 42%      │  │ WR: 51%      │               │
│  │ ↑ Improving  │  │ ↓ Declining  │  │ → Stable     │               │
│  └──────────────┘  └──────────────┘  └──────────────┘               │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                    TOP 5 INSIGHTS                                    │
│                                                                       │
│  1. Signal Performance - Breakout Leading                            │
│     Breakout signals performing best with 58% win rate              │
│                                                                       │
│  2. Risk Alert - Daily Loss Tracking                                 │
│     Daily loss at 0.8% (limit: 2.0%)                                │
│                                                                       │
│  3. Data Quality - Excellent                                         │
│     Ingestion success rate: 99.2%                                    │
│                                                                       │
│  4. Learning Progress - System Improving                             │
│     Performance +2.1% vs yesterday                                   │
│                                                                       │
│  5. Market Regime - Bullish Detected                                 │
│     Trend strength: 0.72, Volatility: Normal                         │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  DATA PIPELINE              │  PERFORMANCE METRICS                   │
│  ─────────────────────────  │  ──────────────────────               │
│  Ingestion: 500/min         │  Sharpe Ratio: 1.2                    │
│  Filter Ratio: 24%          │  Max Drawdown: 18%                    │
│  Signals: 450/min           │  Profit Factor: 1.8                   │
│  Predictions: 500/min       │  Approval Rate: 90%                   │
│                                                                       │
├─────────────────────────────────────────────────────────────────────┤
│  Last updated: HH:MM:SS                                              │
└─────────────────────────────────────────────────────────────────────┘
```

## Metrics Collection Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    METRICS COLLECTION FLOW                           │
└─────────────────────────────────────────────────────────────────────┘

System Operations
    │
    ├─ Prediction Generated
    │  └─ metrics.record_prediction(confidence)
    │     └─ metrics.record_latency(latency_ms)
    │
    ├─ Signal Detected
    │  └─ metrics.record_signal()
    │
    ├─ Data Processed
    │  └─ metrics.record_data_processed(count)
    │
    ├─ Error Occurred
    │  └─ metrics.record_error()
    │
    ├─ Trade Executed
    │  └─ metrics.record_trade(winning)
    │
    ├─ Prediction Approved
    │  └─ metrics.record_approval(approved)
    │
    └─ Weight Adjusted
       └─ metrics.record_weight_adjustment(positive)
           │
           ▼
    SystemMetricsCollector (Thread-Safe)
           │
           ├─ Counters
           │  ├─ predictions_total
           │  ├─ signals_total
           │  ├─ errors_total
           │  ├─ trades_executed
           │  └─ data_items_processed
           │
           ├─ Performance
           │  ├─ total_latency_ms
           │  ├─ error_rate_pct
           │  └─ latency_samples
           │
           ├─ Health
           │  ├─ services_online
           │  └─ service_status
           │
           ├─ Risk
           │  ├─ daily_loss_pct
           │  ├─ approval_rate
           │  └─ predictions_approved/rejected
           │
           └─ Learning
              ├─ performance_change_pct
              ├─ weight_adjustments
              └─ positive/negative_adjustments
                  │
                  ▼
           Metrics API Routes
                  │
                  ├─ /metrics/health
                  ├─ /metrics/predictions
                  ├─ /metrics/risk
                  ├─ /metrics/learning
                  ├─ /metrics/performance
                  └─ /metrics/data-pipeline
                      │
                      ▼
           Dashboard JavaScript (5-sec refresh)
                  │
                  ├─ Fetch all endpoints
                  ├─ Parse JSON responses
                  ├─ Update DOM elements
                  └─ Display real-time data
                      │
                      ▼
           Browser Display
                  │
                  ├─ Sprint 14: Monitoring Dashboard
                  └─ Sprint 15: Analysis Dashboard
```

## Refresh Cycle Timeline

```
Time    Action
────────────────────────────────────────────────────────────────
T+0s    Dashboard loads
        ├─ Fetch /metrics/health
        ├─ Fetch /metrics/predictions
        ├─ Fetch /metrics/risk
        ├─ Fetch /metrics/learning
        ├─ Fetch /metrics/performance
        ├─ Fetch /metrics/data-pipeline
        └─ Update all UI elements

T+1s    Update time display
T+2s    Update time display
T+3s    Update time display
T+4s    Update time display
T+5s    Refresh cycle repeats
        ├─ Fetch all metrics again
        └─ Update all UI elements

T+6s    Update time display
...     (continues every second)
```

## Data Binding Map

### Sprint 14 Dashboard
```
API Endpoint              → UI Element
─────────────────────────────────────────────────────────────
/metrics/health
  ├─ services_online     → #servicesOnline
  └─ uptime_percentage   → #uptime

/metrics/data-pipeline
  ├─ error_rate          → #errorRate
  ├─ latency_p95_ms      → #latencyP95
  └─ throughput_items_sec → #throughput

Service Bars (Dynamic)
  ├─ bar1 (Ingestion)    → #bar1, #bar1-text
  ├─ bar2 (Filter)       → #bar2, #bar2-text
  ├─ bar3 (Signals)      → #bar3, #bar3-text
  ├─ bar4 (Confidence)   → #bar4, #bar4-text
  └─ bar5 (Risk)         → #bar5, #bar5-text

Alerts (Dynamic)
  └─ Generated from health status → #alertsContainer
```

### Sprint 15 Dashboard
```
API Endpoint              → UI Element
─────────────────────────────────────────────────────────────
/metrics/health
  └─ services_online     → #servicesStatus

/metrics/predictions
  ├─ win_rate            → #winRate
  ├─ profit_factor       → #profitFactor
  ├─ sharpe_ratio        → #sharpeRatio
  └─ max_drawdown        → #maxDrawdown

/metrics/risk
  ├─ daily_loss_pct      → #dailyLoss
  └─ approval_rate       → #approvalRate

/metrics/learning
  ├─ performance_change_pct → #performanceChange
  └─ trend               → #learningTrend

Signal Analysis (Static)
  ├─ Breakout            → #breakoutWeight, #breakoutWinrate, #breakoutTrend
  ├─ Momentum            → #momentumWeight, #momentumWinrate, #momentumTrend
  └─ Volume              → #volumeWeight, #volumeWinrate, #volumeTrend

Insights (Dynamic)
  └─ Generated from metrics → #insightsContainer

Data Pipeline (Dynamic)
  ├─ ingestion_rate      → #ingestionRate
  ├─ filter_ratio        → #filterRatio
  ├─ signals_generated   → #signalsRate
  └─ predictions_generated → #predictionsRate
```

## Color Scheme

### Status Indicators
- 🟢 Connected: #4caf50 (Green)
- 🔴 Disconnected: #f44336 (Red)

### Metrics Colors
- Primary: #1e88e5 (Blue) - Sprint 14
- Primary: #4caf50 (Green) - Sprint 15
- Secondary: #ff9800 (Orange) - Warnings
- Critical: #f44336 (Red) - Errors

### Alert Levels
- Info: #1e88e5 (Blue)
- Warning: #ff9800 (Orange)
- Critical: #f44336 (Red)

## Responsive Design

- Desktop: Full layout (1400px max-width)
- Tablet: Responsive grid (2-3 columns)
- Mobile: Single column layout
- All elements scale proportionally
