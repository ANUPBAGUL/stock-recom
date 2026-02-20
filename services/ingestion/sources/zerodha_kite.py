"""Zerodha Kite API adapter for Indian market."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle


class ZerodhaKiteAdapter(BaseDataSourceAdapter):
    """Zerodha Kite API adapter for NSE/BSE data."""
    
    def __init__(self, config: dict):
        super().__init__(config)
        try:
            from kiteconnect import KiteConnect
            self.kite = KiteConnect(api_key=config.get('api_key'))
            self.kite.set_access_token(config.get('access_token'))
        except ImportError:
            raise Exception("kiteconnect library not installed. Install with: pip install kiteconnect")
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from Zerodha Kite.
        
        Args:
            symbol: Stock symbol (e.g., 'RELIANCE' or 'NSE:RELIANCE')
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            kite_symbol = self._convert_symbol_format(symbol)
            instrument_token = self._get_instrument_token(kite_symbol)
            
            candles = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=start,
                to_date=end,
                interval='5minute'
            )
            
            if not candles:
                raise Exception(f"No data returned for {symbol}")
            
            prices = []
            for candle in candles:
                prices.append(PriceCandle(
                    symbol=symbol,
                    timestamp=candle['date'],
                    open=float(candle['open']),
                    high=float(candle['high']),
                    low=float(candle['low']),
                    close=float(candle['close']),
                    volume=int(candle['volume']),
                    source='zerodha_kite'
                ))
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='zerodha_kite',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            self.logger.error(f"Zerodha Kite fetch failed for {symbol}: {e}")
            raise Exception(f"Zerodha Kite error: {e}")
    
    def test_connection(self) -> bool:
        """Test Zerodha Kite connection."""
        try:
            profile = self.kite.profile()
            return profile is not None
        except Exception as e:
            self.logger.error(f"Zerodha Kite connection test failed: {e}")
            return False
    
    def _convert_symbol_format(self, symbol: str) -> str:
        """Convert symbol format to Zerodha format."""
        if ':' in symbol:
            return symbol
        
        if symbol.endswith('.NS'):
            return f"NSE:{symbol[:-3]}"
        elif symbol.endswith('.BO'):
            return f"BSE:{symbol[:-3]}"
        
        return f"NSE:{symbol}"
    
    def _get_instrument_token(self, symbol: str) -> int:
        """Get instrument token for symbol."""
        instruments = self.kite.instruments()
        for inst in instruments:
            if inst['tradingsymbol'] == symbol.split(':')[1]:
                return inst['instrument_token']
        raise Exception(f"Instrument not found: {symbol}")
