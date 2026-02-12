# Service Verification Guide

## Step 1: Test Service Directly
```bash
python test_news_service.py
```

Expected output:
```
✅ Connected
✅ Service initialized
✅ Sentiment analyzed
✅ Signal generated
✅ Found X signals for RELIANCE
```

## Step 2: Check Database
```sql
-- Check if signals exist
SELECT COUNT(*) FROM news_signal;

-- View latest signals
SELECT symbol, direction, strength, avg_sentiment, detected_at 
FROM news_signal 
ORDER BY detected_at DESC 
LIMIT 10;
```

## Step 3: Test API Endpoint
```bash
# Test real signals endpoint
curl http://localhost:8000/api/news/signals/latest

# Should return JSON with signals array
```

## Step 4: Open Dashboard
```
http://localhost:8000/dashboards/news_sentiment_indian_market_dashboard.html
```

Expected:
- Status shows "✓ Healthy" (not "⚠️ Test Mode")
- Table populated with real signals
- All columns have data from database
- No error messages

## Troubleshooting

### If test script fails:
1. Check database connection: `python diagnose_service.py`
2. Verify news_raw table has data
3. Check logs for errors

### If API returns empty:
1. Run test script to generate signals
2. Wait for signals to be created
3. Refresh API endpoint

### If dashboard shows test data:
1. Verify signals exist in database
2. Check API endpoint returns data
3. Refresh dashboard page

## Quick Fix Checklist

- [ ] Database connected
- [ ] news_raw table has articles
- [ ] news_signal table exists
- [ ] Test script runs successfully
- [ ] API endpoint returns signals
- [ ] Dashboard shows real data (not test)
- [ ] All columns populated
- [ ] No error messages

## Success Indicators

✅ Service working when:
- Test script completes without errors
- Database has signals
- API returns real data
- Dashboard shows "✓ Healthy"
- All table columns have values
- Status message shows "Loaded from database"
