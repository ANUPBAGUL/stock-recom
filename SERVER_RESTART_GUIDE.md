# Server Restart Guide

## Quick Start - Restart Server

### Option 1: Using Batch Script (Recommended for Windows)
```bash
restart_server.bat
```

**What it does:**
1. Stops any existing server on port 8000
2. Waits 2 seconds
3. Starts fresh server with Indian market ingestion
4. Logs: "✅ Indian market ingestion scheduler started"

---

### Option 2: Using PowerShell
```powershell
.\restart_server.ps1
```

**What it does:**
1. Stops any existing server on port 8000
2. Waits 2 seconds
3. Starts fresh server with Indian market ingestion
4. Logs: "✅ Indian market ingestion scheduler started"

---

### Option 3: Manual Restart

**Step 1: Stop current server**
- Press `Ctrl+C` in the terminal where server is running

**Step 2: Start fresh server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     ✅ Indian market ingestion scheduler started
```

---

## What Happens After Restart

### Immediately:
✅ Server starts on `http://localhost:8000`
✅ Scheduler initializes
✅ Ingestion service created
✅ Log: "✅ Indian market ingestion scheduler started"

### Every 5 Minutes (During Market Hours 09:15-15:30 IST):
✅ Fetches data from NSE/BSE/Yahoo Finance
✅ Stores in database
✅ Updates metrics
✅ Dashboard refreshes with real data

### Dashboard Access:
```
http://localhost:8000/dashboards/dashboard_sprint15.html
```

---

## Verify Server is Running

### Check Health
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "environment": "development",
  "version": "0.1.0"
}
```

### Check Scheduler Status
```bash
curl http://localhost:8000/metrics/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "services_online": 10,
  "services_total": 10
}
```

### Check Ingestion Progress
```bash
curl http://localhost:8000/metrics/test/verify-metrics
```

**Expected Response (after 5 minutes):**
```json
{
  "predictions_total": 1,
  "signals_total": 3,
  "data_items_processed": 50,
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

---

## Troubleshooting

### Port 8000 Already in Use
```bash
# Kill process on port 8000
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Server Won't Start
1. Check Python is installed: `python --version`
2. Check dependencies: `pip install -r requirements.txt`
3. Check database connection in `.env`
4. Check logs for errors

### No Data Appearing
1. Check if it's market hours (09:15-15:30 IST)
2. Check scheduler logs: `curl http://localhost:8000/metrics/health`
3. Check ingestion: `curl http://localhost:8000/metrics/test/verify-metrics`
4. Check NSE/BSE connection: `python start_indian_market.py`

---

## Files Created

- `restart_server.bat` - Windows batch script
- `restart_server.ps1` - PowerShell script
- `start_indian_market.py` - Test ingestion script

---

## Summary

**To restart server:**
1. Run `restart_server.bat` (Windows)
2. Or run `restart_server.ps1` (PowerShell)
3. Or manually: `Ctrl+C` then `uvicorn main:app --reload`

**Server will automatically:**
- Start scheduler
- Ingest Indian market data every 5 minutes
- Update dashboard with real data
- Log all activity

**System is ready to go!** 🚀
