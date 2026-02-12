# 🚀 Critical Action Plan - Indian Market Integration

## Priority 1: Data Source Integration (Week 1)

### Issue: Alpha Vantage doesn't support Indian stocks

**File to Create:** `services/ingestion/sources/nse_adapter.py`

```python
"""NSE (National Stock Exchange) data adapter."""

import requests
from datetime import datetime
from typing import Optional
from common.logging import get_logger

logger = get_logger(__name__)

class NSEAdapter:
    """Adapter for NSE API."""
    
    BASE_URL = "https://www.nseindia.com/api/quote-equity"
    
    def __init__(self, config: dict):
        self.config = config
        self.timeout = config.get('timeout', 10)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
    
    def fetch_prices(self, symbol: str, start: datetime, end: datetime):
        """Fetch price data from NSE."""
        try:
            # NSE symbol format: RELIANCE.NS
            nse_symbol = f"{symbol}.NS" if not symbol.endswith('.NS') else symbol
            
            response = requests.get(
                f"{self.BASE_URL}?symbol={nse_symbol}",
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Parse NSE response
            candles = self._parse_response(data, symbol)
            
            return {
                'symbol': symbol,
                'candles': candles,
                'source': 'nse'
            }
            
        except Exception as e:
            logger.error(f"NSE fetch failed for {symbol}: {str(e)}")
            raise
    
    def _parse_response(self, data: dict, symbol: str) -> list:
        """Parse NSE API response."""
        candles = []
        
        try:
            # Extract OHLCV from NSE response
            if 'data' in data and len(data['data']) > 0:
                record = data['data'][0]
                
                candle = {
                    'symbol': symbol,
                    'timestamp': datetime.now(),
                    'open': float(record.get('open', 0)),
                    'high': float(record.get('high', 0)),
                    'low': float(record.get('low', 0)),
                    'close': float(record.get('ltP', 0)),  # Last Traded Price
                    'volume': int(record.get('volume', 0)),
                    'source': 'nse'
                }
                candles.append(candle)
        
        except Exception as e:
            logger.error(f"Failed to parse NSE response: {str(e)}")
        
        return candles
    
    def test_connection(self) -> bool:
        """Test NSE API connection."""
        try:
            response = requests.get(
                f"{self.BASE_URL}?symbol=RELIANCE.NS",
                headers=self.headers,
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
```

**File to Create:** `services/ingestion/sources/bse_adapter.py`

```python
"""BSE (Bombay Stock Exchange) data adapter."""

import requests
from datetime import datetime
from common.logging import get_logger

logger = get_logger(__name__)

class BSEAdapter:
    """Adapter for BSE API."""
    
    BASE_URL = "https://www.bseindia.com/api/quote"
    
    def __init__(self, config: dict):
        self.config = config
        self.timeout = config.get('timeout', 10)
    
    def fetch_prices(self, symbol: str, start: datetime, end: datetime):
        """Fetch price data from BSE."""
        try:
            # BSE symbol format: 500325 (RELIANCE)
            bse_symbol = self._get_bse_code(symbol)
            
            response = requests.get(
                f"{self.BASE_URL}?scripcode={bse_symbol}",
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            candles = self._parse_response(data, symbol)
            
            return {
                'symbol': symbol,
                'candles': candles,
                'source': 'bse'
            }
            
        except Exception as e:
            logger.error(f"BSE fetch failed for {symbol}: {str(e)}")
            raise
    
    def _get_bse_code(self, symbol: str) -> str:
        """Convert symbol to BSE code."""
        # This would need a mapping file or API call
        # For now, return as-is
        return symbol
    
    def _parse_response(self, data: dict, symbol: str) -> list:
        """Parse BSE API response."""
        candles = []
        
        try:
            if 'data' in data:
                record = data['data']
                
                candle = {
                    'symbol': symbol,
                    'timestamp': datetime.now(),
                    'open': float(record.get('open', 0)),
                    'high': float(record.get('high', 0)),
                    'low': float(record.get('low', 0)),
                    'close': float(record.get('close', 0)),
                    'volume': int(record.get('volume', 0)),
                    'source': 'bse'
                }
                candles.append(candle)
        
        except Exception as e:
            logger.error(f"Failed to parse BSE response: {str(e)}")
        
        return candles
    
    def test_connection(self) -> bool:
        """Test BSE API connection."""
        try:
            response = requests.get(
                f"{self.BASE_URL}?scripcode=500325",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
```

**Update File:** `services/ingestion/service.py`

Add NSE and BSE to price sources:

