# Indian Market API Connectivity - Corrected Guide

## ⚠️ IMPORTANT CORRECTION

**Alpha Vantage is NOT suitable for Indian market!**

Alpha Vantage provides:
- US stocks (NYSE, NASDAQ)
- International stocks (limited)
- NOT optimized for NSE/BSE

---

## Correct Data Sources for Indian Market

### ✅ **PRIMARY: NSE (National Stock Exchange)**
- **Coverage:** All NSE listed stocks
- **Data:** Real-time, intraday, historical
- **API:** NSE Direct API
- **Cost:** Free
- **Implementation:** `services/ingestion/sources/nse_adapter.py`

**Features:**
- Intraday data (1-minute, 5-minute, 15-minute)
- Historical data
- Volume data
- Market hours: 09:15 - 15:30 IST

**Setup:**
```python
from services.ingestion.sources.nse_adapter import NSEAdapter

adapter = NSEAdapter({})
data = adapter.fetch_prices('RELIANCE', start, end)
```

---

### ✅ **PRIMARY: BSE (Bombay Stock Exchange)**
- **Coverage:** All BSE listed stocks
- **Data:** Real-time, intraday, historical
- **API:** BSE Direct API
- **Cost:** Free
- **Implementation:** `services/ingestion/sources/bse_adapter.py`

**Features:**
- Intraday data
- Historical data
- Volume data
- Market hours: 09:15 - 15:30 IST

**Setup:**
```python
from services.ingestion.sources.bse_adapter import BSEAdapter

adapter = BSEAdapter({})
data = adapter.fetch_prices('RELIANCE', start, end)
```

---

### ✅ **SECONDARY: Yahoo Finance**
- **Coverage:** NSE/BSE stocks (via .NS/.BO suffix)
- **Data:** Historical, daily
- **API:** yfinance library
- **Cost:** Free
- **Implementation:** `services/ingestion/sources/yahoo_finance.py`

**Features:**
- Works with NSE symbols: `RELIANCE.NS`
- Works with BSE symbols: `RELIANCE.BO`
- Daily data (not intraday)
- Fallback source

**Setup:**
```python
from services.ingestion.sources.yahoo_finance import YahooFinanceAdapter

adapter = YahooFinanceAdapter({})
data = adapter.fetch_prices('RELIANCE.NS', start, end)
```

---

### ❌ **NOT SUITABLE: Alpha Vantage**
- ❌ No NSE/BSE support
- ❌ US-focused
- ❌ Limited international coverage
- ❌ Not recommended for Indian market

---

## Current System Configuration

### Data Source Priority (Correct Order)

```python
# For Indian stocks (RELIANCE, TCS, INFY, etc.)
source_order = [
    'nse',           # ✅ Primary - NSE direct
    'bse',           # ✅ Primary - BSE direct
    'yahoo_finance'  # ✅ Fallback - Yahoo Finance
]

# NOT in order:
# 'alpha_vantage'  # ❌ Remove from Indian market flow
```

---

## Recommended Setup for Indian Market

### Step 1: Use NSE as Primary Source
```python
# services/ingestion/service.py
def _is_indian_stock(self, symbol: str) -> bool:
    """Check if symbol is an Indian stock."""
    return symbol.endswith('.NS') or symbol.endswith('.BO')

# For Indian stocks, use NSE/BSE
if self._is_indian_stock(symbol):
    source_order = ['nse', 'bse', 'yahoo_finance']
else:
    source_order = ['yahoo_finance']  # For international stocks
```

### Step 2: Configure NSE Adapter
```python
# .env
NSE_TIMEOUT=10
NSE_RETRY_ATTEMPTS=3
NSE_RATE_LIMIT=100  # requests per minute
```

### Step 3: Configure BSE Adapter
```python
# .env
BSE_TIMEOUT=10
BSE_RETRY_ATTEMPTS=3
BSE_RATE_LIMIT=100  # requests per minute
```

### Step 4: Remove Alpha Vantage from Indian Flow
```python
# services/ingestion/service.py
# Remove or comment out:
# 'alpha_vantage': AlphaVantageAdapter(config.alpha_vantage),

# Keep only:
self.price_sources = {
    'nse': NSEAdapter(config.get('nse', {})),
    'bse': BSEAdapter(config.get('bse', {})),
    'yahoo_finance': YahooFinanceAdapter(config.yahoo),
}
```

---

## API Connectivity Status (Corrected)

### ✅ Ready for Indian Market
- [x] NSE Adapter - Fully implemented
- [x] BSE Adapter - Fully implemented
- [x] Yahoo Finance - Fully implemented
- [x] Circuit breaker - Implemented
- [x] Rate limiter - Implemented
- [x] IST timezone - Implemented
- [x] Market hours validation - Implemented

