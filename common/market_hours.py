"""Indian market hours and timezone utilities."""

import pytz
from datetime import datetime, time, timedelta
from typing import Optional

IST_TIMEZONE = pytz.timezone('Asia/Kolkata')

class IndianMarketHours:
    """NSE/BSE market hours in IST."""
    
    MARKET_OPEN = time(9, 15)
    MARKET_CLOSE = time(15, 30)
    TRADING_DAYS = [0, 1, 2, 3, 4]  # Mon-Fri
    
    HOLIDAYS_2024 = [
        datetime(2024, 1, 26).date(),
        datetime(2024, 3, 8).date(),
        datetime(2024, 3, 25).date(),
        datetime(2024, 4, 11).date(),
        datetime(2024, 4, 17).date(),
        datetime(2024, 4, 21).date(),
        datetime(2024, 5, 23).date(),
        datetime(2024, 8, 15).date(),
        datetime(2024, 8, 26).date(),
        datetime(2024, 9, 16).date(),
        datetime(2024, 10, 2).date(),
        datetime(2024, 10, 12).date(),
        datetime(2024, 10, 31).date(),
        datetime(2024, 11, 1).date(),
        datetime(2024, 11, 15).date(),
        datetime(2024, 12, 25).date(),
    ]
    
    @staticmethod
    def is_trading_day(date: datetime) -> bool:
        """Check if date is a trading day."""
        if date.weekday() not in IndianMarketHours.TRADING_DAYS:
            return False
        if date.date() in IndianMarketHours.HOLIDAYS_2024:
            return False
        return True
    
    @staticmethod
    def is_market_hours(timestamp: datetime) -> bool:
        """Check if timestamp is during market hours."""
        ist_time = timestamp.astimezone(IST_TIMEZONE)
        if not IndianMarketHours.is_trading_day(ist_time):
            return False
        return (
            IndianMarketHours.MARKET_OPEN <= ist_time.time() <= 
            IndianMarketHours.MARKET_CLOSE
        )
    
    @staticmethod
    def get_ist_now() -> datetime:
        """Get current time in IST."""
        return datetime.now(IST_TIMEZONE)

def get_ist_now() -> datetime:
    """Get current time in IST."""
    return datetime.now(IST_TIMEZONE)
