# ⚡ Data Ingestion Service - Quick Fix Guide

**Total Fix Time:** ~6-7 hours  
**Priority:** CRITICAL - Must complete before production

---

## 🔴 CRITICAL FIX #1: Repository Import (5 minutes)

**File:** `services/ingestion/repository.py`

### Current Code (Line 3)
```python
from models import PriceRaw  # ❌ WRONG
```

### Fixed Code
```python
# Option 1: If PriceRaw is in common/models.py
from common.models import PriceRaw

# Option 2: If PriceRaw is in models.py at project root
import sys
sys.path.insert(0, '.')
from models import PriceRaw

# Option 3: Define it locally (if not defined elsewhere)
from sqlalchemy import Column, String, Float, Integer, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class PriceRaw(Base):
    __tablename__ = 'prices_raw'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    source = Column(String(50), nullable=False)
    idempotency_key = Column(String(255), unique=True, nullable=False)
```

### Verification
```bash
cd services/ingestion
python -c "from repository import RawDataRepository; print('✅ Import successful')"
```

---

## 🔴 CRITICAL FIX #2: NSE Adapter (1 hour)

**File:** `services/ingestion/sources/nse_adapter.py`

### Replace Entire File With:
```python
"""NSE (National Stock Exchange) data source adapter."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle
import yfinance as yf


class NSEAdapter(BaseDataSourceAdapter):
    """NSE adapter for Indian stock market data."""
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from NSE via yfinance.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            # Ensure symbol has .NS suffix for NSE
            if not symbol.endswith('.NS'):
                symbol = f"{symbol}.NS"
            
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start,
                end=end,
                interval='5m'
            )
            
            if df.empty:
                raise Exception(f"No data returned for {symbol}")
            
            prices = []
            for timestamp, row in df.iterrows():
                # Skip rows with NaN values
                if row.isna().any():
                    continue
                
                prices.append(PriceCandle(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=int(row['Volume']),
                    source='nse'
                ))
            
            if not prices:
                raise Exception(f"No valid candles for {symbol}")
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='nse',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"NSE fetch failed for {symbol}: {e}")
            raise Exception(f"NSE error: {e}")
    
    def test_connection(self) -> bool:
        """Test NSE connection.
        
        Returns:
            True if connection successful
        """
        try:
            ticker = yf.Ticker('RELIANCE.NS')
            info = ticker.info
            return 'symbol' in info
        except Exception as e:
            self.logger.error(f"NSE connection test failed: {e}")
            return False
```

### Verification
```bash
python -c "
from services.ingestion.sources.nse_adapter import NSEAdapter
from datetime import datetime, timedelta
adapter = NSEAdapter({})
print('✅ NSE adapter imported successfully')
print('Connection test:', adapter.test_connection())
"
```

---

## 🔴 CRITICAL FIX #3: BSE Adapter (1 hour)

**File:** `services/ingestion/sources/bse_adapter.py`

### Replace Entire File With:
```python
"""BSE (Bombay Stock Exchange) data source adapter."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle
import yfinance as yf


class BSEAdapter(BaseDataSourceAdapter):
    """BSE adapter for Indian stock market data."""
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from BSE via yfinance.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.BO')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            # Ensure symbol has .BO suffix for BSE
            if not symbol.endswith('.BO'):
                symbol = f"{symbol}.BO"
            
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start,
                end=end,
                interval='5m'
            )
            
            if df.empty:
                raise Exception(f"No data returned for {symbol}")
            
            prices = []
            for timestamp, row in df.iterrows():
                # Skip rows with NaN values
                if row.isna().any():
                    continue
                
                prices.append(PriceCandle(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=int(row['Volume']),
                    source='bse'
                ))
            
            if not prices:
                raise Exception(f"No valid candles for {symbol}")
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='bse',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"BSE fetch failed for {symbol}: {e}")
            raise Exception(f"BSE error: {e}")
    
    def test_connection(self) -> bool:
        """Test BSE connection.
        
        Returns:
            True if connection successful
        """
        try:
            ticker = yf.Ticker('RELIANCE.BO')
            info = ticker.info
            return 'symbol' in info
        except Exception as e:
            self.logger.error(f"BSE connection test failed: {e}")
            return False
```

