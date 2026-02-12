# 🎯 HTML Dashboards - Quick Reference

## 📊 Access URLs

### **Sprint 14 - Monitoring Dashboard**
```
http://localhost:8000/static/dashboard_sprint14.html
```

### **Sprint 15 - Analysis Dashboard**
```
http://localhost:8000/static/dashboard_sprint15.html
```

---

## 🚀 Quick Start (3 Steps)

### **1. Start Application**
```bash
docker-compose up -d
```

### **2. Open Browser**
- Sprint 14: `http://localhost:8000/static/dashboard_sprint14.html`
- Sprint 15: `http://localhost:8000/static/dashboard_sprint15.html`

### **3. View Dashboards**
- Real-time metrics update every 30 seconds
- Click "🔄 Refresh Now" for manual refresh

---

## 📋 What You'll See

### **Sprint 14 Dashboard**
```
┌─────────────────────────────────────────┐
│ 📊 Sprint 14 - Monitoring Dashboard     │
├─────────────────────────────────────────┤
│                                         │
│ System Status: ✅ Healthy               │
│ Services: 10/10 Online                  │
│ Uptime: 99.9%                           │
│ Error Rate: 0.02%                       │
│ Latency P95: 125ms                      │
│ Throughput: 1,250 items/sec             │
│                                         │
│ Service Performance:                    │
│ ├─ Ingestion: 95%                       │
│ ├─ Noise Filter: 92%                    │
│ ├─ Signals: 88%                         │
│ ├─ Confidence: 90%                      │
│ └─ Risk Mgmt: 94%                       │
│                                         │
│ Active Alerts:                          │
│ ✅ System Healthy                       │
│ ⚠️ High Latency Detected                │
│ 📊 Data Quality Good                    │
│                                         │
└─────────────────────────────────────────┘
```

### **Sprint 15 Dashboard**
```
┌─────────────────────────────────────────┐
│ 📈 Sprint 15 - Analysis Dashboard       │
├─────────────────────────────────────────┤
│                                         │
│ System Status: ✅ Healthy               │
│ Performance (24h): 56% Win Rate         │
│ Risk Assessment: 0.8% Daily Loss        │
│ Learning Engine: +2.1% Improvement      │
│                                         │
│ Signal Analysis:                        │
│ ├─ Breakout: 40% (↑ Improving)          │
│ ├─ Momentum: 35% (↓ Declining)          │
│ └─ Volume: 25% (→ Stable)               │
│                                         │
│ Top 5 Insights:                         │
│ 1. Signal Performance - Breakout Best   │
│ 2. Risk Alert - Daily Loss Tracking     │
│ 3. Data Quality - Excellent             │
│ 4. Learning Progress - Improving        │
│ 5. Market Regime - Bullish Detected     │
│                                         │
│ Data Pipeline:                          │
│ ├─ Ingestion: 500/min                   │
│ ├─ Filter Ratio: 24%                    │
│ ├─ Signals: 450/min                     │
│ └─ Predictions: 500/min                 │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🔗 API Endpoints

### **Get Dashboard List**
```bash
curl http://localhost:8000/dashboards
```

### **Get Sprint 14 Metrics**
```bash
curl http://localhost:8000/metrics/health
curl http://localhost:8000/metrics/services
curl http://localhost:8000/metrics/prometheus
```

### **Get Sprint 15 Analysis**
```bash
curl http://localhost:8000/metrics/analysis/dashboard
```

---

## 🎨 Dashboard Colors

### **Sprint 14**
- Primary: Blue (#1e88e5)
- Background: Dark (#0f1419)
- Accent: Light Gray (#e0e0e0)

### **Sprint 15**
- Primary: Green (#4caf50)
- Background: Dark (#0f1419)
- Accent: Light Gray (#e0e0e0)

---

## ⚙️ Features

### **Sprint 14 - Monitoring**
- ✅ Real-time system health
- ✅ Service performance tracking
- ✅ Error rate monitoring
- ✅ Latency tracking
- ✅ Data throughput visualization
- ✅ Active alerts display
- ✅ Auto-refresh every 30s

### **Sprint 15 - Analysis**
- ✅ Executive insights
- ✅ Performance metrics
- ✅ Risk assessment
- ✅ Signal analysis
- ✅ Actionable recommendations
- ✅ Learning progress tracking
- ✅ Auto-refresh every 30s

---

## 🔄 Auto-Refresh

Both dashboards auto-refresh every 30 seconds:
- Fetches latest data
- Updates all metrics
- Maintains scroll position
- No page reload

**Manual Refresh:** Click "🔄 Refresh Now" button

---

## 📱 Browser Support

- ✅ Chrome/Chromium
- ✅ Firefox
- ✅ Safari
- ✅ Edge
- ✅ Mobile browsers

---

## 🐛 Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| Dashboard not loading | Check if app is running: `docker-compose ps` |
| Data not updating | Verify API: `curl http://localhost:8000/metrics/health` |
| Styling issues | Clear cache: Ctrl+Shift+Delete, then Ctrl+Shift+R |
| Slow loading | Check network tab (F12) for failed requests |

---

## 📊 File Locations

```
static/
├── dashboard_sprint14.html    (8KB)
└── dashboard_sprint15.html    (10KB)
```

---

## 🎯 Common Tasks

### **Monitor System Health**
→ Open Sprint 14 Dashboard

### **Get Insights & Recommendations**
→ Open Sprint 15 Dashboard

### **Check Service Status**
→ Sprint 14 Dashboard → Service Performance section

### **Review Performance Metrics**
→ Sprint 15 Dashboard → Performance Metrics section

### **View Active Alerts**
→ Sprint 14 Dashboard → Active Alerts section

### **Get Actionable Recommendations**
→ Sprint 15 Dashboard → Top 5 Insights section

---

## ✅ Status

- ✅ Sprint 14 Dashboard: Ready
- ✅ Sprint 15 Dashboard: Ready
- ✅ Static file serving: Configured
- ✅ Auto-refresh: Enabled
- ✅ API endpoints: Active

---

## 🚀 Next Steps

1. Start app: `docker-compose up -d`
2. Open Sprint 14: http://localhost:8000/static/dashboard_sprint14.html
3. Open Sprint 15: http://localhost:8000/static/dashboard_sprint15.html
4. Monitor system in real-time
5. Follow recommendations from Sprint 15

---

**Ready to use! 🎉**
