"""Data ingestion service with comprehensive metrics."""

from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

from common.base_service import BaseService
from common.logging import get_logger
from common.market_hours import IndianMarketHours, IST_TIMEZONE, get_ist_now
from services.system_metrics_collector import get_metrics_collector
from .config import IngestionConfig
from .repository import RawDataRepository
from .metrics import IngestionMetrics
from .sources.zerodha_kite import ZerodhaKiteAdapter
from .sources.yahoo_finance import YahooFinanceAdapter
from .circuit_breaker import CircuitBreaker
from .rate_limiter import RateLimiter
from models import PriceRaw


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
        self.metrics_handler = IngestionMetrics(self.metrics_collector)
        
        # Initialize primary and fallback sources
        self.price_sources = {
            'zerodha_kite': ZerodhaKiteAdapter(config.zerodha_kite),
            'yahoo_finance': YahooFinanceAdapter(config.yahoo),
        }
        
        # Source priority
        self.source_priority = {
            'indian': ['zerodha_kite', 'yahoo_finance'],
            'international': ['yahoo_finance'],
        }
        
        # Circuit breakers per source
        self.circuit_breakers = {
            source: CircuitBreaker(
                failure_threshold=self.config.circuit_breaker_config.get(source, {}).get('failure_threshold', 5),
                timeout=self.config.circuit_breaker_config.get(source, {}).get('timeout', 60)
            )
            for source in self.price_sources.keys()
        }
        
        # Rate limiters per source
        self.rate_limiters = {
            source: RateLimiter(
                calls=self.config.rate_limiter_config.get(source, {}).get('calls', 100),
                period=self.config.rate_limiter_config.get(source, {}).get('period', 60)
            )
            for source in self.price_sources.keys()
        }
        
        # Health check cache
        self._health_cache = {}
        self._health_cache_time = 0
        self._health_cache_ttl = 60
    
    def fetch_price_data_with_fallback(
        self,
        symbol: str,
        start: datetime = None,
        end: datetime = None
    ):
        """Fetch price data with automatic fallback.
        
        Args:
            symbol: Stock symbol
            start: Start datetime (default: 1 day ago, UTC)
            end: End datetime (default: now, UTC)
            
        Returns:
            PriceData from first successful source
        """
        if start is None:
            start = datetime.now(timezone.utc) - timedelta(days=1)
        if end is None:
            end = datetime.now(timezone.utc)
        
        # Ensure UTC
        start = start.astimezone(timezone.utc) if start.tzinfo else start.replace(tzinfo=timezone.utc)
        end = end.astimezone(timezone.utc) if end.tzinfo else end.replace(tzinfo=timezone.utc)
        
        # Check market hours (convert to IST for check)
        ist_end = end.astimezone(IST_TIMEZONE)
        if not IndianMarketHours.is_market_hours(ist_end):
            self.logger.warning(
                "Outside market hours",
                extra={"symbol": symbol, "time": ist_end.isoformat()}
            )
        
        # Determine if Indian or international stock
        is_indian = symbol.endswith('.NS') or symbol.endswith('.BO')
        source_order = self.source_priority['indian'] if is_indian else self.source_priority['international']
        
        last_error = None
        
        for source_name in source_order:
            try:
                if self.circuit_breakers[source_name].is_open():
                    self.metrics_handler.record_circuit_breaker_open(source_name)
                    self.logger.warning(
                        f"Circuit breaker open for {source_name}",
                        extra={"symbol": symbol}
                    )
                    continue
                
                if not self.rate_limiters[source_name].allow():
                    self.metrics_handler.record_rate_limit(source_name)
                    self.logger.warning(
                        f"Rate limit exceeded for {source_name}",
                        extra={"symbol": symbol}
                    )
                    continue
                
                fetch_start = self.metrics_handler.record_fetch_attempt(source_name, symbol)
                
                self.logger.info(
                    f"Fetching from {source_name}",
                    extra={"symbol": symbol}
                )
                
                source = self.price_sources[source_name]
                data = source.fetch_prices(symbol, start, end)
                
                if data and len(data.candles) > 0:
                    self.metrics_handler.record_fetch_success(
                        source_name,
                        symbol,
                        len(data.candles),
                        fetch_start
                    )
                    self.circuit_breakers[source_name].record_success()
                    self.metrics_handler.record_circuit_breaker_closed(source_name)
                    return data
                
            except Exception as e:
                last_error = e
                self.metrics_handler.record_fetch_error(source_name, symbol, str(e), fetch_start)
                self.logger.error(
                    f"Failed to fetch from {source_name}",
                    extra={"symbol": symbol, "error": str(e)}
                )
                self.circuit_breakers[source_name].record_failure()
                continue
        
        raise Exception(
            f"All sources failed for {symbol}. Last error: {last_error}"
        )
    
    def ingest_price_data(self, data):
        """Ingest price data with idempotency and batch optimization.
        
        Args:
            data: PriceData to ingest
        """
        ingest_start = time.time()
        inserted = 0
        duplicates = 0
        candles_to_insert = []
        
        # Generate all keys first
        keys_to_check = [
            self._generate_idempotency_key(c.symbol, c.timestamp, c.source)
            for c in data.candles
        ]
        
        # Batch check for existing keys
        existing_keys = set(
            k[0] for k in self.repo.db.query(PriceRaw.idempotency_key)
            .filter(PriceRaw.idempotency_key.in_(keys_to_check))
            .all()
        )
        
        # Filter out duplicates
        for i, candle in enumerate(data.candles):
            key = keys_to_check[i]
            if key in existing_keys:
                duplicates += 1
                continue
            
            candle.idempotency_key = key
            candles_to_insert.append(candle)
        
        # Batch insert all candles at once
        if candles_to_insert:
            self.repo.bulk_insert_candles(candles_to_insert)
            inserted = len(candles_to_insert)
        
        self.metrics_handler.record_ingestion(
            data.symbol,
            inserted,
            duplicates,
            ingest_start
        )
        
        self.logger.info(
            "Ingestion complete",
            extra={
                "symbol": data.symbol,
                "inserted": inserted,
                "duplicates": duplicates
            }
        )
    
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
        
        self.metrics_handler.record_batch_ingestion(
            len(symbols),
            results['success'],
            results['failed'],
            results['total_candles'],
            duration
        )
        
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
        """Get health status of all sources with caching.
        
        Returns:
            Dictionary with source health status
        """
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
    
    def health_check(self) -> bool:
        """Check service health.
        
        Returns:
            True if service is healthy
        """
        try:
            health = self.get_source_health()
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
            timestamp: Candle timestamp (UTC)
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