### Verification
```bash
python -c "
from services.ingestion.sources.bse_adapter import BSEAdapter
adapter = BSEAdapter({})
print('✅ BSE adapter imported successfully')
print('Connection test:', adapter.test_connection())
"
```

---

## 🟡 MEDIUM FIX #1: Hardcoded Config (30 minutes)

**File 1:** `services/ingestion/config.py`

### Add to IngestionConfig class:
```python
# Circuit breaker per source
circuit_breaker_config: dict = field(default_factory=lambda: {
    'nse': {'failure_threshold': 5, 'timeout': 60},
    'bse': {'failure_threshold': 5, 'timeout': 60},
    'yahoo_finance': {'failure_threshold': 5, 'timeout': 60},
    'alpha_vantage': {'failure_threshold': 5, 'timeout': 60},
})

# Rate limiter per source
rate_limiter_config: dict = field(default_factory=lambda: {
    'nse': {'calls': 100, 'period': 60},
    'bse': {'calls': 100, 'period': 60},
    'yahoo_finance': {'calls': 2000, 'period': 3600},
    'alpha_vantage': {'calls': 5, 'period': 60},
})
```

**File 2:** `services/ingestion/service.py`

### Replace __init__ method (lines 35-50):
```python
def __init__(self, config: IngestionConfig, db: Session):
    """Initialize ingestion service."""
    super().__init__(config.__dict__, db)
    self.config = config
    self.repo = RawDataRepository(db)
    self.metrics_collector = get_metrics_collector()
    
    # Initialize data sources
    self.price_sources = {
        'nse': NSEAdapter({}),
        'bse': BSEAdapter({}),
        'yahoo_finance': YahooFinanceAdapter(config.yahoo),
    }
    
    # Circuit breakers per source - use config
    self.circuit_breakers = {
        source: CircuitBreaker(
            failure_threshold=self.config.circuit_breaker_config[source]['failure_threshold'],
            timeout=self.config.circuit_breaker_config[source]['timeout']
        )
        for source in self.price_sources.keys()
    }
    
    # Rate limiters per source - use config
    self.rate_limiters = {
        source: RateLimiter(
            calls=self.config.rate_limiter_config[source]['calls'],
            period=self.config.rate_limiter_config[source]['period']
        )
        for source in self.price_sources.keys()
    }
```

---

## 🟡 MEDIUM FIX #2: Batch Insert Optimization (30 minutes)

**File:** `services/ingestion/service.py`

### Replace ingest_price_data method:
```python
def ingest_price_data(self, data):
    """Ingest price data with idempotency and batch optimization."""
    inserted = 0
    duplicates = 0
    candles_to_insert = []
    
    for candle in data.candles:
        key = self._generate_idempotency_key(
            candle.symbol,
            candle.timestamp,
            candle.source
        )
        
        if self._is_duplicate(key):
            duplicates += 1
            continue
        
        candle.idempotency_key = key
        candles_to_insert.append(candle)
    
    # Batch insert all candles at once
    if candles_to_insert:
        self.repo.bulk_insert_candles(candles_to_insert)
        inserted = len(candles_to_insert)
    
    self.logger.info(
        "Ingestion complete",
        extra={
            "symbol": data.symbol,
            "inserted": inserted,
            "duplicates": duplicates
        }
    )
    
    self.metrics.increment("candles_ingested", inserted)
    self.metrics.increment("duplicates_detected", duplicates)
    self.metrics_collector.record_data(inserted, "ingestion")
```

---

## 🟡 MEDIUM FIX #3: Health Check Caching (20 minutes)

**File:** `services/ingestion/service.py`

### Add to __init__ method:
```python
# Add after self.rate_limiters initialization
self._health_cache = {}
self._health_cache_time = 0
self._health_cache_ttl = 60  # 1 minute cache
```

