"""Optimized news ingestion with sliding window strategy."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from common.logging import get_logger
from models import NewsRaw
from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter
from services.ingestion.sources.google_news_adapter import GoogleNewsAdapter

logger = get_logger(__name__)


class OptimizedNewsIngestionService:
    """Service for ingesting only new news articles."""
    
    def __init__(self, config: dict, db: Session):
        """Initialize optimized news ingestion service.
        
        Args:
            config: Configuration with NewsAPI settings
            db: Database session
        """
        self.db = db
        news_api_config = config.get('news_api', {})
        self.newsapi_adapter = NewsAPIAdapter(news_api_config)
        self.google_news_adapter = GoogleNewsAdapter({})
    
    def get_last_fetch_time(self, symbol: str) -> datetime:
        """Get timestamp of last fetched article for symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Last fetch time or 30 minutes ago if no articles exist
        """
        result = self.db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol
        ).order_by(NewsRaw.published_at.desc()).first()
        
        if result:
            # Fetch from 5 minutes before last article (overlap for safety)
            return result.published_at - timedelta(minutes=5)
        
        # First time: fetch from last 30 minutes
        return datetime.utcnow() - timedelta(minutes=30)
    
    def ingest_new_news(self, symbol: str) -> int:
        """Fetch and ingest only NEW news for a symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Number of new articles ingested
        """
        try:
            last_fetch = self.get_last_fetch_time(symbol)
            minutes_back = int((datetime.utcnow() - last_fetch).total_seconds() / 60)
            
            # Fetch from last fetch time (max 30 minutes)
            fetch_days = max(1, minutes_back // 1440)  # Convert to days
            
            logger.info(f"Fetching news for {symbol} from last {minutes_back} minutes")
            
            # Try NewsAPI first
            articles = self.newsapi_adapter.fetch_news(symbol, days=fetch_days)
            
            # Fallback to Google News if needed
            if not articles:
                logger.info(f"NewsAPI returned no results for {symbol}, trying Google News")
                articles = self.google_news_adapter.fetch_news(symbol, days=fetch_days)
            
            if not articles:
                logger.warning(f"No new articles for {symbol}")
                return 0
            
            # Filter articles newer than last fetch
            new_articles = [
                a for a in articles 
                if datetime.fromisoformat(a['published_at'].replace('Z', '+00:00')) > last_fetch
            ]
            
            inserted = 0
            for article in new_articles:
                # Check if already exists (by title + symbol)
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
            logger.info(f"Ingested {inserted} new articles for {symbol} (filtered from {len(new_articles)} candidates)")
            return inserted
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to ingest news for {symbol}: {str(e)}")
            return 0
    
    def ingest_all_symbols(self, symbols: list[str]) -> dict:
        """Ingest new news for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            
        Returns:
            Dictionary with ingestion results
        """
        results = {'total': 0, 'by_symbol': {}}
        
        for symbol in symbols:
            count = self.ingest_new_news(symbol)
            results['by_symbol'][symbol] = count
            results['total'] += count
        
        logger.info(f"News ingestion complete: {results['total']} new articles")
        return results
