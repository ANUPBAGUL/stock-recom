"""Angel Broking SmartAPI adapter for Indian market."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle


class AngelBrokingAdapter(BaseDataSourceAdapter):
    """Angel Broking SmartAPI adapter for NSE/BSE data."""
    
    def __init__(self, config: dict):
        super().__init__(config)
        try:
            from smartapi import SmartConnect
            self.smart_api = SmartConnect(api_key=config.get('api_key'))
            self.smart_api.generateSession(
                config.get('client_code'),
                config.get('password'),
                config.get('totp')
            )
        except ImportError:
            raise Exception("smartapi library not installed. Install with: pip install smartapi-python")
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from Angel Broking.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE' or 'NSE:RELIANCE')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            token = self._get_token(symbol)
            
            candles = self.smart_api.getCandleData(
                mode='LTP',
                exchangeTokens={
                    'NSE': [token] if symbol.endswith('.NS') else [],
                    'BSE': [token] if symbol.endswith('.BO') else []
                },
                interval='5minute',
                fromdate=start.isoformat(),
                todate=end.isoformat()
            )
            
            if not candles or 'data' not in candles:
                raise Exception(f"No data returned for {symbol}")
            
            prices = []
            for candle in candles['data']:
                timestamp = datetime.fromisoformat(candle['timestamp'])
                
                if start <= timestamp <= end:
                    prices.append(PriceCandle(
                        symbol=symbol,
                        timestamp=timestamp,
                        open=float(candle['open']),
                        high=float(candle['high']),
                        low=float(candle['low']),
                        close=float(candle['close']),
                        volume=int(candle['volume']),
                        source='angel_broking'
                    ))
            
            if not prices:
                raise Exception(f"No valid candles for {symbol}")
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='angel_broking',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"Angel Broking fetch failed for {symbol}: {e}")
            raise Exception(f"Angel Broking error: {e}")
    
    def test_connection(self) -> bool:
        """Test Angel Broking connection."""
        try:
            profile = self.smart_api.getProfile()
            return profile is not None
        except Exception as e:
            self.logger.error(f"Angel Broking connection test failed: {e}")
            return False
    
    def _get_token(self, symbol: str) -> str:
        """Get exchange token for symbol."""
        token_map = {
            'RELIANCE.NS': '99926000',
            'TCS.NS': '99926009',
            'INFY.NS': '99926037',
            'WIPRO.NS': '99926041',
            'HDFC.NS': '99926032',
            'ICICIBANK.NS': '99926052',
            'SBIN.NS': '99926069',
            'MARUTI.NS': '99926070',
            'BHARTIARTL.NS': '99926071',
            'BAJAJFINSV.NS': '99926072',
        }
        return token_map.get(symbol, symbol)
