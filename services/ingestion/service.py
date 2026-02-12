"""Data ingestion service."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from common.base_service import BaseService
from common.logging import get_logger
from common.market_hours import IndianMarketHours, IST_TIMEZONE, get_ist_now
from services.system_metrics_collector import get_metrics_collector
from .config import IngestionConfig
from .repository import RawDataRepository
from .sources.alpha_vantage import AlphaVantageAdapter
from .sources.yahoo_finance import YahooFinanceAdapter
from .sources.nse_adapter import NSEAdapter
from .sources.bse_adapter import BSEAdapter
from .circuit_breaker import CircuitBreaker
from .rate_limiter import RateLimiter


class IngestionService(BaseService):
    """Service for ingesting price data from multiple sources."""
    
    def __init__(self, config: IngestionConfig, db: Session):
        """Initialize ingestion service.
        
        Args:
            config: Ingestion configuration
            db: Database session
        """
        super().__init__(config.__dict__, db)
        self.config = config
        self.repo = RawDataRepository(db)
        self.metrics_collector = get_metrics_collector()
        
        # Initialize data sources
        self.price_sources = {
            'nse': NSEAdapter(config.get('nse', {})),
            'bse': BSEAdapter(config.get('bse', {})),
            'yahoo_finance': YahooFinanceAdapter(config.yahoo),
            'alpha_vantage': AlphaVantageAdapter(config.alpha_vantage),
        }
        
        # Circuit breakers per source
        self.circuit_breakers = {
            source: CircuitBreaker(
                failure_threshold=5,
                timeout=60
            )
            for source in self.price_sources.keys()
        }
        
        # Rate limiters per source
        self.rate_limiters = {
            'alpha_vantage': RateLimiter(calls=5, period=60),
            'yahoo_finance': RateLimiter(calls=2000, period=3600),
        }
    
    def fetch_price_data_with_fallback(
        self,
        symbol: str,
        start: datetime = None,
        end: datetime = None
    ):
        """Fetch price data with automatic fallback.
        
        Args:
            symbol: Stock symbol
            start: Start datetime (default: 1 day ago)
            end: End datetime (default: now)
            
        Returns:
            PriceData from first successful source
        """
        if start is None:
            start = get_ist_now() - timedelta(days=1)
        if end is None:
            end = get_ist_now()
        
        # Enforce IST timezone
        start = start.astimezone(IST_TIMEZONE)
        end = end.astimezone(IST_TIMEZONE)
        
        # Check market hours
        if not IndianMarketHours.is_market_hours(end):
            self.logger.warning(
                "Outside market hours",
                extra={"symbol": symbol, "time": end.isoformat()}
            )
        
        last_error = None
        
        # Determine source order based on symbol
        if self._is_indian_stock(symbol):
            source_order = ['nse', 'bse', 'yahoo_finance']
        else:
            source_order = ['yahoo_finance', 'alpha_vantage']
        
        # Try sources in priority order
        for source_name in source_order:
            try:
                # Check circuit breaker
                if self.circuit_breakers[source_name].is_open():
                    self.logger.warning(
                        f"Circuit breaker open for {source_name}",
                        extra={"symbol": symbol}
                    )
                    continue
                
                # Check rate limit
                if not self.rate_limiters[source_name].allow():
                    self.logger.warning(
                        f"Rate limit exceeded for {source_name}",
                        extra={"symbol": symbol}
                    )
                    continue
                
                # Fetch data
                self.logger.info(
                    f"Fetching from {source_name}",
                    extra={"symbol": symbol}
                )
                
                source = self.price_sources[source_name]
                data = source.fetch_prices(symbol, start, end)
                
                # Validate
                if data and len(data.candles) > 0:
                    self.metrics.increment(f"fetch_success_{source_name}")
                    self.metrics_collector.record_data(len(data.candles), source_name)
                    self.circuit_breakers[source_name].record_success()
                    return data
                
            except Exception as e:
                last_error = e
                self.logger.error(
                    f"Failed to fetch from {source_name}",
                    extra={"symbol": symbol, "error": str(e)}
                )
                self.circuit_breakers[source_name].record_failure()
                self.metrics.increment(f"fetch_error_{source_name}")
                self.metrics_collector.record_error(f"ingestion_{source_name}")
                continue
        
        # All sources failed
        raise Exception(
            f"All sources failed for {symbol}. Last error: {last_error}"
        )
    
    def ingest_price_data(self, data):
        """Ingest price data with idempotency.
        
        Args:
            data: PriceData to ingest
        """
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
    
    def ingest_all_symbols(self, symbols: list[str]):
        """Fetch and ingest data for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Dictionary with ingestion results
        """
        start_time = time.time()
        results = {
            'success': 0,
            'failed': 0,
            'total_candles': 0,
            'failed_symbols': []
        }
        
        with ThreadPoolExecutor(max_workers=self.config.parallel_workers) as executor:
            futures = {
                executor.submit(self._ingest_symbol, symbol): symbol
                for symbol in symbols
            }
            
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    candles = future.result()
                    if candles > 0:
                        results['success'] += 1
                        results['total_candles'] += candles
                except Exception as e:
                    results['failed'] += 1
                    results['failed_symbols'].append(symbol)
                    self.logger.error(
                        f"Failed to ingest {symbol}",
                        extra={"error": str(e)}
                    )
        
        duration = time.time() - start_time
        
        self.logger.info(
            "Batch ingestion complete",
            extra={
                "total_symbols": len(symbols),
                "success": results['success'],
                "failed": results['failed'],
                "total_candles": results['total_candles'],
                "duration_seconds": duration
            }
        )
        
        self.metrics_collector.record_data(results['total_candles'], "batch_ingestion")
        if results['failed'] > 0:
            self.metrics_collector.record_error(f"ingestion_batch_{results['failed']}_failed")
        
        return results
    
    def _ingest_symbol(self, symbol: str) -> int:
        """Ingest data for single symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Number of candles ingested
        """
        try:
            data = self.fetch_price_data_with_fallback(symbol)
            self.ingest_price_data(data)
            return len(data.candles)
        except Exception as e:
            self.logger.error(
                f"Failed to ingest {symbol}",
                extra={"error": str(e)}
            )
            return 0
    
    def get_source_health(self) -> dict:
        """Get health status of all sources.
        
        Returns:
            Dictionary with source health status
        """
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
        
        return health
    
    def health_check(self) -> bool:
        """Check service health.
        
        Returns:
            True if service is healthy
        """
        try:
            health = self.get_source_health()
            # At least one source should be healthy
            return any(s['healthy'] for s in health.values())
        except Exception:
            return False
    
    def _generate_idempotency_key(
        self,
        symbol: str,
        timestamp: datetime,
        source: str
    ) -> str:
        """Generate unique key to prevent duplicate inserts.
        
        Args:
            symbol: Stock symbol
            timestamp: Candle timestamp
            source: Data source
            
        Returns:
            Idempotency key
        """
        return f"{symbol}_{timestamp.isoformat()}_{source}"
    
    def _is_duplicate(self, idempotency_key: str) -> bool:
        """Check if data already exists.
        
        Args:
            idempotency_key: Idempotency key
            
        Returns:
            True if duplicate exists
        """
        return self.repo.exists_by_idempotency_key(idempotency_key)
    
    def _is_indian_stock(self, symbol: str) -> bool:
        """Check if symbol is an Indian stock."""
        return symbol.endswith('.NS') or symbol.endswith('.BO')
