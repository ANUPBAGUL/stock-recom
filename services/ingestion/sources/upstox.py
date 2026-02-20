"""Upstox data source adapter for Indian market."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle
import requests


class UpstoxAdapter(BaseDataSourceAdapter):
    """Upstox API adapter for NSE/BSE data."""
    
    BASE_URL = "https://api.upstox.com/v2"
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.api_key = config.get('api_key')
        self.access_token = config.get('access_token')
        self.headers = {
            'Accept': 'application/json',
            'Authorization': f'Bearer {self.access_token}'
        }
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from Upstox.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE.NS' or 'NSE_EQ|INE002A01018')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            upstox_symbol = self._convert_symbol_format(symbol)
            
            url = f"{self.BASE_URL}/historical-candle/intraday/{upstox_symbol}/5minute"
            
            params = {
                'from': start.isoformat(),
                'to': end.isoformat()
            }
            
            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                timeout=self.config.get('timeout', 10)
            )
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('status') != 'success':
                raise Exception(f"Upstox error: {data.get('message')}")
            
            candles = []
            for candle_data in data.get('data', {}).get('candles', []):
                timestamp = datetime.fromisoformat(candle_data[0].replace('Z', '+00:00'))
                
                if start <= timestamp <= end:
                    candles.append(PriceCandle(
                        symbol=symbol,
                        timestamp=timestamp,
                        open=float(candle_data[1]),
                        high=float(candle_data[2]),
                        low=float(candle_data[3]),
                        close=float(candle_data[4]),
                        volume=int(candle_data[5]),
                        source='upstox'
                    ))
            
            if not candles:
                raise Exception(f"No data returned for {symbol}")
            
            return PriceData(
                symbol=symbol,
                candles=candles,
                source='upstox',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"Upstox fetch failed for {symbol}: {e}")
            raise Exception(f"Upstox error: {e}")
    
    def test_connection(self) -> bool:
        """Test Upstox API connection."""
        try:
            url = f"{self.BASE_URL}/market-quote/"
            params = {'mode': 'LTP', 'symbol': 'NSE_EQ|INE002A01018'}
            
            response = requests.get(
                url,
                headers=self.headers,
                params=params,
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"Upstox connection test failed: {e}")
            return False
    
    def _convert_symbol_format(self, symbol: str) -> str:
        """Convert symbol format to Upstox format."""
        if '|' in symbol:
            return symbol
        
        symbol_map = {
            'RELIANCE.NS': 'NSE_EQ|INE002A01018',
            'TCS.NS': 'NSE_EQ|INE467B01029',
            'INFY.NS': 'NSE_EQ|INE009A01021',
            'WIPRO.NS': 'NSE_EQ|INE020A01038',
            'HDFC.NS': 'NSE_EQ|INE001A01036',
            'ICICIBANK.NS': 'NSE_EQ|INE090A01021',
            'SBIN.NS': 'NSE_EQ|INE062A01020',
            'MARUTI.NS': 'NSE_EQ|INE585B01010',
            'BHARTIARTL.NS': 'NSE_EQ|INE397D01024',
            'BAJAJFINSV.NS': 'NSE_EQ|INE296A01024',
        }
        return symbol_map.get(symbol, symbol)
