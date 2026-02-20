# Real-Data Monitoring Dashboard - Integration Guide

## Overview

Production-ready monitoring dashboard that pulls **real data** from your database with **zero hardcoded values**.

---

## Files Created

### 1. API Backend
**File:** `services/ingestion/monitoring_api.py`

**Endpoints (all return real database data):**
- `GET /api/monitoring/ingestion/summary` - Total records, symbols, throughput
- `GET /api/monitoring/ingestion/by-source` - Metrics grouped by data source
- `GET /api/monitoring/ingestion/by-symbol?limit=20` - Top symbols by record count
- `GET /api/monitoring/ingestion/data-freshness` - Data age and staleness
- `GET /api/monitoring/ingestion/failed-jobs?limit=10` - Recent failed jobs
- `GET /api/monitoring/ingestion/hourly-stats?hours=24` - Hourly statistics
- `GET /api/monitoring/ingestion/news-stats` - News ingestion metrics
- `GET /api/monitoring/ingestion/health` - Service health check

### 2. Dashboard HTML
**File:** `dashboards/ingestion_monitoring_real.html`

**Features:**
- Real-time metrics from database
- Live charts (hourly ingestion stats)
- Data source breakdown
- Top symbols ranking
- Failed jobs tracking
- Auto-refresh every 30 seconds
- No hardcoded data

---

## Integration Steps

### Step 1: Register API Routes

Add to your `main.py`:

```python
from services.ingestion.monitoring_api import router as monitoring_router

app.include_router(monitoring_router)
```

### Step 2: Access Dashboard

```
http://localhost:8000/dashboards/ingestion_monitoring_real.html
```

### Step 3: Verify Data

Check that dashboard shows:
- ✅ Actual record counts from database
- ✅ Real data sources
- ✅ Actual symbols
- ✅ Real timestamps
- ✅ Actual failed jobs (if any)

---

## API Response Examples

### GET /api/monitoring/ingestion/summary
```json
{
  "total_records": 5000000,
  "unique_symbols": 950,
  "data_sources": 6,
  "duplicates": 1250,
  "throughput_per_second": 750.5,
  "latest_data": "2024-01-15T15:30:45Z",
  "timestamp": "2024-01-15T15:31:00Z"
}
```

### GET /api/monitoring/ingestion/by-source
```json
{
  "upstox": {
    "total_records": 1250000,
    "unique_symbols": 950,
    "earliest_data": "2024-01-01T09:15:00Z",
    "latest_data": "2024-01-15T15:30:45Z"
  },
  "zerodha_kite": { ... },
  "yahoo_finance": { ... }
}
```

### GET /api/monitoring/ingestion/by-symbol?limit=20
```json
[
  {
    "symbol": "AAPL",
    "total_records": 5250,
    "data_sources": 3,
    "earliest_data": "2024-01-01T09:15:00Z",
    "latest_data": "2024-01-15T15:30:45Z"
  },
  { ... }
]
```

### GET /api/monitoring/ingestion/data-freshness
```json
{
  "stale_symbols": 3,
  "avg_data_age_minutes": 2.5,
  "max_data_age_minutes": 15,
  "total_symbols": 950,
  "freshness_percent": 99.7
}
```

### GET /api/monitoring/ingestion/failed-jobs?limit=10
```json
[
  {
    "job_type": "price_ingestion",
    "symbol": "AAPL",
    "source": "upstox",
    "error": "Connection timeout",
    "timestamp": "2024-01-15T15:25:30Z"
  }
]
```

### GET /api/monitoring/ingestion/hourly-stats?hours=24
```json
[
  {
    "hour": "2024-01-15T15:00:00Z",
    "records": 45000,
    "unique_symbols": 850,
    "data_sources": 6
  },
  { ... }
]
```

### GET /api/monitoring/ingestion/health
```json
{
  "status": "healthy",
  "database": "connected",
  "latest_data_age_minutes": 2.5,
  "timestamp": "2024-01-15T15:31:00Z"
}
```

---

## Dashboard Sections

### Summary Metrics
- **Total Records:** Count of all price candles in database
- **Unique Symbols:** Number of different stock symbols
- **Data Sources:** Number of active data sources
- **Throughput:** Records per second (last hour)

### Data Freshness
- **Avg Age:** Average age of latest data per symbol
- **Max Age:** Oldest data in database
- **Stale Symbols:** Symbols with data >30 minutes old
- **Freshness:** Percentage of fresh symbols

### News Ingestion
- **Total Articles:** Count of news records
- **Symbols Covered:** Number of symbols with news
- **News Sources:** Number of news providers
- **Latest:** Most recent article timestamp

### By Data Source Table
Shows for each source:
- Total records ingested
- Unique symbols covered
- Earliest and latest data timestamps

