# Dashboard Builder Prompt - Stock Prediction System

## System Overview

You are building a comprehensive dashboard system for an autonomous stock prediction system that:
- Ingests data for 10 Nifty 50 Indian stocks (RELIANCE, TCS, INFY, WIPRO, HDFC, ICICIBANK, SBIN, MARUTI, BAJAJFINSV, LT)
- Generates real-time predictions (BUY/SELL/HOLD) with confidence levels
- Collects and analyzes news sentiment
- Tracks system metrics and performance
- Operates during Indian market hours (09:15-15:30 IST)

## Dashboard Requirements

### 1. Main Executive Dashboard
**Purpose:** High-level overview for decision makers
**Location:** `/dashboards/executive_dashboard.html`

**Sections:**
- **Header Stats** (4 cards):
  - Total Predictions Today
  - Win Rate (%)
  - Average Confidence
  - Active Signals

- **Key Metrics** (3 charts):
  - Prediction Distribution (BUY/SELL/HOLD pie chart)
  - Confidence Trend (line chart - last 24 hours)
  - Signal Strength Comparison (bar chart - all stocks)

- **Top Performers** (table):
  - Stock | Action | Confidence | Reason | Timestamp
  - Sorted by confidence (highest first)
  - Click row to see details

- **Risk Alerts** (list):
  - High-risk predictions
  - Conflicting signals
  - Unusual news sentiment

### 2. Predictions Analysis Dashboard
**Purpose:** Detailed prediction analysis
**Location:** `/dashboards/predictions_analysis.html`

**Sections:**
- **Prediction Table** (main):
  - Symbol | Action | Confidence | Breakout | Momentum | Volume | Regime | Multiplier
  - Sortable columns
  - Clickable rows for details
  - Color-coded actions (Green/Red/Yellow)

- **Filters**:
  - Action (BUY/SELL/HOLD)
  - Confidence range (slider)
  - Regime (UPTREND/DOWNTREND/SIDEWAYS)
  - Time range (Last 1h/4h/24h)

- **Details Modal** (on row click):
  - Full prediction details
  - Signal breakdown
  - Technical indicators
  - Market regime analysis
  - Prediction reason

### 3. News & Sentiment Dashboard
**Purpose:** Track news impact on predictions
**Location:** `/dashboards/news_sentiment.html`

**Sections:**
- **Sentiment Overview** (3 cards):
  - Positive News Count
  - Negative News Count
  - Average Sentiment Score

- **News Feed** (scrollable list):
  - Symbol | Title | Source | Sentiment | Date
  - Color-coded sentiment (Green/Red/Yellow)
  - Click to read full article

- **Sentiment by Stock** (table):
  - Symbol | Total News | Avg Sentiment | Positive | Negative | Neutral
  - Sortable

- **Filters**:
  - Symbol
  - Sentiment (Positive/Negative/Neutral)
  - Source
  - Date range

### 4. System Health Dashboard
**Purpose:** Monitor system performance
**Location:** `/dashboards/system_health.html`

**Sections:**
- **Service Status** (status cards):
  - Data Ingestion: ✅/❌
  - Signal Generation: ✅/❌
  - Prediction Engine: ✅/❌
  - News Service: ✅/❌
  - Database: ✅/❌

- **Performance Metrics** (4 cards):
  - Avg Prediction Time (ms)
  - Data Ingestion Rate (items/min)
  - API Response Time (ms)
  - Error Rate (%)

- **System Logs** (scrollable):
  - Timestamp | Service | Level | Message
  - Color-coded by level (INFO/WARNING/ERROR)
  - Search and filter

- **Resource Usage** (charts):
  - CPU Usage (%)
  - Memory Usage (%)
  - Database Connections
  - API Rate Limit Usage

### 5. Performance Tracking Dashboard
**Purpose:** Track prediction accuracy and performance
**Location:** `/dashboards/performance_tracking.html`

**Sections:**
- **Performance Summary** (4 cards):
  - Total Trades
  - Winning Trades
  - Losing Trades
  - Win Rate (%)

- **Performance Charts**:
  - Cumulative P&L (line chart)
  - Win Rate Trend (line chart)
  - Profit Factor (gauge)
  - Risk-Adjusted Returns (gauge)

- **Trade History** (table):
  - Symbol | Entry | Exit | P&L | Duration | Status
  - Sortable and filterable

- **Performance by Stock** (table):
  - Symbol | Trades | Win Rate | Avg P&L | Best Trade | Worst Trade

### 6. Real-time Monitoring Dashboard
**Purpose:** Live system monitoring
**Location:** `/dashboards/realtime_monitor.html`

**Sections:**
- **Live Ticker** (scrolling):
  - Symbol | Current Price | Change | Prediction | Confidence
  - Auto-refresh every 5 seconds

- **Active Signals** (cards):
  - Symbol | Signal Type | Strength | Time
  - Grouped by signal type (Breakout/Momentum/Volume)

- **Market Status**:
  - Current Time (IST)
  - Market Status (Open/Closed)
  - Time to Close
  - Trading Volume

- **Alerts** (notification panel):
  - New high-confidence signals
  - Significant news
  - System alerts
  - Performance milestones

### 7. Data Quality Dashboard
**Purpose:** Monitor data ingestion quality
**Location:** `/dashboards/data_quality.html`

**Sections:**
- **Data Quality Metrics** (4 cards):
  - Data Completeness (%)
  - Data Freshness (minutes old)
  - Duplicate Records
  - Failed Ingestions

- **Source Health** (table):
  - Source | Status | Last Update | Records | Errors
  - Color-coded status

