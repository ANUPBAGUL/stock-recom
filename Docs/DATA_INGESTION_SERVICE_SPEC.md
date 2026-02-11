# 📥 Data Ingestion Service - Technical Specification

## 📋 Overview

The Data Ingestion Service is the foundation of the entire system. It fetches data from multiple external sources, validates quality, handles failures gracefully, and ensures data freshness for 24/7 operation.

**Service Type:** Independent module with external API dependencies  
**Database Tables Owned:** `prices_raw`, `news_raw`, `failed_jobs`  
**Critical Requirements:** High reliability, fault tolerance, rate limit handling

---

## 🎯 Purpose & Responsibilities

### **Primary Responsibilities**
1. Fetch stock price data from multiple sources
2. Fetch news/sentiment data
3. Handle API failures with fallback sources
4. Prevent duplicate data (idempotency)
5. Validate data quality before storage
6. Handle rate limits gracefully
7. Schedule periodic data fetching
8. Monitor data freshness
9. Alert on ingestion failures

### **What This Service Does NOT Do**
- Process or analyze data (that's other services)
- Make trading decisions
- Filter noise (that's noise filter service)

---

## 🏗️ Service Architecture

### **File Structure**

```
services/ingestion/
├── __init__.py
├── service.py              # IngestionService main class
├── repository.py           # RawDataRepository
├── models.py               # Pydantic models
├── config.py               # Service configuration
├── scheduler.py            # APScheduler jobs
├── sources/                # Data source adapters
│   ├── __init__.py
│   ├── base.py            # Base adapter interface
│   ├── alpha_vantage.py   # Alpha Vantage adapter
│   ├── yahoo_finance.py   # Yahoo Finance adapter
│   ├── polygon.py         # Polygon.io adapter
│   ├── news_api.py        # NewsAPI adapter
│   └── finnhub.py         # Finnhub adapter
├── validators/             # Data validators
│   ├── __init__.py
│   ├── price_validator.py
│   └── news_validator.py
├── circuit_breaker.py      # Circuit breaker implementation
├── rate_limiter.py         # Rate limiter
└── tests/
    ├── test_service.py
    ├── test_sources.py
    └── test_integration.py
```

---

## 🔧 Core Components

### **1. IngestionService (Main Class)**

```python
class IngestionService(BaseService):
    """
    Fetches data from multiple sources with fallback and retry logic.
    
    Public Interface:
        - fetch_price_data(symbol, source) -> PriceData
        - fetch_news_data(symbol) -> list[NewsItem]
        - ingest_all_symbols() -> IngestionResult
        - get_source_health() -> dict
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: IngestionConfig, db: Database):
        super().__init__(config, db)
        self.repo = RawDataRepository(db)
        
        # Initialize data sources
        self.price_sources = {
            'alpha_vantage': AlphaVantageAdapter(config.alpha_vantage),
            'yahoo_finance': YahooFinanceAdapter(config.yahoo),
            'polygon': PolygonAdapter(config.polygon)
        }
        
        self.news_sources = {
            'news_api': NewsAPIAdapter(config.news_api),
            'finnhub': FinnhubAdapter(config.finnhub)
        }
        
        # Circuit breakers per source
        self.circuit_breakers = {
            source: CircuitBreaker(
                failure_threshold=5,
                timeout=60,
                expected_exception=APIError
            )
            for source in list(self.price_sources.keys()) + list(self.news_sources.keys())
        }
        
        # Rate limiters per source
        self.rate_limiters = {
            'alpha_vantage': RateLimiter(calls=5, period=60),  # 5 calls/min
            'yahoo_finance': RateLimiter(calls=2000, period=3600),  # 2000/hour
            'polygon': RateLimiter(calls=5, period=60)
        }
```

---

## 📊 Multi-Source Strategy

### **Source Priority & Fallback**

```python
class SourcePriority:
    """Defines source priority and fallback logic"""
    
    PRICE_SOURCES = [
        ('alpha_vantage', 'primary'),
        ('yahoo_finance', 'backup'),
        ('polygon', 'tertiary')
    ]
    
    NEWS_SOURCES = [
        ('news_api', 'primary'),
        ('finnhub', 'backup')
    ]

def fetch_price_data_with_fallback(
    self, 
    symbol: str,
    start: datetime,
    end: datetime
) -> PriceData:
    """
    Fetch price data with automatic fallback.
    Tries sources in priority order until success.
    """
    last_error = None
    
    for source_name, priority in SourcePriority.PRICE_SOURCES:
        try:
            # Check circuit breaker
            if self.circuit_breakers[source_name].is_open():
                self.logger.warning(f"Circuit breaker open for {source_name}")
                continue
            
            # Check rate limit
            if not self.rate_limiters[source_name].allow():
                self.logger.warning(f"Rate limit exceeded for {source_name}")
                continue
            
            # Fetch data
            self.logger.info(f"Fetching from {source_name}", extra={
                "symbol": symbol,
                "priority": priority
            })
            
            source = self.price_sources[source_name]
            data = source.fetch_prices(symbol, start, end)
            
            # Validate
            if self._validate_price_data(data):
                self.metrics.increment(f"fetch_success_{source_name}")
                self.circuit_breakers[source_name].record_success()
                return data
            
        except Exception as e:
            last_error = e
            self.logger.error(f"Failed to fetch from {source_name}", extra={
                "error": str(e),
                "symbol": symbol
            })
            self.circuit_breakers[source_name].record_failure()
            self.metrics.increment(f"fetch_error_{source_name}")
            continue
    
    # All sources failed
    raise IngestionError(
        f"All sources failed for {symbol}. Last error: {last_error}"
    )
```

---

## 🔌 Data Source Adapters

### **Base Adapter Interface**

```python
from abc import ABC, abstractmethod

class BaseDataSourceAdapter(ABC):
    """Base interface for all data source adapters"""
    
    def __init__(self, config: dict):
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def fetch_prices(
        self, 
        symbol: str, 
        start: datetime, 
        end: datetime
    ) -> PriceData:
        """Fetch price data"""
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """Test if API is accessible"""
        pass
    
    def _make_request(
        self, 
        url: str, 
        params: dict,
        timeout: int = 10
    ) -> dict:
        """Make HTTP request with retry logic"""
        import requests
        from tenacity import retry, stop_after_attempt, wait_exponential
        
        @retry(
            stop=stop_after_attempt(3),
            wait=wait_exponential(multiplier=1, min=2, max=10)
        )
        def _request():
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
        
        return _request()
```

### **Alpha Vantage Adapter**

```python
class AlphaVantageAdapter(BaseDataSourceAdapter):
    """Alpha Vantage API adapter"""
    
    BASE_URL = "https://www.alphavantage.co/query"
    
    def fetch_prices(
        self, 
        symbol: str, 
        start: datetime, 
        end: datetime
    ) -> PriceData:
        """Fetch intraday prices from Alpha Vantage"""
        
        params = {
            'function': 'TIME_SERIES_INTRADAY',
            'symbol': symbol,
            'interval': '5min',
            'apikey': self.config['api_key'],
            'outputsize': 'full'
        }
        
        try:
            data = self._make_request(self.BASE_URL, params)
            
            # Check for API errors
            if 'Error Message' in data:
                raise APIError(f"Alpha Vantage error: {data['Error Message']}")
            
            if 'Note' in data:  # Rate limit message
                raise RateLimitError("Alpha Vantage rate limit exceeded")
            
            # Parse response
            time_series = data.get('Time Series (5min)', {})
            
            prices = []
            for timestamp, values in time_series.items():
                dt = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S')
                
                if start <= dt <= end:
                    prices.append(PriceCandle(
                        symbol=symbol,
                        timestamp=dt,
                        open=float(values['1. open']),
                        high=float(values['2. high']),
                        low=float(values['3. low']),
                        close=float(values['4. close']),
                        volume=int(values['5. volume']),
                        source='alpha_vantage'
                    ))
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='alpha_vantage',
                fetched_at=datetime.utcnow()
            )
            
        except requests.exceptions.RequestException as e:
            raise APIError(f"Alpha Vantage request failed: {e}")
    
    def test_connection(self) -> bool:
        """Test Alpha Vantage API connection"""
        try:
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': 'AAPL',
                'apikey': self.config['api_key']
            }
            data = self._make_request(self.BASE_URL, params, timeout=5)
            return 'Global Quote' in data
        except:
            return False
```

### **Yahoo Finance Adapter**

```python
class YahooFinanceAdapter(BaseDataSourceAdapter):
    """Yahoo Finance adapter using yfinance library"""
    
    def fetch_prices(
        self, 
        symbol: str, 
        start: datetime, 
        end: datetime
    ) -> PriceData:
        """Fetch prices from Yahoo Finance"""
        import yfinance as yf
        
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start,
                end=end,
                interval='5m'
            )
            
            if df.empty:
                raise NoDataError(f"No data returned for {symbol}")
            
            prices = []
            for timestamp, row in df.iterrows():
                prices.append(PriceCandle(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=int(row['Volume']),
                    source='yahoo_finance'
                ))
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='yahoo_finance',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            raise APIError(f"Yahoo Finance error: {e}")
    
    def test_connection(self) -> bool:
        """Test Yahoo Finance connection"""
        try:
            import yfinance as yf
            ticker = yf.Ticker('AAPL')
            info = ticker.info
            return 'symbol' in info
        except:
            return False
```

---

## 🛡️ Reliability Patterns

### **1. Circuit Breaker**

```python
class CircuitBreaker:
    """
    Circuit breaker pattern to prevent cascading failures.
    
    States:
    - CLOSED: Normal operation
    - OPEN: Too many failures, reject requests
    - HALF_OPEN: Testing if service recovered
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: int = 60,
        expected_exception: type = Exception
    ):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'
    
    def is_open(self) -> bool:
        """Check if circuit breaker is open"""
        if self.state == 'OPEN':
            # Check if timeout expired
            if datetime.utcnow() - self.last_failure_time > timedelta(seconds=self.timeout):
                self.state = 'HALF_OPEN'
                self.failure_count = 0
                return False
            return True
        return False
    
    def record_success(self):
        """Record successful call"""
        self.failure_count = 0
        self.state = 'CLOSED'
    
    def record_failure(self):
        """Record failed call"""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        
        if self.failure_count >= self.failure_threshold:
            self.state = 'OPEN'
```

### **2. Rate Limiter**

```python
class RateLimiter:
    """
    Token bucket rate limiter.
    Prevents exceeding API rate limits.
    """
    
    def __init__(self, calls: int, period: int):
        """
        Args:
            calls: Number of calls allowed
            period: Time period in seconds
        """
        self.calls = calls
        self.period = period
        self.tokens = calls
        self.last_update = time.time()
        self.lock = threading.Lock()
    
    def allow(self) -> bool:
        """Check if request is allowed"""
        with self.lock:
            now = time.time()
            elapsed = now - self.last_update
            
            # Refill tokens
            self.tokens = min(
                self.calls,
                self.tokens + (elapsed * self.calls / self.period)
            )
            self.last_update = now
            
            # Check if we have tokens
            if self.tokens >= 1:
                self.tokens -= 1
                return True
            
            return False
    
    def wait_time(self) -> float:
        """Get time to wait before next request"""
        with self.lock:
            if self.tokens >= 1:
                return 0
            return (1 - self.tokens) * self.period / self.calls
```

### **3. Idempotency**

```python
def _generate_idempotency_key(
    self,
    symbol: str,
    timestamp: datetime,
    source: str
) -> str:
    """
    Generate unique key to prevent duplicate inserts.
    
    Format: {symbol}_{timestamp}_{source}
    Example: AAPL_2024-01-15T10:30:00_alpha_vantage
    """
    return f"{symbol}_{timestamp.isoformat()}_{source}"

def _is_duplicate(self, idempotency_key: str) -> bool:
    """Check if data already exists"""
    return self.repo.exists_by_idempotency_key(idempotency_key)

def ingest_price_data(self, data: PriceData):
    """Ingest price data with idempotency"""
    inserted = 0
    duplicates = 0
    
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
        self.repo.insert_price_candle(candle)
        inserted += 1
    
    self.logger.info("Ingestion complete", extra={
        "symbol": data.symbol,
        "inserted": inserted,
        "duplicates": duplicates
    })
```

---

## ✅ Data Validation

```python
class PriceDataValidator:
    """Validates price data quality"""
    
    def validate(self, data: PriceData) -> ValidationResult:
        """
        Validate price data before storage.
        
        Checks:
        - No missing OHLCV values
        - High >= Low
        - Close within [Low, High]
        - Volume >= 0
        - Reasonable price ranges
        - No time gaps > 1 hour
        """
        issues = []
        
        for candle in data.candles:
            # Check for None values
            if any(v is None for v in [
                candle.open, candle.high, 
                candle.low, candle.close, 
                candle.volume
            ]):
                issues.append(f"Missing values at {candle.timestamp}")
                continue
            
            # Check OHLC consistency
            if candle.high < candle.low:
                issues.append(f"High < Low at {candle.timestamp}")
            
            if not (candle.low <= candle.close <= candle.high):
                issues.append(f"Close outside [Low, High] at {candle.timestamp}")
            
            # Check volume
            if candle.volume < 0:
                issues.append(f"Negative volume at {candle.timestamp}")
            
            # Check for unreasonable prices
            if candle.close <= 0 or candle.close > 1000000:
                issues.append(f"Unreasonable price at {candle.timestamp}")
        
        # Check for time gaps
        sorted_candles = sorted(data.candles, key=lambda c: c.timestamp)
        for i in range(1, len(sorted_candles)):
            gap = sorted_candles[i].timestamp - sorted_candles[i-1].timestamp
            if gap > timedelta(hours=1):
                issues.append(f"Time gap of {gap} detected")
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            issues=issues,
            candles_validated=len(data.candles)
        )
```

---

## 📅 Scheduling

```python
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

class IngestionScheduler:
    """Schedules periodic data ingestion"""
    
    def __init__(self, service: IngestionService, config: dict):
        self.service = service
        self.config = config
        self.scheduler = BackgroundScheduler()
    
    def start(self):
        """Start scheduled jobs"""
        
        # Price data ingestion (every 5 minutes during market hours)
        self.scheduler.add_job(
            func=self._ingest_prices_job,
            trigger=IntervalTrigger(minutes=5),
            id='ingest_prices',
            name='Ingest price data',
            replace_existing=True
        )
        
        # News data ingestion (every 15 minutes)
        self.scheduler.add_job(
            func=self._ingest_news_job,
            trigger=IntervalTrigger(minutes=15),
            id='ingest_news',
            name='Ingest news data',
            replace_existing=True
        )
        
        # Health check (every minute)
        self.scheduler.add_job(
            func=self._health_check_job,
            trigger=IntervalTrigger(minutes=1),
            id='health_check',
            name='Health check',
            replace_existing=True
        )
        
        self.scheduler.start()
    
    def _ingest_prices_job(self):
        """Job to ingest price data"""
        try:
            symbols = self.config['symbols']
            result = self.service.ingest_all_symbols(symbols)
            
            if result.failed_count > 0:
                self.service.logger.warning(
                    "Some symbols failed",
                    extra={"failed": result.failed_count}
                )
        except Exception as e:
            self.service.logger.error(
                "Price ingestion job failed",
                extra={"error": str(e)}
            )
    
    def stop(self):
        """Stop scheduler"""
        self.scheduler.shutdown()
```

---

## 📊 Data Models

```python
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum

class DataSource(str, Enum):
    ALPHA_VANTAGE = "alpha_vantage"
    YAHOO_FINANCE = "yahoo_finance"
    POLYGON = "polygon"
    NEWS_API = "news_api"
    FINNHUB = "finnhub"

class PriceCandle(BaseModel):
    """Single price candle"""
    symbol: str
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)
    source: DataSource
    idempotency_key: str | None = None
    
    @validator('high')
    def high_gte_low(cls, v, values):
        if 'low' in values and v < values['low']:
            raise ValueError('high must be >= low')
        return v
    
    @validator('close')
    def close_in_range(cls, v, values):
        if 'low' in values and 'high' in values:
            if not (values['low'] <= v <= values['high']):
                raise ValueError('close must be between low and high')
        return v

class PriceData(BaseModel):
    """Collection of price candles"""
    symbol: str
    candles: list[PriceCandle]
    source: DataSource
    fetched_at: datetime

class NewsItem(BaseModel):
    """News article"""
    symbol: str
    title: str
    description: str | None
    url: str
    published_at: datetime
    source: DataSource
    sentiment: float | None = Field(ge=-1, le=1)
    idempotency_key: str | None = None

class IngestionResult(BaseModel):
    """Result of ingestion operation"""
    total_symbols: int
    success_count: int
    failed_count: int
    total_candles: int
    duplicates: int
    duration_seconds: float
    failed_symbols: list[str] = []
```

---

This is part 1. Continue?



## 🔍 Stale Data Detection

```python
class StaleDataDetector:
    """Detects when data becomes stale"""
    
    def __init__(self, config: dict):
        self.max_age_minutes = config.get('max_age_minutes', 30)
    
    def check_freshness(self, symbol: str, repo: RawDataRepository) -> FreshnessResult:
        """
        Check if data is fresh enough.
        
        Returns:
            FreshnessResult with is_stale flag and age
        """
        latest = repo.get_latest_timestamp(symbol)
        
        if latest is None:
            return FreshnessResult(
                symbol=symbol,
                is_stale=True,
                age_minutes=None,
                message="No data found"
            )
        
        age = datetime.utcnow() - latest
        age_minutes = age.total_seconds() / 60
        
        is_stale = age_minutes > self.max_age_minutes
        
        return FreshnessResult(
            symbol=symbol,
            is_stale=is_stale,
            age_minutes=age_minutes,
            latest_timestamp=latest,
            message=f"Data is {age_minutes:.1f} minutes old"
        )
    
    def get_stale_symbols(
        self, 
        symbols: list[str], 
        repo: RawDataRepository
    ) -> list[str]:
        """Get list of symbols with stale data"""
        stale = []
        
        for symbol in symbols:
            result = self.check_freshness(symbol, repo)
            if result.is_stale:
                stale.append(symbol)
        
        return stale
```

---

## 🚨 Error Handling & Logging

```python
class IngestionError(Exception):
    """Base exception for ingestion errors"""
    pass

class APIError(IngestionError):
    """API request failed"""
    pass

class RateLimitError(IngestionError):
    """Rate limit exceeded"""
    pass

class NoDataError(IngestionError):
    """No data returned from source"""
    pass

class ValidationError(IngestionError):
    """Data validation failed"""
    pass

# Usage in service
def fetch_price_data(self, symbol: str, source: str = None):
    """Fetch price data with comprehensive error handling"""
    try:
        self.metrics.increment("fetch_attempts")
        
        if source:
            data = self._fetch_from_source(symbol, source)
        else:
            data = self.fetch_price_data_with_fallback(symbol)
        
        # Validate
        validation = self.validator.validate(data)
        if not validation.is_valid:
            raise ValidationError(f"Validation failed: {validation.issues}")
        
        # Store
        self.ingest_price_data(data)
        
        self.metrics.increment("fetch_success")
        self.logger.info("Fetch successful", extra={
            "symbol": symbol,
            "source": data.source,
            "candles": len(data.candles)
        })
        
        return data
        
    except RateLimitError as e:
        self.logger.warning("Rate limit hit", extra={
            "symbol": symbol,
            "source": source,
            "error": str(e)
        })
        self.metrics.increment("rate_limit_errors")
        # Don't raise, will retry later
        return None
    
    except NoDataError as e:
        self.logger.warning("No data available", extra={
            "symbol": symbol,
            "error": str(e)
        })
        self.metrics.increment("no_data_errors")
        return None
    
    except ValidationError as e:
        self.logger.error("Validation failed", extra={
            "symbol": symbol,
            "error": str(e)
        })
        self.metrics.increment("validation_errors")
        self._log_failed_job(symbol, source, str(e))
        raise
    
    except Exception as e:
        self.logger.error("Unexpected error", extra={
            "symbol": symbol,
            "error": str(e),
            "traceback": traceback.format_exc()
        })
        self.metrics.increment("unexpected_errors")
        self._log_failed_job(symbol, source, str(e))
        raise

def _log_failed_job(self, symbol: str, source: str, error: str):
    """Log failed job to database"""
    self.repo.insert_failed_job(FailedJob(
        job_type='price_ingestion',
        symbol=symbol,
        source=source,
        error_message=error,
        failed_at=datetime.utcnow()
    ))
```

---

## ⚙️ Configuration

```yaml
# config/ingestion.yaml

sources:
  alpha_vantage:
    enabled: true
    api_key: ${ALPHA_VANTAGE_API_KEY}
    base_url: "https://www.alphavantage.co/query"
    rate_limit:
      calls: 5
      period: 60  # seconds
    timeout: 10
    retry_attempts: 3
  
  yahoo_finance:
    enabled: true
    rate_limit:
      calls: 2000
      period: 3600
    timeout: 10
  
  polygon:
    enabled: false
    api_key: ${POLYGON_API_KEY}
    base_url: "https://api.polygon.io"
    rate_limit:
      calls: 5
      period: 60
  
  news_api:
    enabled: true
    api_key: ${NEWS_API_KEY}
    base_url: "https://newsapi.org/v2"
    rate_limit:
      calls: 100
      period: 86400  # per day
  
  finnhub:
    enabled: false
    api_key: ${FINNHUB_API_KEY}
    base_url: "https://finnhub.io/api/v1"

circuit_breaker:
  failure_threshold: 5
  timeout: 60  # seconds
  half_open_timeout: 30

scheduling:
  price_interval_minutes: 5
  news_interval_minutes: 15
  health_check_interval_minutes: 1
  
  # Market hours (UTC)
  market_open_hour: 14  # 9:30 AM EST
  market_close_hour: 21  # 4:00 PM EST
  
  # Only fetch during market hours
  market_hours_only: true

symbols:
  - AAPL
  - MSFT
  - GOOGL
  - AMZN
  - TSLA
  # Add more symbols...

validation:
  max_price: 1000000
  min_price: 0.01
  max_time_gap_hours: 1

freshness:
  max_age_minutes: 30
  alert_threshold_minutes: 60

retry:
  max_attempts: 3
  backoff_multiplier: 2
  max_backoff_seconds: 60

batch:
  size: 10  # Process 10 symbols at a time
  parallel_workers: 4
```

---

## 📊 Metrics & Monitoring

```python
# Metrics to track
metrics = {
    # Request metrics
    "fetch_attempts_total": Counter,
    "fetch_success_total": Counter,
    "fetch_errors_total": Counter,
    
    # Per-source metrics
    "fetch_success_alpha_vantage": Counter,
    "fetch_success_yahoo_finance": Counter,
    "fetch_errors_alpha_vantage": Counter,
    "fetch_errors_yahoo_finance": Counter,
    
    # Error types
    "rate_limit_errors_total": Counter,
    "validation_errors_total": Counter,
    "no_data_errors_total": Counter,
    "unexpected_errors_total": Counter,
    
    # Data metrics
    "candles_ingested_total": Counter,
    "duplicates_detected_total": Counter,
    "news_items_ingested_total": Counter,
    
    # Performance
    "fetch_duration_seconds": Histogram,
    "validation_duration_seconds": Histogram,
    
    # Health
    "stale_symbols_count": Gauge,
    "circuit_breaker_open_count": Gauge,
    "source_health_status": Gauge,  # 1=healthy, 0=unhealthy
}

# Health check endpoint
@app.get("/health/ingestion")
def ingestion_health():
    return {
        "status": "healthy" if service.health_check() else "unhealthy",
        "sources": service.get_source_health(),
        "stale_symbols": service.get_stale_symbols(),
        "circuit_breakers": {
            name: "open" if cb.is_open() else "closed"
            for name, cb in service.circuit_breakers.items()
        }
    }
```

---

## 🧪 Testing Strategy

### **Unit Tests**

```python
def test_fetch_with_fallback_success():
    """Test successful fetch from primary source"""
    service = IngestionService(config, mock_db)
    
    # Mock primary source to succeed
    service.price_sources['alpha_vantage'].fetch_prices = Mock(
        return_value=create_test_price_data()
    )
    
    result = service.fetch_price_data_with_fallback('AAPL')
    
    assert result.source == 'alpha_vantage'
    assert len(result.candles) > 0

def test_fetch_with_fallback_to_backup():
    """Test fallback to backup source"""
    service = IngestionService(config, mock_db)
    
    # Mock primary to fail, backup to succeed
    service.price_sources['alpha_vantage'].fetch_prices = Mock(
        side_effect=APIError("Primary failed")
    )
    service.price_sources['yahoo_finance'].fetch_prices = Mock(
        return_value=create_test_price_data()
    )
    
    result = service.fetch_price_data_with_fallback('AAPL')
    
    assert result.source == 'yahoo_finance'

def test_circuit_breaker_opens():
    """Test circuit breaker opens after failures"""
    cb = CircuitBreaker(failure_threshold=3, timeout=60)
    
    # Record failures
    for _ in range(3):
        cb.record_failure()
    
    assert cb.is_open() == True

def test_rate_limiter():
    """Test rate limiter blocks excess requests"""
    limiter = RateLimiter(calls=5, period=60)
    
    # First 5 should succeed
    for _ in range(5):
        assert limiter.allow() == True
    
    # 6th should fail
    assert limiter.allow() == False

def test_idempotency():
    """Test duplicate detection"""
    service = IngestionService(config, test_db)
    
    data = create_test_price_data()
    
    # First insert
    service.ingest_price_data(data)
    count1 = test_db.count_price_candles()
    
    # Second insert (duplicate)
    service.ingest_price_data(data)
    count2 = test_db.count_price_candles()
    
    assert count1 == count2  # No duplicates inserted

def test_data_validation():
    """Test data validation catches errors"""
    validator = PriceDataValidator()
    
    # Invalid data (high < low)
    invalid_data = PriceData(
        symbol='AAPL',
        candles=[
            PriceCandle(
                symbol='AAPL',
                timestamp=datetime.utcnow(),
                open=100,
                high=95,  # Invalid: high < low
                low=98,
                close=97,
                volume=1000,
                source='test'
            )
        ],
        source='test',
        fetched_at=datetime.utcnow()
    )
    
    result = validator.validate(invalid_data)
    assert result.is_valid == False
    assert len(result.issues) > 0
```

### **Integration Tests**

```python
def test_end_to_end_ingestion(test_db):
    """Test complete ingestion flow"""
    service = IngestionService(config, test_db)
    
    # Fetch and ingest
    result = service.fetch_price_data('AAPL')
    
    # Verify in database
    candles = test_db.get_price_candles('AAPL')
    assert len(candles) > 0
    assert all(c.symbol == 'AAPL' for c in candles)

def test_scheduler_runs_jobs(test_db):
    """Test scheduler executes jobs"""
    service = IngestionService(config, test_db)
    scheduler = IngestionScheduler(service, config)
    
    scheduler.start()
    time.sleep(10)  # Wait for job to run
    scheduler.stop()
    
    # Verify data was ingested
    assert test_db.count_price_candles() > 0
```

---

## 🚀 Performance Optimization

### **1. Parallel Fetching**

```python
def ingest_all_symbols(self, symbols: list[str]) -> IngestionResult:
    """Fetch data for multiple symbols in parallel"""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    start_time = time.time()
    results = {
        'success': 0,
        'failed': 0,
        'total_candles': 0,
        'duplicates': 0,
        'failed_symbols': []
    }
    
    with ThreadPoolExecutor(max_workers=self.config.parallel_workers) as executor:
        futures = {
            executor.submit(self.fetch_price_data, symbol): symbol
            for symbol in symbols
        }
        
        for future in as_completed(futures):
            symbol = futures[future]
            try:
                data = future.result()
                if data:
                    results['success'] += 1
                    results['total_candles'] += len(data.candles)
            except Exception as e:
                results['failed'] += 1
                results['failed_symbols'].append(symbol)
                self.logger.error(f"Failed to ingest {symbol}", extra={"error": str(e)})
    
    duration = time.time() - start_time
    
    return IngestionResult(
        total_symbols=len(symbols),
        success_count=results['success'],
        failed_count=results['failed'],
        total_candles=results['total_candles'],
        duplicates=results['duplicates'],
        duration_seconds=duration,
        failed_symbols=results['failed_symbols']
    )
```

### **2. Batch Database Inserts**

```python
def ingest_price_data_batch(self, data_list: list[PriceData]):
    """Batch insert for better performance"""
    all_candles = []
    
    for data in data_list:
        for candle in data.candles:
            key = self._generate_idempotency_key(
                candle.symbol,
                candle.timestamp,
                candle.source
            )
            
            if not self._is_duplicate(key):
                candle.idempotency_key = key
                all_candles.append(candle)
    
    # Bulk insert
    if all_candles:
        self.repo.bulk_insert_candles(all_candles)
```

### **3. Caching**

```python
from functools import lru_cache
from datetime import timedelta

@lru_cache(maxsize=100)
def _get_cached_source_health(self, source: str, cache_key: int) -> bool:
    """Cache source health checks (cache_key = current_minute)"""
    return self.price_sources[source].test_connection()

def get_source_health(self) -> dict:
    """Get health status with caching"""
    current_minute = int(time.time() / 60)  # Cache for 1 minute
    
    return {
        source: self._get_cached_source_health(source, current_minute)
        for source in self.price_sources.keys()
    }
```

---

## ✅ Success Criteria

- [ ] Fetches data from 3+ sources with automatic fallback
- [ ] Handles 1000+ symbols efficiently
- [ ] Zero duplicate data inserted
- [ ] Rate limits respected for all sources
- [ ] Circuit breakers prevent cascading failures
- [ ] Stale data detected within 5 minutes
- [ ] Failed jobs logged to database
- [ ] 99%+ uptime during market hours
- [ ] All tests passing
- [ ] Comprehensive metrics exposed

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-3)**
- [ ] Service class structure
- [ ] Base adapter interface
- [ ] Alpha Vantage adapter
- [ ] Yahoo Finance adapter
- [ ] Basic repository
- [ ] Data models
- [ ] Unit tests

**Phase 2: Reliability (Days 4-6)**
- [ ] Circuit breaker implementation
- [ ] Rate limiter implementation
- [ ] Fallback logic
- [ ] Idempotency
- [ ] Data validation
- [ ] Error handling

**Phase 3: Scheduling (Days 7-8)**
- [ ] APScheduler integration
- [ ] Market hours logic
- [ ] Stale data detection
- [ ] Health checks

**Phase 4: Optimization (Days 9-10)**
- [ ] Parallel fetching
- [ ] Batch inserts
- [ ] Caching
- [ ] Performance tuning
- [ ] Load testing

**Phase 5: Polish (Day 11)**
- [ ] Comprehensive logging
- [ ] Metrics collection
- [ ] Configuration
- [ ] Documentation
- [ ] Final testing

---

## 💡 Best Practices

1. **Always Use Fallback** - Never rely on single source
2. **Respect Rate Limits** - Implement proper rate limiting
3. **Validate Everything** - Check data quality before storage
4. **Handle Failures Gracefully** - Circuit breakers prevent cascading failures
5. **Log Comprehensively** - Debug issues quickly
6. **Monitor Continuously** - Track metrics and health
7. **Test Thoroughly** - Unit + integration tests
8. **Idempotency is Critical** - Prevent duplicate data
9. **Cache Wisely** - Reduce API calls
10. **Document API Quirks** - Each API has unique behavior

---

## 🔗 Dependencies

**Internal:**
- `common.database` - Database connection
- `common.logging` - Structured logging
- `common.metrics` - Metrics collection
- `common.retry` - Retry logic

**External:**
- `requests` - HTTP requests
- `yfinance` - Yahoo Finance data
- `apscheduler` - Job scheduling
- `tenacity` - Retry logic
- `pydantic` - Data validation
- `sqlalchemy` - Database ORM

---

## 📚 API Documentation

### **Alpha Vantage**
- Docs: https://www.alphavantage.co/documentation/
- Rate Limit: 5 calls/minute (free tier)
- Best For: Intraday data, reliable

### **Yahoo Finance**
- Library: yfinance
- Rate Limit: ~2000 calls/hour
- Best For: Backup source, free

### **Polygon.io**
- Docs: https://polygon.io/docs
- Rate Limit: 5 calls/minute (free tier)
- Best For: Real-time data, paid plans

### **NewsAPI**
- Docs: https://newsapi.org/docs
- Rate Limit: 100 calls/day (free tier)
- Best For: News headlines

### **Finnhub**
- Docs: https://finnhub.io/docs/api
- Rate Limit: 60 calls/minute (free tier)
- Best For: News + sentiment

---

This specification provides everything needed to build a production-ready, fault-tolerant data ingestion service for 24/7 operation.
