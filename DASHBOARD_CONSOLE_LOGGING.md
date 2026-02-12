# Dashboard Console Logging Reference

## Overview
Complete list of all console.log and console.error statements in both Sprint 14 and Sprint 15 dashboards.

---

## Sprint 15 Dashboard - Analysis Dashboard

### Console Error Statements

#### 1. Health Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/health`)
    .then(r => r.json())
    .catch(e => (console.error('Health fetch error:', e), {}))
```
**When Triggered:** When `/metrics/health` endpoint fails or times out
**Output:** `Health fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty health data

---

#### 2. Predictions Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/predictions`)
    .then(r => r.json())
    .catch(e => (console.error('Predictions fetch error:', e), {}))
```
**When Triggered:** When `/metrics/predictions` endpoint fails
**Output:** `Predictions fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty predictions data

---

#### 3. Risk Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/risk`)
    .then(r => r.json())
    .catch(e => (console.error('Risk fetch error:', e), {}))
```
**When Triggered:** When `/metrics/risk` endpoint fails
**Output:** `Risk fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty risk data

---

#### 4. Learning Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/learning`)
    .then(r => r.json())
    .catch(e => (console.error('Learning fetch error:', e), {}))
```
**When Triggered:** When `/metrics/learning` endpoint fails
**Output:** `Learning fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty learning data

---

#### 5. Performance Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/performance`)
    .then(r => r.json())
    .catch(e => (console.error('Performance fetch error:', e), {}))
```
**When Triggered:** When `/metrics/performance` endpoint fails
**Output:** `Performance fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty performance data

---

#### 6. Data Pipeline Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/data-pipeline`)
    .then(r => r.json())
    .catch(e => (console.error('Data pipeline fetch error:', e), {}))
```
**When Triggered:** When `/metrics/data-pipeline` endpoint fails
**Output:** `Data pipeline fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty pipeline data

---

#### 7. Signals Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/signals`)
    .then(r => r.json())
    .catch(e => (console.error('Signals fetch error:', e), {}))
```
**When Triggered:** When `/metrics/signals` endpoint fails
**Output:** `Signals fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty signals data

---

#### 8. General Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
catch (e) {
    console.error('Fetch error:', e);
    updateConnectionStatus(false);
}
```
**When Triggered:** When Promise.all() fails or unexpected error occurs
**Output:** `Fetch error: [Error object]`
**Severity:** ERROR
**Action:** Connection status set to disconnected

---

#### 9. Simulate Activity Error
**Location:** Initial load section
**Code:**
```javascript
fetch(`${API_BASE}/metrics/test/simulate-activity`, {method: 'POST'})
    .then(r => r.json())
    .catch(e => console.error('Simulate error:', e))
```
**When Triggered:** When `/metrics/test/simulate-activity` endpoint fails
**Output:** `Simulate error: [Error object]`
**Severity:** ERROR
**Action:** Simulation skipped, dashboard loads with existing metrics

---

### Console Log Statements

#### None
Sprint 15 dashboard uses only `console.error()` for error logging. No informational `console.log()` statements.

---

## Sprint 14 Dashboard - Monitoring Dashboard

### Console Error Statements

#### 1. Health Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/health`)
    .then(r => r.json())
    .catch(e => (console.error('Health fetch error:', e), {}))
```
**When Triggered:** When `/metrics/health` endpoint fails
**Output:** `Health fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty health data

---

#### 2. Data Pipeline Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/data-pipeline`)
    .then(r => r.json())
    .catch(e => (console.error('Pipeline fetch error:', e), {}))
```
**When Triggered:** When `/metrics/data-pipeline` endpoint fails
**Output:** `Pipeline fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty pipeline data

---

#### 3. Services Metrics Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
fetch(`${API_BASE}/metrics/services`)
    .then(r => r.json())
    .catch(e => (console.error('Services fetch error:', e), {}))
```
**When Triggered:** When `/metrics/services` endpoint fails
**Output:** `Services fetch error: [Error object]`
**Severity:** ERROR
**Action:** Dashboard continues with empty services data

---

#### 4. General Fetch Error
**Location:** `fetchAllMetrics()` function
**Code:**
```javascript
catch (e) {
    console.error('Fetch error:', e);
    updateConnectionStatus(false);
}
```
**When Triggered:** When Promise.all() fails or unexpected error occurs
**Output:** `Fetch error: [Error object]`
**Severity:** ERROR
**Action:** Connection status set to disconnected

---

### Console Log Statements

#### None
Sprint 14 dashboard uses only `console.error()` for error logging. No informational `console.log()` statements.

---

## Summary Table

| Dashboard | Total Consoles | Error Logs | Info Logs | Warning Logs |
|-----------|----------------|-----------|-----------|--------------|
| Sprint 15 | 9 | 9 | 0 | 0 |
| Sprint 14 | 4 | 4 | 0 | 0 |
| **Total** | **13** | **13** | **0** | **0** |

---

## Console Error Categories

### Fetch Errors (11 total)
- Health fetch error (Sprint 15 & 14)
- Predictions fetch error (Sprint 15)
- Risk fetch error (Sprint 15)
- Learning fetch error (Sprint 15)
- Performance fetch error (Sprint 15)
- Data pipeline fetch error (Sprint 15 & 14)
- Signals fetch error (Sprint 15)
- Services fetch error (Sprint 14)
- General fetch error (Sprint 15 & 14)
- Simulate activity error (Sprint 15)

### Error Handling Pattern

All fetch errors follow the same pattern:
```javascript
fetch(endpoint)
    .then(r => r.json())
    .catch(e => (console.error('Error message:', e), {}))
