# Dashboard Builder - Quick Reference

## 7 Dashboards to Build

### 1. Executive Dashboard
- High-level overview for decision makers
- 4 stat cards + 3 charts + top performers table + risk alerts
- 30-second refresh

### 2. Predictions Analysis Dashboard
- Detailed prediction analysis
- Sortable table + filters + details modal
- 5-minute refresh

### 3. News & Sentiment Dashboard
- Track news impact
- Sentiment overview + news feed + sentiment by stock
- 10-minute refresh

### 4. System Health Dashboard
- Monitor system performance
- Service status + performance metrics + logs + resource usage
- 10-second refresh

### 5. Performance Tracking Dashboard
- Track prediction accuracy
- Performance summary + charts + trade history
- 1-minute refresh

### 6. Real-time Monitoring Dashboard
- Live system monitoring
- Live ticker + active signals + market status + alerts
- 5-second refresh

### 7. Data Quality Dashboard
- Monitor data ingestion quality
- Quality metrics + source health + data timeline + alerts
- 5-minute refresh

## Key Features

### All Dashboards Need
- Header with IST time
- Refresh button
- Auto-refresh toggle
- Export to CSV/PDF
- Dark mode toggle
- Responsive design
- Loading states
- Error handling

### Interactive Elements
- Clickable rows
- Sortable tables
- Filterable data
- Searchable lists
- Modal popups
- Tooltips
- Hover effects

### Real-time Features
- Live updates
- Notification badges
- Status indicators
- Animated charts
- Scrolling tickers

## Color Scheme

- Primary: #667eea (Purple)
- Secondary: #764ba2 (Dark Purple)
- Success: #d4edda (Green) - BUY
- Danger: #f8d7da (Red) - SELL
- Warning: #fff3cd (Yellow) - HOLD
- Background: Gradient (667eea → 764ba2)
- Cards: White with shadows

## API Endpoints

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

## Tech Stack

- HTML5 + CSS3 + JavaScript (ES6+)
- Chart.js for visualizations
- No heavy frameworks
- Responsive design
- Real-time updates (WebSocket or polling)

## Implementation Order

### Phase 1 (Week 1)
1. Executive Dashboard
2. Predictions Analysis Dashboard
3. News & Sentiment Dashboard

### Phase 2 (Week 2)
1. System Health Dashboard
2. Performance Tracking Dashboard
3. Real-time Monitoring Dashboard

### Phase 3 (Week 3)
1. Data Quality Dashboard
2. Advanced features
3. Optimization

## File Structure

```
dashboards/
├── executive_dashboard.html
├── predictions_analysis.html
├── news_sentiment.html
├── system_health.html
├── performance_tracking.html
├── realtime_monitor.html
├── data_quality.html
├── styles.css (shared)
├── utils.js (shared)
└── charts.js (shared)
```

## Performance Targets

- Page load: < 2 seconds
- Chart render: < 1 second
- API response: < 500ms
- Mobile responsive: < 768px
- Accessibility: WCAG 2.1 AA

## Success Checklist

- [ ] All 7 dashboards created
- [ ] Real-time updates working
- [ ] All filters working
- [ ] Responsive on all devices
- [ ] Performance targets met
- [ ] API integration complete
- [ ] Error handling implemented
- [ ] Mobile-friendly
- [ ] Accessibility standards met
- [ ] Cross-browser compatible

## Sample Data

### Prediction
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

### News
```json
{
  "symbol": "RELIANCE",
  "title": "Reliance Q3 earnings beat expectations",
  "source": "Reuters",
  "sentiment": 0.8,
  "published_at": "2024-01-15T10:30:00+05:30"
}
```

### Performance
```json
{
  "total_trades": 150,
  "winning_trades": 95,
  "win_rate": 0.633,
  "profit_factor": 2.1,
  "cumulative_pnl": 45000
}
```

## Quick Start

1. Create `/dashboards/` directory
2. Create base HTML template
3. Build each dashboard
4. Test with sample data
5. Integrate APIs
6. Add real-time updates
7. Optimize performance
8. Test on mobile
9. Deploy

---

**Full prompt available in: DASHBOARD_BUILDER_PROMPT.md**
