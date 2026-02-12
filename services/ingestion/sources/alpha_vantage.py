"""Alpha Vantage data source adapter."""

from datetime import datetime
import requests
from .base import BaseDataSourceAdapter, PriceData, PriceCandle


class AlphaVantageAdapter(BaseDataSourceAdapter):
    """Alpha Vantage API adapter."""
    
    BASE_URL = "https://www.alphavantage.co/query"
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch intraday prices from Alpha Vantage.
        
        Args:
            symbol: Stock symbol
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        params = {
            'function': 'TIME_SERIES_INTRADAY',
            'symbol': symbol,
            'interval': '5min',
            'apikey': self.config.get('api_key'),
            'outputsize': 'full'
        }
        
        try:
            data = self._make_request(self.BASE_URL, params)
            
            # Check for API errors
            if 'Error Message' in data:
                raise Exception(f"Alpha Vantage error: {data['Error Message']}")
            
            if 'Note' in data:  # Rate limit message
                raise Exception("Alpha Vantage rate limit exceeded")
            
            # Parse response
            time_series = data.get('Time Series (5min)', {})
            
            prices = []
            for timestamp_str, values in time_series.items():
                try:
                    dt = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                    
                    if start <= dt <= end:
                        prices.append(PriceCandle(
                            symbol=symbol,
                            timestamp=dt,
                            open=float(values['1. open']),
                            high=float(values['2. high']),
                            low=float(values['3. low']),
                            close=float(values['4. close']),
                            volume=int(values['5. volume']),
                            source='alpha_vantage'
                        ))
                except (ValueError, KeyError):
                    continue
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='alpha_vantage',
                fetched_at=datetime.utcnow()
            )
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Alpha Vantage request failed: {e}")
    
    def test_connection(self) -> bool:
        """Test Alpha Vantage API connection.
        
        Returns:
            True if connection successful
        """
        try:
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': 'AAPL',
                'apikey': self.config.get('api_key')
            }
            data = self._make_request(self.BASE_URL, params, timeout=5)
            return 'Global Quote' in data
        except Exception:
            return False
