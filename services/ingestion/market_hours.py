"""Market hours utility for IST-aware scheduling."""

from datetime import datetime, time
import pytz


IST = pytz.timezone('Asia/Kolkata')


class MarketHours:
    """IST market hours utility."""
    
    # NSE/BSE market hours (IST)
    MARKET_OPEN = time(9, 15)
    MARKET_CLOSE = time(15, 30)
    
    @staticmethod
    def is_market_open(dt: datetime | None = None) -> bool:
        """Check if market is currently open."""
        if dt is None:
            dt = datetime.now(IST)
        else:
            if dt.tzinfo is None:
                dt = IST.localize(dt)
            else:
                dt = dt.astimezone(IST)
        
        # Market closed on weekends
        if dt.weekday() >= 5:
            return False
        
        # Check market hours
        market_open = dt.replace(
            hour=MarketHours.MARKET_OPEN.hour,
            minute=MarketHours.MARKET_OPEN.minute,
            second=0,
            microsecond=0
        )
        market_close = dt.replace(
            hour=MarketHours.MARKET_CLOSE.hour,
            minute=MarketHours.MARKET_CLOSE.minute,
            second=0,
            microsecond=0
        )
        
        return market_open <= dt <= market_close
    
    @staticmethod
    def next_market_open(dt: datetime | None = None) -> datetime:
        """Get next market open time."""
        if dt is None:
            dt = datetime.now(IST)
        else:
            if dt.tzinfo is None:
                dt = IST.localize(dt)
            else:
                dt = dt.astimezone(IST)
        
        # If before market open today and it's a weekday
        market_open = dt.replace(
            hour=MarketHours.MARKET_OPEN.hour,
            minute=MarketHours.MARKET_OPEN.minute,
            second=0,
            microsecond=0
        )
        
        if dt < market_open and dt.weekday() < 5:
            return market_open
        
        # Find next market day
        from datetime import timedelta
        next_day = dt + timedelta(days=1)
        while next_day.weekday() >= 5:
            next_day += timedelta(days=1)
        
        return next_day.replace(
            hour=MarketHours.MARKET_OPEN.hour,
            minute=MarketHours.MARKET_OPEN.minute,
            second=0,
            microsecond=0
        )
    
    @staticmethod
    def next_market_close(dt: datetime | None = None) -> datetime:
        """Get next market close time."""
        if dt is None:
            dt = datetime.now(IST)
        else:
            if dt.tzinfo is None:
                dt = IST.localize(dt)
            else:
                dt = dt.astimezone(IST)
        
        market_close = dt.replace(
            hour=MarketHours.MARKET_CLOSE.hour,
            minute=MarketHours.MARKET_CLOSE.minute,
            second=0,
            microsecond=0
        )
        
        # If before market close today and it's a weekday
        if dt < market_close and dt.weekday() < 5:
            return market_close
        
        # Find next market day
        from datetime import timedelta
        next_day = dt + timedelta(days=1)
        while next_day.weekday() >= 5:
            next_day += timedelta(days=1)
        
        return next_day.replace(
            hour=MarketHours.MARKET_CLOSE.hour,
            minute=MarketHours.MARKET_CLOSE.minute,
            second=0,
            microsecond=0
        )
