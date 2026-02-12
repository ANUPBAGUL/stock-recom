"""IST (Indian Standard Time) timezone utilities."""

from datetime import datetime, timezone, timedelta
from typing import Optional

IST = timezone(timedelta(hours=5, minutes=30))
MARKET_HOURS_START = "09:15"
MARKET_HOURS_END = "15:30"


def get_ist_now() -> datetime:
    """Get current time in IST (UTC+5:30)."""
    return datetime.now(IST)


def to_ist(dt: datetime) -> datetime:
    """Convert datetime to IST."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=IST)
    return dt.astimezone(IST)


def format_ist(dt: datetime) -> str:
    """Format datetime as IST string."""
    ist_dt = to_ist(dt)
    return ist_dt.strftime("%Y-%m-%d %H:%M:%S IST")


def is_market_hours(dt: Optional[datetime] = None) -> bool:
    """Check if time is within market hours (09:15-15:30 IST, Mon-Fri)."""
    if dt is None:
        dt = get_ist_now()
    
    ist_dt = to_ist(dt)
    
    # Check weekday (0=Monday, 4=Friday)
    if ist_dt.weekday() > 4:
        return False
    
    start_time = datetime.strptime(MARKET_HOURS_START, "%H:%M").time()
    end_time = datetime.strptime(MARKET_HOURS_END, "%H:%M").time()
    
    return start_time <= ist_dt.time() <= end_time