```python
from .sources.nse_adapter import NSEAdapter
from .sources.bse_adapter import BSEAdapter

# In __init__ method:
self.price_sources = {
    'nse': NSEAdapter(config.nse),
    'bse': BSEAdapter(config.bse),
    'yahoo_finance': YahooFinanceAdapter(config.yahoo),
}

# Update fallback order for Indian stocks
def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    # Try NSE first for Indian stocks
    if symbol.endswith('.NS') or self._is_indian_stock(symbol):
        source_order = ['nse', 'bse', 'yahoo_finance']
    else:
        source_order = ['yahoo_finance', 'alpha_vantage']
    
    for source_name in source_order:
        # ... existing fallback logic
```

---

## Priority 2: IST Timezone & Market Hours (Week 1)

**File to Create:** `common/market_hours.py`

```python
"""Indian market hours and timezone utilities."""

import pytz
from datetime import datetime, time
from typing import Tuple

IST_TIMEZONE = pytz.timezone('Asia/Kolkata')

class IndianMarketHours:
    """NSE/BSE market hours in IST."""
    
    # Market hours: 09:15 AM - 03:30 PM IST
    MARKET_OPEN = time(9, 15)
    MARKET_CLOSE = time(15, 30)
    
    # Pre-market: 09:00 AM - 09:15 AM
    PRE_MARKET_OPEN = time(9, 0)
    PRE_MARKET_CLOSE = time(9, 15)
    
    # Trading days: Monday to Friday
    TRADING_DAYS = [0, 1, 2, 3, 4]  # Mon-Fri
    
    # Indian holidays (sample - should be updated annually)
    HOLIDAYS = [
        datetime(2024, 1, 26),  # Republic Day
        datetime(2024, 3, 8),   # Maha Shivaratri
        datetime(2024, 3, 25),  # Holi
        datetime(2024, 4, 11),  # Eid ul-Fitr
        datetime(2024, 4, 17),  # Ram Navami
        datetime(2024, 4, 21),  # Mahavir Jayanti
        datetime(2024, 5, 23),  # Buddha Purnima
        datetime(2024, 8, 15),  # Independence Day
        datetime(2024, 8, 26),  # Janmashtami
        datetime(2024, 9, 16),  # Milad-un-Nabi
        datetime(2024, 10, 2),  # Gandhi Jayanti
        datetime(2024, 10, 12), # Dussehra
        datetime(2024, 10, 31), # Diwali
        datetime(2024, 11, 1),  # Diwali (Day 2)
        datetime(2024, 11, 15), # Guru Nanak Jayanti
        datetime(2024, 12, 25), # Christmas
    ]
    
    @staticmethod
    def is_trading_day(date: datetime) -> bool:
        """Check if date is a trading day."""
        # Check if weekday
        if date.weekday() not in IndianMarketHours.TRADING_DAYS:
            return False
        
        # Check if holiday
        date_only = date.date()
        for holiday in IndianMarketHours.HOLIDAYS:
            if holiday.date() == date_only:
                return False
        
        return True
    
    @staticmethod
    def is_market_hours(timestamp: datetime) -> bool:
        """Check if timestamp is during market hours."""
        # Convert to IST
        ist_time = timestamp.astimezone(IST_TIMEZONE)
        
        # Check if trading day
        if not IndianMarketHours.is_trading_day(ist_time):
            return False
        
        # Check if within market hours
        return (
            IndianMarketHours.MARKET_OPEN <= ist_time.time() <= 
            IndianMarketHours.MARKET_CLOSE
        )
    
    @staticmethod
    def is_pre_market(timestamp: datetime) -> bool:
        """Check if timestamp is during pre-market hours."""
        ist_time = timestamp.astimezone(IST_TIMEZONE)
        
        if not IndianMarketHours.is_trading_day(ist_time):
            return False
        
        return (
            IndianMarketHours.PRE_MARKET_OPEN <= ist_time.time() <= 
            IndianMarketHours.PRE_MARKET_CLOSE
        )
    
    @staticmethod
    def get_next_market_open(from_time: datetime = None) -> datetime:
        """Get next market open time."""
        if from_time is None:
            from_time = datetime.now(IST_TIMEZONE)
        
        current = from_time.replace(hour=9, minute=15, second=0, microsecond=0)
        
        while not IndianMarketHours.is_trading_day(current):
            current = current.replace(day=current.day + 1)
        
        return current
    
    @staticmethod
    def get_next_market_close(from_time: datetime = None) -> datetime:
        """Get next market close time."""
        if from_time is None:
            from_time = datetime.now(IST_TIMEZONE)
        
        current = from_time.replace(hour=15, minute=30, second=0, microsecond=0)
        
        while not IndianMarketHours.is_trading_day(current):
            current = current.replace(day=current.day + 1)
        
        return current
```

