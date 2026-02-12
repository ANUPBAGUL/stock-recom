"""News sentiment service scheduler integration."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from common.logging import get_logger
from common.market_hours import is_market_hours
from services.news_sentiment_service import NewsSentimentService


logger = get_logger(__name__)


def schedule_news_sentiment_jobs(scheduler: BackgroundScheduler, service: NewsSentimentService, symbols: list[str]):
    """Schedule news sentiment analysis jobs.
    
    Runs every 15 minutes during market hours (9:30 AM - 4:00 PM EST).
    """
    
    def analyze_all_symbols():
        """Analyze news for all symbols."""
        if not is_market_hours():
            logger.debug("Market hours check: outside trading hours")
            return
        
        logger.info("Starting news sentiment analysis", extra={"symbols": len(symbols)})
        
        for symbol in symbols:
            try:
                # Analyze news
                sentiment = service.analyze_news(symbol, days=7)
                
                if sentiment:
                    # Generate signal
                    signal = service.generate_signal(symbol, sentiment)
                    
                    if signal:
                        logger.info("News signal generated", extra={
                            "symbol": symbol,
                            "direction": signal.direction,
                            "strength": f"{signal.strength:.3f}"
                        })
                
            except Exception as e:
                logger.error("News sentiment analysis failed", extra={
                    "symbol": symbol,
                    "error": str(e)
                })
        
        logger.info("News sentiment analysis complete")
    
    # Schedule job: Every 15 minutes during market hours
    # Cron: */15 9-15 * * MON-FRI (every 15 min, 9 AM - 3 PM, weekdays)
    # Note: APScheduler uses UTC, so adjust for EST (UTC-5)
    scheduler.add_job(
        analyze_all_symbols,
        CronTrigger(minute='*/15', hour='14-20', day_of_week='0-4'),  # 9:30 AM - 4:00 PM EST
        id='news_sentiment_analysis',
        name='News Sentiment Analysis',
        replace_existing=True,
        max_instances=1
    )
    
    logger.info("News sentiment scheduler configured")
