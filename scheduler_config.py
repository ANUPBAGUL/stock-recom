"""APScheduler configuration for autonomous market operations.

Schedules all services to run during Indian market hours (09:15-15:30 IST, Mon-Fri).
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_EXECUTED
from datetime import datetime
import pytz

from common.logging import get_logger
from common.market_hours import IST_TIMEZONE

logger = get_logger(__name__)


class SchedulerConfig:
    """Configuration for APScheduler."""
    
    # Market hours (IST)
    MARKET_OPEN_HOUR = 9
    MARKET_OPEN_MINUTE = 15
    MARKET_CLOSE_HOUR = 15
    MARKET_CLOSE_MINUTE = 30
    
    # Trading days (Mon-Fri)
    TRADING_DAYS = "mon-fri"
    
    # Job intervals
    INGESTION_INTERVAL = 5  # Every 5 minutes
    NOISE_FILTER_INTERVAL = 15  # Every 15 minutes
    PREDICTION_INTERVAL = 5  # Every 5 minutes
    
    # Daily jobs (after market close)
    DAILY_JOB_HOUR = 16  # 4:00 PM EST = 1:30 AM IST next day
    DAILY_JOB_MINUTE = 0


def create_scheduler():
    """Create and configure APScheduler instance.
    
    Returns:
        Configured BackgroundScheduler
    """
    scheduler = BackgroundScheduler(timezone=IST_TIMEZONE)
    
    # Add error handler
    scheduler.add_listener(_job_error_handler, EVENT_JOB_ERROR)
    scheduler.add_listener(_job_executed_handler, EVENT_JOB_EXECUTED)
    
    return scheduler


def configure_jobs(scheduler, services: dict, symbols: list[str]):
    """Configure all scheduled jobs.
    
    Args:
        scheduler: BackgroundScheduler instance
        services: Dictionary of service instances
        symbols: List of stock symbols to process
    """
    
    # ===== 5-MINUTE JOBS (During Market Hours) =====
    
    # Ingestion: Every 5 minutes
    scheduler.add_job(
        func=_job_wrapper(
            services['ingestion'].ingest_all_symbols,
            symbols,
            "Ingestion"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=f"{SchedulerConfig.MARKET_OPEN_HOUR}-{SchedulerConfig.MARKET_CLOSE_HOUR}",
            minute=f"*/{SchedulerConfig.INGESTION_INTERVAL}",
            second="0",
            timezone=IST_TIMEZONE
        ),
        id="ingestion_5min",
        name="Ingest price data every 5 minutes",
        replace_existing=True,
        max_instances=1
    )
    
    # Predictions: Every 5 minutes (30 seconds after ingestion)
    scheduler.add_job(
        func=_job_wrapper(
            services['pipeline'].generate_predictions_batch,
            symbols,
            "Predictions"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=f"{SchedulerConfig.MARKET_OPEN_HOUR}-{SchedulerConfig.MARKET_CLOSE_HOUR}",
            minute=f"*/{SchedulerConfig.PREDICTION_INTERVAL}",
            second="30",
            timezone=IST_TIMEZONE
        ),
        id="predictions_5min",
        name="Generate predictions every 5 minutes",
        replace_existing=True,
        max_instances=1
    )
    
    # ===== 15-MINUTE JOBS (During Market Hours) =====
    
    # Noise Filter: Every 15 minutes
    scheduler.add_job(
        func=_job_wrapper(
            services['noise_filter'].filter_batch,
            symbols,
            "Noise Filter"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=f"{SchedulerConfig.MARKET_OPEN_HOUR}-{SchedulerConfig.MARKET_CLOSE_HOUR}",
            minute=f"*/{SchedulerConfig.NOISE_FILTER_INTERVAL}",
            second="15",
            timezone=IST_TIMEZONE
        ),
        id="noise_filter_15min",
        name="Filter noise every 15 minutes",
        replace_existing=True,
        max_instances=1
    )
    
    # ===== DAILY JOBS (After Market Close) =====
    
    # Market Regime: Daily after market close
    scheduler.add_job(
        func=_job_wrapper(
            _detect_regime_batch,
            services['market_regime'],
            symbols,
            "Market Regime"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=SchedulerConfig.DAILY_JOB_HOUR,
            minute=SchedulerConfig.DAILY_JOB_MINUTE,
            second="0",
            timezone=IST_TIMEZONE
        ),
        id="market_regime_daily",
        name="Detect market regime daily",
        replace_existing=True,
        max_instances=1
    )
    
    # Performance Tracking: Daily after market close
    scheduler.add_job(
        func=_job_wrapper(
            _track_performance,
            services.get('performance_tracking'),
            "Performance Tracking"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=SchedulerConfig.DAILY_JOB_HOUR,
            minute=SchedulerConfig.DAILY_JOB_MINUTE + 30,
            second="0",
            timezone=IST_TIMEZONE
        ),
        id="performance_tracking_daily",
        name="Track performance daily",
        replace_existing=True,
        max_instances=1
    )
    
    # Learning Engine: Daily after market close
    scheduler.add_job(
        func=_job_wrapper(
            _update_weights,
            services.get('learning_engine'),
            "Learning Engine"
        ),
        trigger=CronTrigger(
            day_of_week=SchedulerConfig.TRADING_DAYS,
            hour=SchedulerConfig.DAILY_JOB_HOUR,
            minute=SchedulerConfig.DAILY_JOB_MINUTE + 60,
            second="0",
            timezone=IST_TIMEZONE
        ),
        id="learning_engine_daily",
        name="Update weights daily",
        replace_existing=True,
        max_instances=1
    )
    
    logger.info("All scheduler jobs configured successfully")


def _job_wrapper(func, *args, job_name="Job"):
    """Wrap job function with error handling and logging.
    
    Args:
        func: Function to wrap
        *args: Arguments to pass to function
        job_name: Name for logging
        
    Returns:
        Wrapped function
    """
    def wrapper():
        try:
            logger.info(f"Starting: {job_name}")
            result = func(*args)
            logger.info(f"Completed: {job_name}")
            return result
        except Exception as e:
            logger.error(f"Failed: {job_name}", extra={"error": str(e)})
            raise
    
    return wrapper


def _detect_regime_batch(service, symbols):
    """Detect market regime for all symbols."""
    if not service:
        logger.warning("Market Regime Service not available")
        return
    
    results = {'success': 0, 'failed': 0}
    for symbol in symbols:
        try:
            service.detect_regime(symbol)
            results['success'] += 1
        except Exception as e:
            logger.error(f"Failed to detect regime for {symbol}", extra={"error": str(e)})
            results['failed'] += 1
    
    logger.info("Market regime detection complete", extra=results)


def _track_performance(service):
    """Track prediction performance."""
    if not service:
        logger.warning("Performance Tracking Service not available")
        return
    
    try:
        service.track_daily()
        logger.info("Performance tracking complete")
    except Exception as e:
        logger.error("Performance tracking failed", extra={"error": str(e)})


def _update_weights(service):
    """Update signal weights based on performance."""
    if not service:
        logger.warning("Learning Engine Service not available")
        return
    
    try:
        service.update_weights()
        logger.info("Weight update complete")
    except Exception as e:
        logger.error("Weight update failed", extra={"error": str(e)})


def _job_error_handler(event):
    """Handle job errors."""
    if event.exception:
        logger.error(
            f"Job {event.job_id} failed",
            extra={
                "error": str(event.exception),
                "traceback": event.traceback
            }
        )
    else:
        logger.warning(f"Job {event.job_id} missed")


def _job_executed_handler(event):
    """Handle successful job execution."""
    logger.debug(f"Job {event.job_id} executed successfully")


class SchedulerManager:
    """Manager for scheduler lifecycle."""
    
    def __init__(self):
        self.scheduler = None
    
    def initialize(self, services: dict, symbols: list[str]):
        """Initialize scheduler with services and symbols.
        
        Args:
            services: Dictionary of service instances
            symbols: List of stock symbols
        """
        self.scheduler = create_scheduler()
        configure_jobs(self.scheduler, services, symbols)
        logger.info("Scheduler initialized")
    
    def start(self):
        """Start the scheduler."""
        if self.scheduler:
            self.scheduler.start()
            logger.info("Scheduler started")
            self._log_jobs()
    
    def stop(self):
        """Stop the scheduler."""
        if self.scheduler:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
    
    def get_jobs(self):
        """Get all scheduled jobs."""
        if self.scheduler:
            return self.scheduler.get_jobs()
        return []
    
    def _log_jobs(self):
        """Log all scheduled jobs."""
        jobs = self.get_jobs()
        logger.info(f"Scheduled {len(jobs)} jobs:")
        for job in jobs:
            logger.info(f"  - {job.id}: {job.name}")


# Global scheduler manager
scheduler_manager = SchedulerManager()