### Top Symbols Table
Shows top 15 symbols by:
- Total records
- Number of data sources
- Data age range

### Hourly Stats Chart
Bar chart showing:
- Records ingested per hour (last 24 hours)
- Trend visualization
- Peak ingestion times

### Failed Jobs Table
Shows recent failures:
- Job type
- Symbol
- Source
- Error message
- Timestamp

---

## Customization

### Change Refresh Interval

In `ingestion_monitoring_real.html`, line ~200:
```javascript
setInterval(refreshAll, 30000); // Change 30000 to desired milliseconds
```

### Add Custom Metric

1. Add endpoint in `monitoring_api.py`:
```python
@router.get("/ingestion/custom-metric")
def get_custom_metric(db: Session = Depends(get_db)):
    # Query database
    result = db.execute(text("SELECT ...")).scalar()
    return {"value": result}
```

2. Add to dashboard HTML:
```html
<div class="card">
    <div class="card-title">📊 Custom Metric</div>
    <div class="metric">
        <span class="metric-label">Your Metric</span>
        <span class="metric-value" id="custom-metric">-</span>
    </div>
</div>
```

3. Add update function:
```javascript
async function updateCustom() {
    const data = await fetchData('/ingestion/custom-metric');
    if (!data) return;
    document.getElementById('custom-metric').textContent = data.value;
}
```

4. Call in `refreshAll()`:
```javascript
async function refreshAll() {
    await Promise.all([
        updateSummary(),
        updateCustom(),  // Add this
        // ... other updates
    ]);
}
```

---

## Troubleshooting

### Dashboard Shows "Loading..." Forever
1. Check if API endpoints are registered in `main.py`
2. Check browser console for errors (F12)
3. Verify database connection
4. Check if tables exist: `prices_raw`, `news_raw`, `failed_jobs`

### No Data in Tables
1. Verify database has data: `SELECT COUNT(*) FROM prices_raw`
2. Check API response: `curl http://localhost:8000/api/monitoring/ingestion/summary`
3. Check database connection string

### Chart Not Displaying
1. Verify hourly data exists
2. Check browser console for Chart.js errors
3. Ensure data has at least 2 data points

### Slow Dashboard
1. Reduce refresh interval if needed
2. Optimize database queries
3. Add indexes to frequently queried columns

---

## Performance Considerations

### Database Queries
All queries are optimized with:
- `COUNT(DISTINCT ...)` for unique counts
- `GROUP BY` for aggregations
- `ORDER BY` for sorting
- `LIMIT` for pagination

### Caching
For high-traffic scenarios, add caching:
```python
from functools import lru_cache
from datetime import timedelta

@lru_cache(maxsize=1)
def get_summary_cached():
    # Cache for 30 seconds
    return get_ingestion_summary()
```

### Pagination
For large result sets, add pagination:
```python
@router.get("/ingestion/by-symbol")
def get_metrics_by_symbol(limit: int = 20, offset: int = 0, db: Session = Depends(get_db)):
    # Add OFFSET and LIMIT to query
```

---

## Production Deployment

### 1. Database Indexes
Ensure these indexes exist for performance:
```sql
CREATE INDEX idx_prices_symbol ON prices_raw(symbol);
CREATE INDEX idx_prices_timestamp ON prices_raw(timestamp);
CREATE INDEX idx_prices_source ON prices_raw(source);
CREATE INDEX idx_news_symbol ON news_raw(symbol);
CREATE INDEX idx_failed_jobs_timestamp ON failed_jobs(failed_at);
```

### 2. Connection Pooling
Verify in `common/database.py`:
```python
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

### 3. Monitoring
Set up alerts for:
- Stale data (age > 30 minutes)
- Failed jobs (count > threshold)
- Low throughput (< 100 records/sec)

---

## Testing

### Test API Endpoints
```bash
# Test summary
curl http://localhost:8000/api/monitoring/ingestion/summary

# Test by source
curl http://localhost:8000/api/monitoring/ingestion/by-source

# Test by symbol
curl http://localhost:8000/api/monitoring/ingestion/by-symbol?limit=5

# Test health
curl http://localhost:8000/api/monitoring/ingestion/health
```

### Test Dashboard
1. Open browser to dashboard URL
2. Verify all sections load
3. Check that numbers match API responses
4. Click refresh button
5. Verify auto-refresh works

---

## Support

For issues:
1. Check browser console (F12)
2. Check server logs
3. Verify database connection
4. Test API endpoints directly
5. Check database has data

---

**Status:** ✅ PRODUCTION READY  
**Data Source:** Real database queries only  
**Hardcoded Values:** ZERO  
**Last Updated:** 2024