- **Data Timeline** (chart):
  - Data points per hour
  - Missing data periods
  - Error spikes

- **Quality Alerts**:
  - Stale data warnings
  - Missing symbols
  - API failures
  - Data anomalies

## Technical Requirements

### Frontend Stack
- HTML5 + CSS3 + JavaScript (ES6+)
- Chart.js for visualizations
- No external UI frameworks (keep minimal)
- Responsive design (desktop, tablet, mobile)
- Real-time updates via WebSocket or polling

### API Endpoints Needed
```
GET /api/predictions/all
GET /api/predictions/symbol/{symbol}
GET /api/predictions/stats
GET /api/news/all
GET /api/news/sentiment/{symbol}
GET /api/metrics/performance
GET /api/metrics/health
GET /api/metrics/data-quality
GET /api/system/status
GET /api/system/logs
```

### Data Refresh Strategy
- Executive Dashboard: 30 seconds
- Predictions: 5 minutes
- News: 10 minutes
- System Health: 10 seconds
- Performance: 1 minute
- Real-time Monitor: 5 seconds
- Data Quality: 5 minutes

### Color Scheme
- Primary: #667eea (Purple)
- Secondary: #764ba2 (Dark Purple)
- Success: #d4edda (Green) - BUY
- Danger: #f8d7da (Red) - SELL
- Warning: #fff3cd (Yellow) - HOLD
- Background: Linear gradient (667eea → 764ba2)
- Cards: White with shadows

### Responsive Breakpoints
- Desktop: 1200px+
- Tablet: 768px - 1199px
- Mobile: < 768px

## Implementation Phases

### Phase 1: Core Dashboards (Week 1)
1. Executive Dashboard
2. Predictions Analysis Dashboard
3. News & Sentiment Dashboard

### Phase 2: System Dashboards (Week 2)
1. System Health Dashboard
2. Performance Tracking Dashboard
3. Real-time Monitoring Dashboard

### Phase 3: Advanced Features (Week 3)
1. Data Quality Dashboard
2. Custom alerts
3. Export functionality
4. Advanced filtering

## Key Features to Include

### Universal Features (All Dashboards)
- Header with current time (IST)
- Refresh button
- Auto-refresh toggle
- Export to CSV/PDF
- Dark mode toggle
- Responsive design
- Loading states
- Error handling
- Empty states

### Interactive Features
- Clickable rows for details
- Sortable tables
- Filterable data
- Searchable lists
- Expandable sections
- Modal popups
- Tooltips
- Hover effects

### Real-time Features
- Live data updates
- Notification badges
- Status indicators
- Progress bars
- Animated charts
- Scrolling tickers

## Sample Data Structure

### Prediction Data
```json
{
  "symbol": "RELIANCE",
  "action": "BUY",
  "confidence": 0.78,
  "breakout_signal": 0.85,
  "momentum_signal": 0.72,
  "volume_signal": 0.68,
  "regime": "UPTREND",
  "regime_multiplier": 1.2,
  "reason": "Strong breakout with volume confirmation",
  "predicted_at": "2024-01-15T14:30:00+05:30"
}
```

### News Data
```json
{
  "symbol": "RELIANCE",
  "title": "Reliance Q3 earnings beat expectations",
  "description": "...",
  "source": "Reuters",
  "sentiment": 0.8,
  "url": "...",
  "published_at": "2024-01-15T10:30:00+05:30"
}
```

### Performance Data
```json
{
  "total_trades": 150,
  "winning_trades": 95,
  "losing_trades": 55,
  "win_rate": 0.633,
  "profit_factor": 2.1,
  "cumulative_pnl": 45000,
  "avg_trade_duration": "2h 30m"
}
```

## Success Criteria

- [ ] All 7 dashboards created and functional
- [ ] Real-time data updates working
- [ ] All filters and sorting working
- [ ] Responsive design on all devices
- [ ] Performance: Page load < 2 seconds
- [ ] Performance: Chart render < 1 second
- [ ] All API endpoints integrated
- [ ] Error handling implemented
- [ ] Loading states visible
- [ ] Mobile-friendly navigation
- [ ] Accessibility standards met
- [ ] Cross-browser compatibility

## Deliverables

1. **7 HTML Dashboard Files**
   - executive_dashboard.html
   - predictions_analysis.html
   - news_sentiment.html
   - system_health.html
   - performance_tracking.html
   - realtime_monitor.html
   - data_quality.html

2. **Shared Assets**
   - styles.css (common styles)
   - utils.js (common functions)
   - charts.js (chart configurations)

3. **Documentation**
   - DASHBOARD_GUIDE.md (user guide)
   - DASHBOARD_ARCHITECTURE.md (technical architecture)
   - API_INTEGRATION.md (API documentation)

## Notes

- Keep dashboards lightweight (no heavy frameworks)
- Use Chart.js for all visualizations
- Implement proper error handling
- Add loading indicators
- Use IST timezone for all timestamps
- Implement auto-refresh with user control
- Add export functionality
- Make responsive for mobile
- Use consistent color scheme
- Add helpful tooltips
- Implement search/filter on all tables
- Add pagination for large datasets
- Use WebSocket for real-time updates (optional)
- Cache data locally when possible
- Implement proper state management

## Getting Started

1. Create `/dashboards/` directory structure
2. Create base HTML template with common styles
3. Implement each dashboard one by one
4. Test with sample data
5. Integrate with API endpoints
6. Add real-time updates
7. Optimize performance
8. Test on mobile devices
9. Add documentation
10. Deploy to production

---

**This prompt provides a complete blueprint for building a professional, feature-rich dashboard system for the stock prediction platform.**
