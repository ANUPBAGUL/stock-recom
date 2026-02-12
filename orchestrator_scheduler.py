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
        """Add job that runs during market hours (09:15-15:30 IST)."""
        trigger = CronTrigger(
            day_of_week='mon-fri',
            hour='9-15',
            minute=f'*/{interval_minutes}',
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
        
        logger.info(f"Added market hours job: {job_id}")
    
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

market_scheduler = MarketScheduler()
