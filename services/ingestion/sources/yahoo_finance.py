"""Yahoo Finance data source adapter."""

from datetime import datetime
from .base import BaseDataSourceAdapter, PriceData, PriceCandle


class YahooFinanceAdapter(BaseDataSourceAdapter):
    """Yahoo Finance adapter using yfinance library."""
    
    def fetch_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> PriceData:
        """Fetch prices from Yahoo Finance.
        
        Args:
            symbol: Stock symbol
            start: Start datetime
            end: End datetime
            
        Returns:
            PriceData with candles
        """
        try:
            import yfinance as yf
            
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start,
                end=end,
                interval='5m'
            )
            
            if df.empty:
                raise Exception(f"No data returned for {symbol}")
            
            prices = []
            for timestamp, row in df.iterrows():
                prices.append(PriceCandle(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=int(row['Volume']),
                    source='yahoo_finance'
                ))
            
            return PriceData(
                symbol=symbol,
                candles=prices,
                source='yahoo_finance',
                fetched_at=datetime.utcnow()
            )
            
        except Exception as e:
            raise Exception(f"Yahoo Finance error: {e}")
    
    def test_connection(self) -> bool:
        """Test Yahoo Finance connection.
        
        Returns:
            True if connection successful
        """
        try:
            import yfinance as yf
            ticker = yf.Ticker('AAPL')
            info = ticker.info
            return 'symbol' in info
        except Exception:
            return False
