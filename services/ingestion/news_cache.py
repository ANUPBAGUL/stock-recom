"""News caching layer to reduce API calls."""

from datetime import datetime, timedelta
import json
import os
from common.logging import get_logger

logger = get_logger(__name__)


class NewsCache:
    """Simple file-based cache for news articles."""
    
    def __init__(self, cache_dir: str = '.news_cache', ttl_hours: int = 24):
        """Initialize cache.
        
        Args:
            cache_dir: Directory to store cache files
            ttl_hours: Time-to-live for cache entries (hours)
        """
        self.cache_dir = cache_dir
        self.ttl = timedelta(hours=ttl_hours)
        
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
    
    def get_cache_file(self, symbol: str) -> str:
        """Get cache file path for symbol."""
        return os.path.join(self.cache_dir, f"{symbol}_news.json")
    
    def get(self, symbol: str) -> list[dict] | None:
        """Get cached articles for symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Cached articles or None if expired/missing
        """
        cache_file = self.get_cache_file(symbol)
        
        if not os.path.exists(cache_file):
            return None
        
        try:
            with open(cache_file, 'r') as f:
                data = json.load(f)
            
            # Check if cache is expired
            cached_at = datetime.fromisoformat(data['cached_at'])
            if datetime.utcnow() - cached_at > self.ttl:
                logger.debug(f"Cache expired for {symbol}")
                return None
            
            logger.debug(f"Cache hit for {symbol}: {len(data['articles'])} articles")
            return data['articles']
        
        except Exception as e:
            logger.debug(f"Error reading cache for {symbol}: {str(e)}")
            return None
    
    def set(self, symbol: str, articles: list[dict]) -> None:
        """Cache articles for symbol.
        
        Args:
            symbol: Stock symbol
            articles: List of articles to cache
        """
        cache_file = self.get_cache_file(symbol)
        
        try:
            data = {
                'symbol': symbol,
                'cached_at': datetime.utcnow().isoformat(),
                'articles': articles
            }
            
            with open(cache_file, 'w') as f:
                json.dump(data, f)
            
            logger.debug(f"Cached {len(articles)} articles for {symbol}")
        
        except Exception as e:
            logger.error(f"Error caching articles for {symbol}: {str(e)}")
    
    def clear(self, symbol: str = None) -> None:
        """Clear cache.
        
        Args:
            symbol: Clear specific symbol or all if None
        """
        if symbol:
            cache_file = self.get_cache_file(symbol)
            if os.path.exists(cache_file):
                os.remove(cache_file)
                logger.info(f"Cleared cache for {symbol}")
        else:
            for file in os.listdir(self.cache_dir):
                if file.endswith('_news.json'):
                    os.remove(os.path.join(self.cache_dir, file))
            logger.info("Cleared all news cache")
