"""NSE (National Stock Exchange) direct API adapter."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle
import requests


class NSEAdapter(BaseDataSourceAdapter):
    """NSE direct API adapter for Indian stock market data."""
    
    BASE_URL = "https://www.nseindia.com/api"
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from NSE.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            clean_symbol = symbol.replace('.NS', '')
            
            url = f"{self.BASE_URL}/quote-equity?symbol={clean_symbol}"
            
            response = self.session.get(
                url,
                timeout=self.config.get('timeout', 10)
            )
            response.raise_for_status()
            
            data = response.json()
            
            if 'pricebandupper' not in data:
                raise Exception(f"No data returned for {symbol}")
            
            candles = []
            
            # NSE API returns current quote, fetch historical via alternative endpoint
            hist_url = f"{self.BASE_URL}/historical-data?symbol={clean_symbol}&from={start.date()}&to={end.date()}"
            
            hist_response = self.session.get(
                hist_url,
                timeout=self.config.get('timeout', 10)
            )
            
            if hist_response.status_code == 200:
                hist_data = hist_response.json()
                
                for record in hist_data.get('data', []):
                    try:
                        timestamp = datetime.strptime(record['date'], '%d-%b-%Y')
                        
                        if start <= timestamp <= end:
                            candles.append(PriceCandle(
                                symbol=symbol,
                                timestamp=timestamp,
                                open=float(record['open']),
                                high=float(record['high']),
                                low=float(record['low']),
                                close=float(record['close']),
                                volume=int(record['volume']),
                                source='nse'
                            ))
                    except (ValueError, KeyError):
                        continue
            
            if not candles:
                raise Exception(f"No valid candles for {symbol}")
            
            return PriceData(
                symbol=symbol,
                candles=candles,
                source='nse',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"NSE fetch failed for {symbol}: {e}")
            raise Exception(f"NSE error: {e}")
    
    def test_connection(self) -> bool:
        """Test NSE connection."""
        try:
            url = f"{self.BASE_URL}/quote-equity?symbol=RELIANCE"
            response = self.session.get(url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"NSE connection test failed: {e}")
            return False