### ❌ Not Suitable
- [ ] Alpha Vantage - US-focused, skip for Indian market

---

## Data Flow for Indian Market

```
Scheduler (Every 5 minutes, 09:15-15:30 IST)
    ↓
IngestionService.ingest_all_symbols(['RELIANCE', 'TCS', 'INFY', ...])
    ↓
For each symbol:
    ├─ Try NSE Adapter
    │   └─ If success → Return data
    │   └─ If fail → Try next
    ├─ Try BSE Adapter
    │   └─ If success → Return data
    │   └─ If fail → Try next
    └─ Try Yahoo Finance (RELIANCE.NS)
        └─ If success → Return data
        └─ If fail → Log error
    ↓
RawDataRepository.insert_price_candle()
    ↓
Database (prices_raw table)
    ↓
Noise Filter Service
    ↓
Signal Detection Services
    ↓
Metrics Collection
    ↓
Dashboard Display
```

---

## Testing Indian Market APIs

### Test NSE Connection
```python
from services.ingestion.sources.nse_adapter import NSEAdapter

adapter = NSEAdapter({})
is_connected = adapter.test_connection()
print(f"NSE Connected: {is_connected}")

# Fetch real data
data = adapter.fetch_prices('RELIANCE', start, end)
print(f"Fetched {len(data.candles)} candles from NSE")
```

### Test BSE Connection
```python
from services.ingestion.sources.bse_adapter import BSEAdapter

adapter = BSEAdapter({})
is_connected = adapter.test_connection()
print(f"BSE Connected: {is_connected}")

# Fetch real data
data = adapter.fetch_prices('RELIANCE', start, end)
print(f"Fetched {len(data.candles)} candles from BSE")
```

### Test Yahoo Finance (Indian Stocks)
```python
from services.ingestion.sources.yahoo_finance import YahooFinanceAdapter

adapter = YahooFinanceAdapter({})
is_connected = adapter.test_connection()
print(f"Yahoo Finance Connected: {is_connected}")

# Fetch real data with .NS suffix
data = adapter.fetch_prices('RELIANCE.NS', start, end)
print(f"Fetched {len(data.candles)} candles from Yahoo Finance")
```

---

## Recommended Indian Stocks to Test

```python
symbols = [
    'RELIANCE',      # Reliance Industries
    'TCS',           # Tata Consultancy Services
    'INFY',          # Infosys
    'WIPRO',         # Wipro
    'HDFC',          # HDFC Bank
    'ICICIBANK',     # ICICI Bank
    'SBIN',          # State Bank of India
    'MARUTI',        # Maruti Suzuki
    'BAJAJFINSV',    # Bajaj Finserv
    'LT',            # Larsen & Toubro
]
```

---

## Configuration for Indian Market

### `.env` (Corrected)
```
# NSE Configuration
NSE_TIMEOUT=10
NSE_RETRY_ATTEMPTS=3
NSE_RATE_LIMIT=100

# BSE Configuration
BSE_TIMEOUT=10
BSE_RETRY_ATTEMPTS=3
BSE_RATE_LIMIT=100

# Yahoo Finance Configuration
YAHOO_FINANCE_TIMEOUT=10

# DO NOT USE FOR INDIAN MARKET:
# ALPHA_VANTAGE_API_KEY=xxx  # ❌ Not suitable for Indian stocks
```

### `config/default.yaml` (Corrected)
```yaml
ingestion:
  nse:
    timeout: 10
    retry_attempts: 3
    rate_limit: 100
  
  bse:
    timeout: 10
    retry_attempts: 3
    rate_limit: 100
  
  yahoo:
    timeout: 10
  
  # Remove or comment out:
  # alpha_vantage:
  #   api_key: xxx
  #   timeout: 10
  
  parallel_workers: 4
  batch_size: 100
```

---

## Summary

### ✅ For Indian Market Use:
1. **NSE** - Primary source for NSE stocks
2. **BSE** - Primary source for BSE stocks
3. **Yahoo Finance** - Fallback source (with .NS/.BO suffix)

### ❌ Do NOT Use:
- **Alpha Vantage** - US-focused, not suitable for Indian market

### Current System Status:
- ✅ NSE Adapter: Ready
- ✅ BSE Adapter: Ready
- ✅ Yahoo Finance: Ready
- ❌ Alpha Vantage: Remove from Indian flow

### To Activate for Indian Market:
1. Remove Alpha Vantage from source order
2. Configure NSE and BSE settings in `.env`
3. Start scheduler
4. Data will flow from NSE/BSE → Dashboard

**System is ready for Indian market data integration!**
