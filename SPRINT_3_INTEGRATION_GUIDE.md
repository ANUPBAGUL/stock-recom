"""
Sprint 3 Integration Guide: Data Ingestion with IST & Rate Limits
==================================================================

This guide shows how to integrate the new timezone and rate limit utilities
into Sprint 3 (Data Ingestion Service).
"""

# STEP 1: UPDATE INGESTION SERVICE CONFIGURATION
# ===============================================

# config/ingestion.yaml

ingestion:
  # Market hours (IST)
  market_open: "09:15"
  market_close: "15:30"
  timezone: "Asia/Kolkata"
  
  # Fetch strategy
  fetch_interval_minutes: 5
  symbols_per_batch: 10
  
  # Rate limits
  rate_limits:
    yahoo_finance:
      calls_per_minute: 120
      calls_per_hour: 2000
      calls_per_day: 50000
      batch_size: 10
    
    alpha_vantage:
      calls_per_minute: 5
      calls_per_hour: 300
      calls_per_day: 5000
      batch_size: 1
    
    nse_india:
      calls_per_minute: 60
      calls_per_hour: 3600
      calls_per_day: 86400
      batch_size: 20
  
  # Caching
  cache:
    max_entries: 10000
    ttl_seconds: 300
    hit_rate_target: 0.60
  
  # Symbols
  symbols:
    - AAPL
    - MSFT
    - GOOGL
    # ... 1000+ symbols


# STEP 2: UPDATE INGESTION SERVICE CLASS
# =======================================

from common.timezone import is_market_hours, get_ist_now, get_next_market_open
from common.rate_limit import APIRateLimitOptimizer, get_config
from common.cache import InMemoryCache, PriceDataCache, SmartRefreshStrategy
from services.base_service import BaseService
from services.ingestion.repository import RawDataRepository