### Replace get_source_health method:
```python
def get_source_health(self) -> dict:
    """Get health status of all sources with caching."""
    import time
    
    current_time = time.time()
    
    # Return cached result if still valid
    if (current_time - self._health_cache_time) < self._health_cache_ttl:
        return self._health_cache
    
    health = {}
    for source_name, source in self.price_sources.items():
        try:
            is_healthy = source.test_connection()
            health[source_name] = {
                'healthy': is_healthy,
                'circuit_breaker': 'open' if self.circuit_breakers[source_name].is_open() else 'closed'
            }
        except Exception:
            health[source_name] = {
                'healthy': False,
                'circuit_breaker': 'open' if self.circuit_breakers[source_name].is_open() else 'closed'
            }
    
    # Update cache
    self._health_cache = health
    self._health_cache_time = current_time
    
    return health
```

---

## 🟡 MEDIUM FIX #4: Type Hints (20 minutes)

**File:** `services/ingestion/repository.py`

### Add imports at top:
```python
from typing import List, Optional
from datetime import datetime
from services.ingestion.models import PriceCandle
```

### Update method signatures:
```python
def insert_price_candle(self, candle: PriceCandle) -> None:
    """Insert single price candle."""
    # ... existing code ...

def bulk_insert_candles(self, candles: List[PriceCandle]) -> None:
    """Bulk insert price candles."""
    # ... existing code ...

def exists_by_idempotency_key(self, key: str) -> bool:
    """Check if candle exists by idempotency key."""
    # ... existing code ...

def get_latest_timestamp(self, symbol: str) -> Optional[datetime]:
    """Get latest timestamp for symbol."""
    # ... existing code ...

def get_price_candles(self, symbol: str, limit: int = 100) -> List:
    """Get price candles for symbol."""
    # ... existing code ...

def count_price_candles(self, symbol: Optional[str] = None) -> int:
    """Count price candles."""
    # ... existing code ...
```

---

## ✅ VERIFICATION CHECKLIST

After applying all fixes:

```bash
# 1. Check imports
python -c "from services.ingestion.repository import RawDataRepository; print('✅ Repository imports OK')"

# 2. Check adapters
python -c "from services.ingestion.sources.nse_adapter import NSEAdapter; print('✅ NSE adapter OK')"
python -c "from services.ingestion.sources.bse_adapter import BSEAdapter; print('✅ BSE adapter OK')"

# 3. Run unit tests
cd services/ingestion
pytest tests/test_service.py -v

# 4. Check linting
ruff check services/ingestion/

# 5. Check type hints
mypy services/ingestion/ --ignore-missing-imports

# 6. Run full test suite
pytest services/ingestion/tests/ -v --cov=services.ingestion
```

---

## 📋 IMPLEMENTATION ORDER

1. **Fix repository import** (5 min) - CRITICAL
2. **Implement NSE adapter** (1 hour) - CRITICAL
3. **Implement BSE adapter** (1 hour) - CRITICAL
4. **Run tests** (10 min) - Verify critical fixes
5. **Move hardcoded config** (30 min) - MEDIUM
6. **Batch insert optimization** (30 min) - MEDIUM
7. **Health check caching** (20 min) - MEDIUM
8. **Add type hints** (20 min) - MEDIUM
9. **Run full test suite** (10 min) - Verify all fixes
10. **Performance testing** (30 min) - Measure improvements

**Total Time:** ~5-6 hours

---

## 🚀 QUICK START

```bash
# 1. Navigate to project
cd d:\Projects\stock_recommendationssssss

# 2. Create backup
git checkout -b fix/data-ingestion-service

# 3. Apply fixes in order
# - Fix repository import
# - Implement NSE adapter
# - Implement BSE adapter
# - Move hardcoded config
# - Batch insert optimization
# - Health check caching
# - Add type hints

# 4. Run tests
pytest services/ingestion/tests/ -v

# 5. Check linting
ruff check services/ingestion/

# 6. Commit changes
git add services/ingestion/
git commit -m "fix: data ingestion service critical issues"

# 7. Push to branch
git push origin fix/data-ingestion-service
```

---

## 📞 SUPPORT

If you encounter issues:

1. Check the detailed review: `DATA_INGESTION_SERVICE_REVIEW.md`
2. Check the issues document: `DATA_INGESTION_SERVICE_ISSUES_AND_FIXES.md`
3. Check the executive summary: `DATA_INGESTION_SERVICE_EXECUTIVE_SUMMARY.md`
4. Run tests with verbose output: `pytest -vv`
5. Check logs for error details

