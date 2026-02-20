"""News data ingestion adapter."""

from datetime import datetime, timedelta
from typing import Optional
import requests
from common.logging import get_logger
from services.ingestion.news_cache import NewsCache

logger = get_logger(__name__)


class NewsAPIAdapter:
    """Adapter for fetching news from NewsAPI."""
    
    def __init__(self, config: dict):
        """Initialize NewsAPI adapter.
        
        Args:
            config: Configuration with 'api_key' and optional 'base_url'
        """
        self.api_key = config.get('api_key', '')
        self.base_url = config.get('base_url', 'https://newsapi.org/v2')
        self.timeout = config.get('timeout', 10)
        self.cache = NewsCache(ttl_hours=24)
    
    def fetch_news(self, symbol: str, days: int = 7) -> list[dict]:
        """Fetch news articles for a stock symbol.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE', 'TCS')
            days: Number of days to look back
            
        Returns:
            List of news articles with title, description, source, url, published_at
        """
        # Check cache first
        cached = self.cache.get(symbol)
        if cached:
            return cached
        
        if not self.api_key:
            logger.error("NewsAPI key not configured - cannot fetch real data")
            return []
        
        try:
            # Map Indian stock symbols to company names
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
            
            query = company_names.get(symbol, symbol)
            from_date = (datetime.utcnow() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            url = f"{self.base_url}/everything"
            params = {
                'q': query,
                'from': from_date,
                'sortBy': 'publishedAt',
                'language': 'en',
                'apiKey': self.api_key,
                'pageSize': 50
            }
            
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            if data.get('status') != 'ok':
                logger.error(f"NewsAPI error: {data.get('message')}")
                return []
            
            articles = []
            for article in data.get('articles', []):
                articles.append({
                    'symbol': symbol,
                    'company_name': company_names.get(symbol, symbol),
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', 'Unknown'),
                    'published_at': article.get('publishedAt'),
                    'content': article.get('content', '')
                })
            
            # Cache the results
            self.cache.set(symbol, articles)
            logger.info(f"Fetched {len(articles)} articles for {symbol}")
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch news for {symbol}: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error processing news for {symbol}: {str(e)}")
            return []
    
    def test_connection(self) -> bool:
        """Test API connection.
        
        Returns:
            True if connection successful
        """
        if not self.api_key:
            logger.error("No API key configured")
            return False
        
        try:
            url = f"{self.base_url}/top-headlines"
            params = {
                'country': 'in',
                'apiKey': self.api_key,
                'pageSize': 1
            }
            response = requests.get(url, params=params, timeout=self.timeout)
            return response.status_code == 200
        except:
            return False
