"""NSE (National Stock Exchange) data adapter."""

import requests
from datetime import datetime
from common.logging import get_logger

logger = get_logger(__name__)

class NSEAdapter:
    """Adapter for NSE API."""
    
    BASE_URL = "https://www.nseindia.com/api/quote-equity"
    
    def __init__(self, config: dict):
        self.config = config
        self.timeout = config.get('timeout', 10)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
        }
    
    def fetch_prices(self, symbol: str, start: datetime, end: datetime):
        """Fetch price data from NSE."""
        try:
            nse_symbol = f"{symbol}.NS" if not symbol.endswith('.NS') else symbol
            
            response = requests.get(
                f"{self.BASE_URL}?symbol={nse_symbol}",
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            candles = self._parse_response(data, symbol)
            
            return {
                'symbol': symbol,
                'candles': candles,
                'source': 'nse'
            }
            
        except Exception as e:
            logger.error(f"NSE fetch failed for {symbol}: {str(e)}")
            raise
    
    def _parse_response(self, data: dict, symbol: str) -> list:
        """Parse NSE API response."""
        candles = []
        
        try:
            if 'data' in data and len(data['data']) > 0:
                record = data['data'][0]
                
                candle = {
                    'symbol': symbol,
                    'timestamp': datetime.now(),
                    'open': float(record.get('open', 0)),
                    'high': float(record.get('high', 0)),
                    'low': float(record.get('low', 0)),
                    'close': float(record.get('ltP', 0)),
                    'volume': int(record.get('volume', 0)),
                    'source': 'nse'
                }
                candles.append(candle)
        
        except Exception as e:
            logger.error(f"Failed to parse NSE response: {str(e)}")
        
        return candles
    
    def test_connection(self) -> bool:
        """Test NSE API connection."""
        try:
            response = requests.get(
                f"{self.BASE_URL}?symbol=RELIANCE.NS",
                headers=self.headers,
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
