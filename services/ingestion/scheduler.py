"""Scheduler for data ingestion jobs."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from common.logging import get_logger


IST = pytz.timezone('Asia/Kolkata')


class IngestionScheduler:
    """Schedules periodic data ingestion jobs."""
    
    def __init__(self, service, config: dict):
        self.service = service
        self.config = config
        self.scheduler = BackgroundScheduler(timezone=IST)
        self.logger = get_logger(__name__)
    
    def start(self):
        """Start scheduled jobs."""
        
        # Price data ingestion (every 5 minutes during market hours)
        # Market hours: 09:15 - 15:30 IST, Monday-Friday
        self.scheduler.add_job(
            func=self._ingest_prices_job,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour='9-15',
                minute='*/5',
                timezone=IST
            ),
            id='ingest_prices',
            name='Ingest price data',
            replace_existing=True
        )
        
        # News data ingestion (every 15 minutes during market hours)
        self.scheduler.add_job(
            func=self._ingest_news_job,
            trigger=CronTrigger(
                day_of_week='mon-fri',
                hour='9-15',
                minute='*/15',
                timezone=IST
            ),
            id='ingest_news',
            name='Ingest news data',
            replace_existing=True
        )
        
        # Health check (every minute)
        self.scheduler.add_job(
            func=self._health_check_job,
            trigger=CronTrigger(minute='*', timezone=IST),
            id='health_check',
            name='Health check',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.logger.info("Ingestion scheduler started")
    
    def stop(self):
        """Stop scheduler."""
        self.scheduler.shutdown()
        self.logger.info("Ingestion scheduler stopped")
    
    def _ingest_prices_job(self):
        """Job to ingest price data."""
        try:
            symbols = self.config.get('symbols', [])
            if not symbols:
                self.logger.warning("No symbols configured for ingestion")
                return
            
            result = self.service.ingest_all_symbols(symbols)
            
            self.logger.info("Price ingestion complete", extra={
                "success": result.success_count,
                "failed": result.failed_count,
                "total_candles": result.total_candles,
                "duration_seconds": result.duration_seconds
            })
            
        except Exception as e:
            self.logger.error("Price ingestion job failed", extra={"error": str(e)})
    
    def _ingest_news_job(self):
        """Job to ingest news data."""
        try:
            symbols = self.config.get('symbols', [])
            if not symbols:
                return
            
            # News ingestion would go here
            self.logger.info("News ingestion job executed")
            
        except Exception as e:
            self.logger.error("News ingestion job failed", extra={"error": str(e)})
    
    def _health_check_job(self):
        """Job to check service health."""
        try:
            health = self.service.health_check()
            source_health = self.service.get_source_health()
            
            if not health:
                self.logger.warning("Service health check failed")
            
            self.logger.debug("Health check complete", extra={
                "service_healthy": health,
                "sources": source_health
            })
            
        except Exception as e:
            self.logger.error("Health check job failed", extra={"error": str(e)})