```

**Pattern Benefits:**
- Logs error to console for debugging
- Returns empty object `{}` to prevent crashes
- Dashboard continues with graceful degradation
- Connection status updated if critical

---

## Debugging Guide

### How to View Console Logs

1. **Open Browser Developer Tools:**
   - Chrome/Edge: `F12` or `Ctrl+Shift+I`
   - Firefox: `F12` or `Ctrl+Shift+I`
   - Safari: `Cmd+Option+I`

2. **Navigate to Console Tab**

3. **Filter by Error Level:**
   - Click "Errors" to show only errors
   - Click "All" to show all messages

### Common Error Scenarios

#### Scenario 1: API Server Down
**Console Output:**
```
Health fetch error: TypeError: Failed to fetch
Pipeline fetch error: TypeError: Failed to fetch
Services fetch error: TypeError: Failed to fetch
Fetch error: TypeError: Failed to fetch
```
**Action:** Check if API server is running on `localhost:8000`

#### Scenario 2: Network Timeout
**Console Output:**
```
Health fetch error: AbortError: The operation was aborted
Predictions fetch error: AbortError: The operation was aborted
```
**Action:** Check network connectivity and API response time

#### Scenario 3: Invalid JSON Response
**Console Output:**
```
Health fetch error: SyntaxError: Unexpected token < in JSON at position 0
```
**Action:** Check API endpoint returns valid JSON (not HTML error page)

#### Scenario 4: CORS Error
**Console Output:**
```
Health fetch error: TypeError: Failed to fetch
(with CORS error in Network tab)
```
**Action:** Check API CORS configuration

---

## Performance Monitoring

### Fetch Timing
Each fetch operation includes:
- Network request time
- JSON parsing time
- DOM update time

**To Monitor:**
1. Open DevTools → Network tab
2. Refresh dashboard
3. Check response times for each endpoint
4. Look for slow endpoints (>1000ms)

### Refresh Cycle
- Sprint 15: Fetches every 5 seconds
- Sprint 14: Fetches every 5 seconds
- Each fetch includes 7 endpoints (Sprint 15) or 3 endpoints (Sprint 14)

**Expected Behavior:**
- All fetches complete within 5 seconds
- No overlapping requests
- Connection status reflects API availability

---

## Error Recovery

### Automatic Recovery
- Dashboard continues operating with last known metrics
- Retries fetch on next 5-second cycle
- Connection status updates when API recovers

### Manual Recovery
1. Check API server status
2. Verify network connectivity
3. Refresh browser page
4. Check browser console for specific errors

---

## Best Practices for Debugging

### 1. Check Console First
Always check browser console for error messages before investigating API

### 2. Use Network Tab
Monitor actual HTTP requests and responses:
- Status codes (200, 404, 500, etc.)
- Response times
- Response body

### 3. Check API Directly
Test endpoints manually:
```bash
curl http://localhost:8000/metrics/health
curl http://localhost:8000/metrics/predictions
curl http://localhost:8000/metrics/services
```

### 4. Monitor Connection Status
- Green dot = API connected
- Red dot = API disconnected
- Check console for specific endpoint errors

### 5. Verify Data Flow
- Check if metrics are being recorded
- Verify endpoints return actual data (not empty)
- Confirm dashboard updates reflect API data

---

## Future Enhancements

### Recommended Additions
1. **Info Logs:** Log successful fetches for performance monitoring
2. **Warning Logs:** Log slow responses (>1000ms)
3. **Debug Logs:** Log detailed metric values for troubleshooting
4. **Performance Metrics:** Track fetch times and success rates
5. **Error Tracking:** Send errors to monitoring service

### Example Enhancement:
```javascript
async function fetchAllMetrics() {
    const startTime = performance.now();
    try {
        // ... fetch code ...
        const endTime = performance.now();
        console.log(`Fetch completed in ${endTime - startTime}ms`);
    } catch (e) {
        console.error('Fetch error:', e);
    }
}
```

---

## Summary

✅ **Sprint 15:** 9 console error statements across 7 endpoints
✅ **Sprint 14:** 4 console error statements across 3 endpoints
✅ **Total:** 13 error logging points for comprehensive debugging
✅ **Pattern:** Consistent error handling with graceful degradation
✅ **Recovery:** Automatic retry on next 5-second cycle
