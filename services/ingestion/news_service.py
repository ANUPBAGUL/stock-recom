"""News data ingestion service."""

from datetime import datetime
from sqlalchemy.orm import Session
from common.logging import get_logger
from models import NewsRaw
from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter

logger = get_logger(__name__)


class NewsIngestionService:
    """Service for ingesting news data."""
    
    def __init__(self, config: dict, db: Session):
        """Initialize news ingestion service.
        
        Args:
            config: Configuration with NewsAPI settings (from YAML)
            db: Database session
        """
        self.db = db
        # Extract news_api config from the loaded YAML
        news_api_config = config.get('news_api', {})
        self.adapter = NewsAPIAdapter(news_api_config)
    
    def ingest_news(self, symbol: str, days: int = 7) -> int:
        """Fetch and ingest news for a symbol.
        
        Args:
            symbol: Stock symbol
            days: Number of days to look back
            
        Returns:
            Number of articles ingested
        """
        try:
            articles = self.adapter.fetch_news(symbol, days=days)
            if not articles:
                logger.warning(f"No articles fetched for {symbol}")
                return 0
            
            inserted = 0
            for article in articles:
                # Check if already exists
                existing = self.db.query(NewsRaw).filter(
                    NewsRaw.title == article['title'],
                    NewsRaw.symbol == symbol
                ).first()
                
                if existing:
                    continue
                
                # Insert new article
                news_item = NewsRaw(
                    symbol=symbol,
                    title=article['title'],
                    description=article['description'],
                    url=article['url'],
                    source=article['source'],
                    published_at=datetime.fromisoformat(article['published_at'].replace('Z', '+00:00')),
                    sentiment=None,
                    created_at=datetime.utcnow()
                )
                self.db.add(news_item)
                inserted += 1
            
            self.db.commit()
            logger.info(f"Ingested {inserted} articles for {symbol}")
            return inserted
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Failed to ingest news for {symbol}: {str(e)}")
            return 0
    
    def ingest_all_symbols(self, symbols: list[str], days: int = 7) -> dict:
        """Ingest news for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            days: Number of days to look back
            
        Returns:
            Dictionary with ingestion results
        """
        results = {'total': 0, 'by_symbol': {}}
        
        for symbol in symbols:
            count = self.ingest_news(symbol, days=days)
            results['by_symbol'][symbol] = count
            results['total'] += count
        
        logger.info(f"News ingestion complete: {results['total']} articles")
        return results
