"""BSE (Bombay Stock Exchange) data adapter."""

import requests
from datetime import datetime
from common.logging import get_logger

logger = get_logger(__name__)

class BSEAdapter:
    """Adapter for BSE API."""
    
    BASE_URL = "https://www.bseindia.com/api/quote"
    
    def __init__(self, config: dict):
        self.config = config
        self.timeout = config.get('timeout', 10)
    
    def fetch_prices(self, symbol: str, start: datetime, end: datetime):
        """Fetch price data from BSE."""
        try:
            bse_symbol = self._get_bse_code(symbol)
            
            response = requests.get(
                f"{self.BASE_URL}?scripcode={bse_symbol}",
                timeout=self.timeout
            )
            response.raise_for_status()
            
            data = response.json()
            candles = self._parse_response(data, symbol)
            
            return {
                'symbol': symbol,
                'candles': candles,
                'source': 'bse'
            }
            
        except Exception as e:
            logger.error(f"BSE fetch failed for {symbol}: {str(e)}")
            raise
    
    def _get_bse_code(self, symbol: str) -> str:
        """Convert symbol to BSE code."""
        return symbol
    
    def _parse_response(self, data: dict, symbol: str) -> list:
        """Parse BSE API response."""
        candles = []
        
        try:
            if 'data' in data:
                record = data['data']
                
                candle = {
                    'symbol': symbol,
                    'timestamp': datetime.now(),
                    'open': float(record.get('open', 0)),
                    'high': float(record.get('high', 0)),
                    'low': float(record.get('low', 0)),
                    'close': float(record.get('close', 0)),
                    'volume': int(record.get('volume', 0)),
                    'source': 'bse'
                }
                candles.append(candle)
        
        except Exception as e:
            logger.error(f"Failed to parse BSE response: {str(e)}")
        
        return candles
    
    def test_connection(self) -> bool:
        """Test BSE API connection."""
        try:
            response = requests.get(
                f"{self.BASE_URL}?scripcode=500325",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