**Update File:** `services/ingestion/service.py`

```python
from common.market_hours import IndianMarketHours, IST_TIMEZONE
from datetime import datetime

def fetch_price_data_with_fallback(self, symbol: str, start=None, end=None):
    """Fetch price data with automatic fallback."""
    
    # Enforce IST timezone
    if start is None:
        start = datetime.now(IST_TIMEZONE)
    else:
        start = start.astimezone(IST_TIMEZONE)
    
    if end is None:
        end = datetime.now(IST_TIMEZONE)
    else:
        end = end.astimezone(IST_TIMEZONE)
    
    # Check if within market hours
    if not IndianMarketHours.is_market_hours(end):
        self.logger.warning(
            "Outside market hours",
            extra={
                "symbol": symbol,
                "current_time": end.isoformat(),
                "market_open": IndianMarketHours.MARKET_OPEN,
                "market_close": IndianMarketHours.MARKET_CLOSE
            }
        )
        # Can still fetch, but log warning
    
    # ... rest of existing logic
```

---

## Priority 3: Scheduler Configuration (Week 2)

**File to Create:** `orchestrator/scheduler.py`

```python
"""APScheduler configuration for Indian market hours."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.market_hours import IST_TIMEZONE
from common.logging import get_logger

logger = get_logger(__name__)

class MarketScheduler:
    """Scheduler for market-aware jobs."""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler(timezone=IST_TIMEZONE)
    
    def add_market_hours_job(
        self,
        func,
        job_id: str,
        interval_minutes: int = 5,
        description: str = None
    ):
        """Add job that runs during market hours."""
        # Run every N minutes, Mon-Fri, 09:15-15:30 IST
        trigger = CronTrigger(
            day_of_week='mon-fri',
            hour='9-15',
            minute=f'*/{ interval_minutes}',
            second='0',
            timezone=IST_TIMEZONE
        )
        
        self.scheduler.add_job(
            func,
            trigger=trigger,
            id=job_id,
            name=description or job_id,
            replace_existing=True
        )
        
        logger.info(f"Added job: {job_id}")
    
    def add_daily_job(
        self,
        func,
        job_id: str,
        hour: int,
        minute: int,
        description: str = None
    ):
        """Add daily job after market close."""
        trigger = CronTrigger(
            day_of_week='mon-fri',
            hour=hour,
            minute=minute,
            second='0',
            timezone=IST_TIMEZONE
        )
        
        self.scheduler.add_job(
            func,
            trigger=trigger,
            id=job_id,
            name=description or job_id,
            replace_existing=True
        )
        
        logger.info(f"Added daily job: {job_id} at {hour}:{minute:02d} IST")
    
    def start(self):
        """Start scheduler."""
        self.scheduler.start()
        logger.info("Scheduler started")
    
    def stop(self):
        """Stop scheduler."""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    def get_jobs(self):
        """Get all scheduled jobs."""
        return self.scheduler.get_jobs()

# Global scheduler instance
market_scheduler = MarketScheduler()
```

**File to Update:** `orchestrator/prediction_pipeline.py`

```python
"""Main prediction pipeline orchestrator."""

from orchestrator.scheduler import market_scheduler
from services.ingestion.service import IngestionService
from services.performance_tracking.service import PerformanceTrackingService
from services.learning_engine.service import LearningEngine
from common.logging import get_logger

logger = get_logger(__name__)

class PredictionPipeline:
    """Orchestrates all services for predictions."""
    
    def __init__(self, db, config):
        self.db = db
        self.config = config
        self.ingestion = IngestionService(config.ingestion, db)
        self.performance = PerformanceTrackingService(config.performance, db)
        self.learning = LearningEngine(config.learning, db)
    
    def setup_scheduler(self):
        """Configure all scheduled jobs."""
        
        # 5-minute ingestion job (09:15-15:30 IST)
        market_scheduler.add_market_hours_job(
            func=self._run_ingestion,
            job_id="ingestion_5min",
            interval_minutes=5,
            description="Ingest price data every 5 minutes"
        )
        
        # Daily performance tracking (17:00 IST)
        market_scheduler.add_daily_job(
            func=self._run_performance_tracking,
            job_id="performance_daily",
            hour=17,
            minute=0,
            description="Track prediction performance"
        )
        
        # Daily learning engine (17:30 IST)
        market_scheduler.add_daily_job(
            func=self._run_learning_engine,
            job_id="learning_daily",
            hour=17,
            minute=30,
            description="Update signal weights"
        )
        
        market_scheduler.start()
    
    def _run_ingestion(self):
        """Run ingestion job."""
        try:
            logger.info("Starting ingestion job")
            symbols = self.config.get('symbols', [])
            results = self.ingestion.ingest_all_symbols(symbols)
            logger.info(f"Ingestion complete: {results}")
        except Exception as e:
            logger.error(f"Ingestion failed: {str(e)}")
    
    def _run_performance_tracking(self):
        """Run performance tracking job."""
        try:
            logger.info("Starting performance tracking job")
            self.performance.track_daily_performance()
            logger.info("Performance tracking complete")
        except Exception as e:
            logger.error(f"Performance tracking failed: {str(e)}")
    
    def _run_learning_engine(self):
        """Run learning engine job."""
        try:
            logger.info("Starting learning engine job")
            self.learning.update_weights()
            logger.info("Learning engine complete")
        except Exception as e:
            logger.error(f"Learning engine failed: {str(e)}")
```

