"""News data ingestion service with 7-day filter."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import text
from common.logging import get_logger
from models import NewsRaw
from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter
from services.ingestion.sources.google_news_adapter import GoogleNewsAdapter

logger = get_logger(__name__)


class NewsIngestionService:
    """Service for ingesting news data (last 7 days only)."""
    
    def __init__(self, config: dict, db: Session):
        """Initialize news ingestion service.
        
        Args:
            config: Configuration with NewsAPI settings (from YAML)
            db: Database session
        """
        self.db = db
        news_api_config = config.get('news_api', {})
        self.newsapi_adapter = NewsAPIAdapter(news_api_config)
        self.google_news_adapter = GoogleNewsAdapter({})
        self.max_age_days = 7
    
    def cleanup_old_articles(self):
        """Remove articles older than 7 days."""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=self.max_age_days)
            deleted = self.db.query(NewsRaw).filter(
                NewsRaw.published_at < cutoff_date
            ).delete()
            self.db.commit()
            if deleted > 0:
                logger.info(f"Cleaned up {deleted} articles older than {self.max_age_days} days")
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to cleanup old articles: {str(e)}")
    
    def is_article_within_window(self, article: dict) -> bool:
        """Check if article is within 7-day window."""
        try:
            pub_date = article['published_at']
            if isinstance(pub_date, str):
                pub_date = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
            
            cutoff_date = datetime.utcnow() - timedelta(days=self.max_age_days)
            return pub_date >= cutoff_date
        except:
            return False
    
    def ingest_news(self, symbol: str, days: int = 7) -> int:
        """Fetch and ingest news for a symbol (last 7 days only).
        
        Args:
            symbol: Stock symbol
            days: Number of days to look back (max 7)
            
        Returns:
            Number of articles ingested
        """
        # Enforce 7-day maximum
        days = min(days, self.max_age_days)
        
        try:
            # Try NewsAPI first
            articles = self.newsapi_adapter.fetch_news(symbol, days=days)
            
            # Fallback to Google News if NewsAPI fails or returns empty
            if not articles:
                logger.info(f"NewsAPI returned no results for {symbol}, trying Google News")
                articles = self.google_news_adapter.fetch_news(symbol, days=days)
            
            if not articles:
                logger.warning(f"No articles fetched for {symbol} from any source")
                return 0
            
            inserted = 0
            for article in articles:
                # Filter: only articles from last 7 days
                if not self.is_article_within_window(article):
                    logger.debug(f"Skipping article older than {self.max_age_days} days: {article['title'][:50]}")
                    continue
                
                # Check if already exists
                existing = self.db.query(NewsRaw).filter(
                    NewsRaw.title == article['title'],
                    NewsRaw.symbol == symbol
                ).first()
                
                if existing:
                    continue
                
                # Insert new article
                pub_date = article['published_at']
                if isinstance(pub_date, str):
                    pub_date = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                
                news_item = NewsRaw(
                    symbol=symbol,
                    company_name=article.get('company_name', symbol),
                    title=article['title'],
                    description=article['description'],
                    url=article['url'],
                    source=article['source'],
                    published_at=pub_date,
                    sentiment=None,
                    created_at=datetime.utcnow()
                )
                self.db.add(news_item)
                inserted += 1
            
            self.db.commit()
            logger.info(f"Ingested {inserted} articles for {symbol} (within last {self.max_age_days} days)")
            return inserted
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to ingest news for {symbol}: {str(e)}")
            return 0
    
    def ingest_all_symbols(self, symbols: list[str], days: int = 7) -> dict:
        """Ingest news for multiple symbols (last 7 days only).
        
        Args:
            symbols: List of stock symbols
            days: Number of days to look back (max 7)
            
        Returns:
            Dictionary with ingestion results
        """
        # Cleanup old articles first
        self.cleanup_old_articles()
        
        results = {'total': 0, 'by_symbol': {}}
        
        for symbol in symbols:
            count = self.ingest_news(symbol, days=days)
            results['by_symbol'][symbol] = count
            results['total'] += count
        
        logger.info(f"News ingestion complete: {results['total']} articles (last {self.max_age_days} days)")
        return results
