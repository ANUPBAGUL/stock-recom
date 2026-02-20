"""Google News RSS adapter - free alternative to NewsAPI."""

from datetime import datetime, timedelta
import feedparser
from urllib.parse import quote
from common.logging import get_logger

logger = get_logger(__name__)


class GoogleNewsAdapter:
    """Adapter for fetching news from Google News RSS (free)."""
    
    def __init__(self, config: dict):
        """Initialize Google News adapter.
        
        Args:
            config: Configuration (no API key needed)
        """
        self.base_url = "https://news.google.com/rss/search"
        self.timeout = config.get('timeout', 10)
    
    def fetch_news(self, symbol: str, days: int = 7) -> list[dict]:
        """Fetch news articles for a stock symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'TCS')
            days: Number of days to look back
            
        Returns:
            List of news articles
        """
        company_names = {
            'RELIANCE': 'Reliance Industries',
            'TCS': 'Tata Consultancy Services',
            'INFY': 'Infosys',
            'WIPRO': 'Wipro',
            'HDFC': 'HDFC Bank',
            'ICICIBANK': 'ICICI Bank',
            'AXIS': 'Axis Bank',
            'MARUTI': 'Maruti Suzuki',
            'BAJAJFINSV': 'Bajaj Finserv',
            'SBIN': 'State Bank of India',
            'LT': 'Larsen & Toubro'
        }
        
        try:
            query = company_names.get(symbol, symbol)
            # Properly encode the query for URL
            encoded_query = quote(query)
            url = f"{self.base_url}?q={encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"
            
            feed = feedparser.parse(url)
            if feed.bozo:
                logger.warning(f"Feed parsing warning for {symbol}: {feed.bozo_exception}")
            
            articles = []
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            for entry in feed.entries[:50]:
                try:
                    pub_date = datetime(*entry.published_parsed[:6]) if hasattr(entry, 'published_parsed') else datetime.utcnow()
                    
                    if pub_date < cutoff_date:
                        continue
                    
                    articles.append({
                        'symbol': symbol,
                        'company_name': company_names.get(symbol, symbol),
                        'title': entry.get('title', ''),
                        'description': entry.get('summary', ''),
                        'url': entry.get('link', ''),
                        'source': entry.get('source', {}).get('title', 'Google News'),
                        'published_at': pub_date.isoformat(),
                        'content': entry.get('summary', '')
                    })
                except Exception as e:
                    logger.debug(f"Error parsing entry for {symbol}: {str(e)}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles for {symbol} from Google News")
            return articles
            
        except Exception as e:
            logger.error(f"Failed to fetch news for {symbol}: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """Test connection (always works for RSS)."""
        return True