---

## Priority 4: Circuit Breaker Rules (Week 2)

**File to Create:** `services/risk_management/circuit_breaker_rules.py`

```python
"""NSE circuit breaker rules."""

from enum import Enum
from common.logging import get_logger

logger = get_logger(__name__)

class CircuitBreakerLevel(Enum):
    """NSE circuit breaker levels."""
    LEVEL_1 = (0.10, "45_MIN")   # 10% - 45 min halt
    LEVEL_2 = (0.15, "90_MIN")   # 15% - 90 min halt
    LEVEL_3 = (0.20, "CLOSE")    # 20% - Market close
    
    def __init__(self, threshold: float, action: str):
        self.threshold = threshold
        self.action = action

class CircuitBreakerRules:
    """NSE circuit breaker implementation."""
    
    @staticmethod
    def check_circuit_breaker(price_change: float) -> dict:
        """Check if circuit breaker is triggered."""
        abs_change = abs(price_change)
        
        if abs_change >= CircuitBreakerLevel.LEVEL_3.threshold:
            return {
                'triggered': True,
                'level': 3,
                'action': 'MARKET_CLOSED',
                'duration': 'Until next day',
                'reason': f'Price moved {abs_change:.2%}'
            }
        elif abs_change >= CircuitBreakerLevel.LEVEL_2.threshold:
            return {
                'triggered': True,
                'level': 2,
                'action': 'HALT_90_MIN',
                'duration': '90 minutes',
                'reason': f'Price moved {abs_change:.2%}'
            }
        elif abs_change >= CircuitBreakerLevel.LEVEL_1.threshold:
            return {
                'triggered': True,
                'level': 1,
                'action': 'HALT_45_MIN',
                'duration': '45 minutes',
                'reason': f'Price moved {abs_change:.2%}'
            }
        
        return {
            'triggered': False,
            'level': 0,
            'action': 'TRADING',
            'duration': None,
            'reason': 'Normal trading'
        }

    @staticmethod
    def should_trade(price_change: float) -> bool:
        """Check if trading is allowed."""
        cb_status = CircuitBreakerRules.check_circuit_breaker(price_change)
        return not cb_status['triggered']
```

**Update File:** `services/risk_management/service.py`

```python
from .circuit_breaker_rules import CircuitBreakerRules

def should_trade(self, prediction) -> bool:
    """Validate if trade should be executed."""
    
    # Check circuit breaker
    cb_status = CircuitBreakerRules.check_circuit_breaker(
        prediction.price_change
    )
    
    if cb_status['triggered']:
        self.logger.warning(
            f"Circuit breaker triggered: {cb_status['action']}",
            extra={
                "symbol": prediction.symbol,
                "level": cb_status['level'],
                "price_change": prediction.price_change
            }
        )
        return False
    
    # ... rest of existing validation logic
```

---

## Summary of Changes

**Week 1 Deliverables:**
- ✅ NSE adapter implementation
- ✅ BSE adapter implementation
- ✅ IST timezone utilities
- ✅ Market hours enforcement
- ✅ Data source integration testing

**Week 2 Deliverables:**
- ✅ APScheduler configuration
- ✅ 5-minute ingestion job
- ✅ Daily batch jobs
- ✅ Circuit breaker rules
- ✅ Scheduler testing

**Testing Required:**
- Test NSE/BSE data fetching
- Test timezone conversions
- Test market hours enforcement
- Test scheduler job execution
- Test circuit breaker logic

**Files to Create:** 6
**Files to Update:** 3
**Total Lines of Code:** ~800
**Estimated Effort:** 2 weeks