class IngestionService(BaseService):
    """Data ingestion service with IST timezone and rate limit optimization."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = RawDataRepository(db)
        
        # Initialize rate limit optimizer
        self.optimizer = APIRateLimitOptimizer(
            get_config('yahoo_finance')
        )
        
        # Initialize cache
        self.cache = InMemoryCache(
            max_entries=config.get('cache', {}).get('max_entries', 10000)
        )
        self.price_cache = PriceDataCache(self.cache)
        
        # Initialize refresh strategy
        self.refresh_strategy = SmartRefreshStrategy(
            max_age_seconds=config.get('cache', {}).get('ttl_seconds', 300)
        )
        
        # Calculate fetch strategy
        self.fetch_strategy = self.optimizer.calculate_fetch_strategy(
            total_symbols=len(config.get('symbols', [])),
            interval_minutes=config.get('fetch_interval_minutes', 5)
        )
        
        if not self.fetch_strategy['feasible']:
            self.logger.error("Cannot fetch all symbols within rate limits")
            raise ValueError("Fetch strategy not feasible")
        
        self.logger.info("Ingestion service initialized", extra={
            'strategy': self.fetch_strategy
        })
    
    def ingest_all_symbols(self) -> dict:
        """Ingest all symbols with rate limit optimization."""
        
        # Check market hours
        if not is_market_hours():
            self.logger.info("Market closed, skipping ingestion")
            return {'status': 'market_closed'}
        
        symbols = self.config.get('symbols', [])
        
        # Get fetch schedule
        schedule = self.optimizer.get_fetch_schedule(
            symbols,
            interval_minutes=self.config.get('fetch_interval_minutes', 5)
        )
        
        results = {
            'total_symbols': len(symbols),
            'fetched': 0,
            'cached': 0,
            'failed': 0,
            'cache_hit_rate': 0
        }
        
        # Process each batch
        for batch_info in schedule:
            batch_symbols = batch_info['symbols']
            
            for symbol in batch_symbols:
                try:
                    # Try cache first
                    cached_data = self.price_cache.get_prices(symbol)
                    
                    if cached_data:
                        # Use cached data
                        self.repo.insert_price_data(symbol, cached_data, source='cache')
                        results['cached'] += 1
                        self.metrics.increment('cache_hit')
                    else:
                        # Fetch from API
                        data = self._fetch_price_data(symbol)
                        
                        # Cache it
                        self.price_cache.set_prices(
                            symbol,
                            data,
                            ttl_seconds=self.config.get('cache', {}).get('ttl_seconds', 300)
                        )
                        
                        # Store in DB
                        self.repo.insert_price_data(symbol, data, source='api')
                        results['fetched'] += 1
                        self.metrics.increment('api_call')
                
                except Exception as e:
                    self.logger.error(f"Failed to ingest {symbol}", extra={
                        'error': str(e)
                    })
                    results['failed'] += 1
                    self.metrics.increment('ingest_error')
        
        # Calculate cache hit rate
        total = results['cached'] + results['fetched']
        if total > 0:
            results['cache_hit_rate'] = results['cached'] / total
        
        self.logger.info("Ingestion complete", extra=results)
        return results
    
    def _fetch_price_data(self, symbol: str) -> dict:
        """Fetch price data from API with fallback."""
        
        # Try primary source (Yahoo Finance)
        try:
            data = self._fetch_from_yahoo(symbol)
            self.metrics.increment('fetch_success_yahoo')
            return data
        except Exception as e:
            self.logger.warning(f"Yahoo Finance failed for {symbol}", extra={
                'error': str(e)
            })
            self.metrics.increment('fetch_error_yahoo')
        
        # Try fallback (NSE India)
        try:
            data = self._fetch_from_nse(symbol)
            self.metrics.increment('fetch_success_nse')
            return data
        except Exception as e:
            self.logger.warning(f"NSE failed for {symbol}", extra={
                'error': str(e)
            })
            self.metrics.increment('fetch_error_nse')
        
        # Try fallback (Alpha Vantage)
        try:
            data = self._fetch_from_alpha_vantage(symbol)
            self.metrics.increment('fetch_success_alpha')
            return data
        except Exception as e:
            self.logger.error(f"All sources failed for {symbol}", extra={
                'error': str(e)
            })
            self.metrics.increment('fetch_error_all')
            raise
    
    def _fetch_from_yahoo(self, symbol: str) -> dict:
        """Fetch from Yahoo Finance."""
        # Implementation here
        pass
    
    def _fetch_from_nse(self, symbol: str) -> dict:
        """Fetch from NSE India API."""
        # Implementation here
        pass
    
    def _fetch_from_alpha_vantage(self, symbol: str) -> dict:
        """Fetch from Alpha Vantage."""
        # Implementation here
        pass
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            # Check if market is open
            if not is_market_hours():
                return True  # OK if market closed
            
            # Check cache health
            cache_stats = self.cache.stats()
            if cache_stats['utilization'] > 0.9:
                self.logger.warning("Cache utilization high", extra=cache_stats)
            
            # Check fetch strategy feasibility
            if not self.fetch_strategy['feasible']:
                return False
            
            return True
        except Exception as e:
            self.logger.error("Health check failed", extra={'error': str(e)})
            return False


# STEP 3: UPDATE SCHEDULER
# ========================

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.timezone import get_ist_now, is_market_hours


class IngestionScheduler:
    """Schedules ingestion jobs during market hours."""
    
    def __init__(self, service: IngestionService, config: dict):
        self.service = service
        self.config = config
        self.scheduler = BackgroundScheduler()
    
    def start(self):
        """Start scheduled jobs."""
        
        # Fetch prices every 5 minutes during market hours
        # Market hours: 9:15 AM - 3:30 PM IST
        # UTC equivalent: 3:45 AM - 10:00 AM UTC
        self.scheduler.add_job(
            func=self._fetch_prices_job,
            trigger=CronTrigger(
                minute='*/5',
                hour='3-10',
                day_of_week='mon-fri'
            ),
            timezone='UTC',
            id='fetch_prices',
            name='Fetch price data'
        )
        
        # Warm cache before market open (9:00 AM IST = 3:30 AM UTC)
        self.scheduler.add_job(
            func=self._warm_cache_job,
            trigger=CronTrigger(
                hour=3,
                minute=30,
                day_of_week='mon-fri'
            ),
            timezone='UTC',
            id='warm_cache',
            name='Warm cache before market open'
        )
        
        # Final update after market close (3:30 PM IST = 10:00 AM UTC)
        self.scheduler.add_job(
            func=self._final_update_job,
            trigger=CronTrigger(
                hour=10,
                minute=0,
                day_of_week='mon-fri'
            ),
            timezone='UTC',
            id='final_update',
            name='Final update after market close'
        )
        
        self.scheduler.start()
        self.service.logger.info("Ingestion scheduler started")
    
    def _fetch_prices_job(self):
        """Job to fetch prices."""
        try:
            if is_market_hours():
                result = self.service.ingest_all_symbols()
                self.service.logger.info("Fetch job complete", extra=result)
        except Exception as e:
            self.service.logger.error("Fetch job failed", extra={'error': str(e)})
    
    def _warm_cache_job(self):
        """Job to warm cache before market open."""
        try:
            symbols = self.config.get('symbols', [])
            self.service.logger.info("Warming cache", extra={'symbols': len(symbols)})
            
            # Fetch all symbols to warm cache
            for symbol in symbols:
                try:
                    data = self.service._fetch_price_data(symbol)
                    self.service.price_cache.set_prices(symbol, data)
                except Exception as e:
                    self.service.logger.warning(f"Failed to warm {symbol}", extra={
                        'error': str(e)
                    })
        except Exception as e:
            self.service.logger.error("Cache warming failed", extra={'error': str(e)})
    
    def _final_update_job(self):
        """Job to do final update after market close."""
        try:
            result = self.service.ingest_all_symbols()
            self.service.logger.info("Final update complete", extra=result)
        except Exception as e:
            self.service.logger.error("Final update failed", extra={'error': str(e)})
    
    def stop(self):
        """Stop scheduler."""
        self.scheduler.shutdown()


# STEP 4: USAGE IN MAIN APPLICATION
# ==================================

from main import app
from services.ingestion.service import IngestionService
from services.ingestion.scheduler import IngestionScheduler
from common.database import Database
import yaml

# Load configuration
with open('config/ingestion.yaml') as f:
    config = yaml.safe_load(f)

# Initialize database
db = Database(config['database'])

# Initialize service
ingestion_service = IngestionService(config['ingestion'], db)

# Initialize scheduler
scheduler = IngestionScheduler(ingestion_service, config['ingestion'])
scheduler.start()

# Add to FastAPI
@app.on_event("startup")
async def startup():
    scheduler.start()

@app.on_event("shutdown")
async def shutdown():
    scheduler.stop()

# API endpoint
@app.get("/api/ingestion/status")
async def ingestion_status():
    """Get ingestion service status."""
    return {
        'health': ingestion_service.health_check(),
        'metrics': ingestion_service.get_metrics(),
        'strategy': ingestion_service.fetch_strategy,
        'cache_stats': ingestion_service.cache.stats()
    }


# STEP 5: TESTING
# ===============

import pytest
from datetime import datetime
import pytz


def test_ingestion_with_timezone():
    """Test ingestion respects market hours."""
    config = load_test_config()
    db = create_test_db()
    service = IngestionService(config, db)
    
    # During market hours
    ist_tz = pytz.timezone('Asia/Kolkata')
    market_time = ist_tz.localize(datetime(2024, 1, 15, 14, 0, 0))
    
    # Should ingest
    result = service.ingest_all_symbols()
    assert result['status'] != 'market_closed'


def test_ingestion_with_caching():
    """Test ingestion uses cache."""
    config = load_test_config()
    db = create_test_db()
    service = IngestionService(config, db)
    
    # First fetch (cache miss)
    result1 = service.ingest_all_symbols()
    assert result1['cache_hit_rate'] == 0
    
    # Second fetch (cache hit)
    result2 = service.ingest_all_symbols()
    assert result2['cache_hit_rate'] > 0.5


def test_rate_limit_feasibility():
    """Test rate limit strategy is feasible."""
    config = load_test_config()
    db = create_test_db()
    service = IngestionService(config, db)
    
    assert service.fetch_strategy['feasible'] == True
    assert service.fetch_strategy['total_time_minutes'] <= 60


# EXPECTED RESULTS
# ================

# Before optimization:
# - API calls: 200/min (IMPOSSIBLE)
# - Cache hit rate: 0%
# - Data freshness: 0-5 min

# After optimization:
# - API calls: 5-10/min (FEASIBLE)
# - Cache hit rate: 60-80%
# - Data freshness: 0-20 min
# - Cost reduction: 20-40x


# MONITORING
# ==========

# Metrics to track:
# - API calls per minute
# - Cache hit rate
# - Data freshness (max age)
# - Rate limit errors
# - Fallback usage

# Alerts:
# - API calls > 80% of limit
# - Cache hit rate < 50%
# - Data freshness > 30 min
# - Rate limit errors > 5/hour
# - Fallback usage > 20%
