"""
IST Timezone Guide for Indian Stock Market
===========================================

Indian Standard Time (IST) = UTC + 5:30

Market Hours:
- Open: 9:15 AM IST
- Close: 3:30 PM IST
- Duration: 6 hours 15 minutes
- Days: Monday - Friday (excluding holidays)

Equivalent in other timezones:
- 9:15 AM IST = 11:45 PM UTC (previous day)
- 3:30 PM IST = 10:00 AM UTC
"""

# TIMEZONE CONVERSIONS
# ====================

from common.timezone import (
    get_ist_now,
    get_utc_now,
    to_ist,
    to_utc,
    is_market_hours,
    get_next_market_open,
    get_market_close,
    format_ist,
    parse_ist
)

# Example 1: Get current time in IST
now_ist = get_ist_now()
print(f"Current time (IST): {format_ist(now_ist)}")
# Output: Current time (IST): 2024-01-15 14:30:45 IST

# Example 2: Convert UTC to IST
from datetime import datetime
import pytz

utc_time = datetime(2024, 1, 15, 9, 0, 0, tzinfo=pytz.UTC)
ist_time = to_ist(utc_time)
print(f"UTC {utc_time} = IST {ist_time}")
# Output: UTC 2024-01-15 09:00:00+00:00 = IST 2024-01-15 14:30:00+05:30

# Example 3: Check if market is open
if is_market_hours():
    print("Market is open")
else:
    print("Market is closed")

# Example 4: Get next market open
next_open = get_next_market_open()
print(f"Next market open: {format_ist(next_open)}")
# Output: Next market open: 2024-01-16 09:15:00 IST


# MARKET HOURS LOGIC
# ==================

# Market is open if:
# 1. Current time is between 9:15 AM and 3:30 PM IST
# 2. Current day is Monday-Friday
# 3. Not a market holiday

# Implementation:
def is_market_open_with_holidays(dt=None, holidays=None):
    """Check if market is open, considering holidays."""
    if holidays is None:
        holidays = []
    
    if dt is None:
        dt = get_ist_now()
    else:
        dt = to_ist(dt)
    
    # Check if holiday
    if dt.date() in holidays:
        return False
    
    # Check market hours
    return is_market_hours(dt)


# SCHEDULING JOBS IN IST
# ======================

# Example: Schedule job at 3:30 PM IST (market close)
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BackgroundScheduler()

# Job at market close (3:30 PM IST)
# Note: APScheduler uses system timezone, so convert IST to UTC
# 3:30 PM IST = 10:00 AM UTC
scheduler.add_job(
    func=market_close_job,
    trigger=CronTrigger(hour=10, minute=0, day_of_week='mon-fri'),
    timezone='UTC'
)

# Job at market open (9:15 AM IST)
# 9:15 AM IST = 3:45 AM UTC
scheduler.add_job(
    func=market_open_job,
    trigger=CronTrigger(hour=3, minute=45, day_of_week='mon-fri'),
    timezone='UTC'
)

# Job every 5 minutes during market hours
# Run at: 9:15, 9:20, 9:25, ..., 3:25, 3:30 IST
scheduler.add_job(
    func=fetch_data_job,
    trigger=CronTrigger(minute='*/5', hour='3-10', day_of_week='mon-fri'),
    timezone='UTC'
)


# STORING TIMESTAMPS IN DATABASE
# ===============================

# Best practice: Store all timestamps in UTC
# Convert to IST only for display

# Example:
from datetime import datetime
import pytz

# When storing:
now_ist = get_ist_now()
now_utc = to_utc(now_ist)
db.insert_price(symbol='AAPL', timestamp=now_utc, price=150.25)

# When retrieving:
row = db.get_price('AAPL')
timestamp_utc = row['timestamp']
timestamp_ist = to_ist(timestamp_utc)
print(f"Price at {format_ist(timestamp_ist)}: {row['price']}")


# HANDLING DAYLIGHT SAVING TIME
# ==============================

# India does NOT observe daylight saving time
# IST is always UTC + 5:30

# However, other markets do (US, Europe)
# When comparing times across markets, account for DST

# Example: US market opens at 9:30 AM EST
# EST = UTC - 5 (winter)
# EDT = UTC - 4 (summer)

# 9:30 AM EST = 7:00 PM IST (winter)
# 9:30 AM EDT = 7:00 PM IST (summer) - same!

# This is because:
# 9:30 AM EST = 2:30 PM UTC = 8:00 PM IST
# 9:30 AM EDT = 1:30 PM UTC = 7:00 PM IST

# So US market open is always 7:00 PM IST (approximately)


# COMMON TIMEZONE CONVERSIONS
# ============================

# IST to other timezones:
# 9:15 AM IST = 11:45 PM UTC (previous day)
# 9:15 AM IST = 3:45 AM GMT (same day)
# 9:15 AM IST = 4:45 AM CET (same day)
# 9:15 AM IST = 7:00 PM EST (previous day)
# 9:15 AM IST = 6:00 PM EDT (previous day)

# 3:30 PM IST = 10:00 AM UTC (same day)
# 3:30 PM IST = 10:00 AM GMT (same day)
# 3:30 PM IST = 11:00 AM CET (same day)
# 3:30 PM IST = 5:00 AM EST (same day)
# 3:30 PM IST = 4:00 AM EDT (same day)


# TESTING TIMEZONE LOGIC
# ======================

import pytest
from datetime import datetime
import pytz

def test_ist_conversion():
    """Test IST timezone conversions."""
    # Create UTC time
    utc_time = datetime(2024, 1, 15, 9, 0, 0, tzinfo=pytz.UTC)
    
    # Convert to IST
    ist_time = to_ist(utc_time)
    
    # Verify
    assert ist_time.hour == 14
    assert ist_time.minute == 30
    assert ist_time.tzinfo.zone == 'Asia/Kolkata'

def test_market_hours():
    """Test market hours detection."""
    # During market hours (2:00 PM IST)
    market_time = datetime(2024, 1, 15, 14, 0, 0, tzinfo=pytz.timezone('Asia/Kolkata'))
    assert is_market_hours(market_time) == True
    
    # Before market hours (8:00 AM IST)
    before_market = datetime(2024, 1, 15, 8, 0, 0, tzinfo=pytz.timezone('Asia/Kolkata'))
    assert is_market_hours(before_market) == False
    
    # After market hours (4:00 PM IST)
    after_market = datetime(2024, 1, 15, 16, 0, 0, tzinfo=pytz.timezone('Asia/Kolkata'))
    assert is_market_hours(after_market) == False
    
    # Weekend (Saturday)
    weekend = datetime(2024, 1, 13, 14, 0, 0, tzinfo=pytz.timezone('Asia/Kolkata'))
    assert is_market_hours(weekend) == False

def test_next_market_open():
    """Test next market open calculation."""
    # During market hours
    market_time = datetime(2024, 1, 15, 14, 0, 0, tzinfo=pytz.timezone('Asia/Kolkata'))
    next_open = get_next_market_open()
    
    # Should return today's open (already happened)
    assert next_open.hour == 9
    assert next_open.minute == 15


# BEST PRACTICES
# ==============

# 1. Always store timestamps in UTC
#    - Consistent across all timezones
#    - No ambiguity with DST
#    - Easy to convert to any timezone

# 2. Use timezone-aware datetime objects
#    - Always include tzinfo
#    - Never use naive datetime objects
#    - Use pytz for timezone handling

# 3. Convert to IST only for display
#    - Keep internal logic in UTC
#    - Convert to IST when showing to users
#    - Use format_ist() for consistent formatting

# 4. Test timezone logic thoroughly
#    - Test market hours detection
#    - Test timezone conversions
#    - Test edge cases (market open/close, weekends, holidays)

# 5. Document timezone assumptions
#    - Clearly state which timezone is used
#    - Document conversion logic
#    - Add comments for non-obvious conversions

# 6. Use centralized timezone utilities
#    - Don't hardcode timezone logic
#    - Use common.timezone module
#    - Reuse functions across codebase

# 7. Handle market holidays
#    - Maintain list of market holidays
#    - Check holidays before trading
#    - Update holidays annually


# MARKET HOLIDAYS 2024 (India)
# ============================

MARKET_HOLIDAYS_2024 = [
    '2024-01-26',  # Republic Day
    '2024-03-08',  # Maha Shivaratri
    '2024-03-25',  # Holi
    '2024-03-29',  # Good Friday
    '2024-04-11',  # Eid ul-Fitr
    '2024-04-17',  # Ram Navami
    '2024-04-21',  # Mahavir Jayanti
    '2024-05-23',  # Buddha Purnima
    '2024-06-17',  # Eid ul-Adha
    '2024-07-17',  # Muharram
    '2024-08-15',  # Independence Day
    '2024-08-26',  # Janmashtami
    '2024-09-16',  # Milad un-Nabi
    '2024-10-02',  # Gandhi Jayanti
    '2024-10-12',  # Dussehra
    '2024-10-31',  # Diwali
    '2024-11-01',  # Diwali (Day 2)
    '2024-11-15',  # Guru Nanak Jayanti
    '2024-12-25',  # Christmas
]


# INTEGRATION WITH INGESTION SERVICE
# ===================================

# Example: Fetch data only during market hours

from common.timezone import is_market_hours, get_time_to_market_open
import time

def fetch_data_during_market_hours(symbols):
    """Fetch data only during market hours."""
    if not is_market_hours():
        # Wait until market opens
        wait_time = get_time_to_market_open()
        print(f"Market closed. Waiting {wait_time.total_seconds()} seconds...")
        time.sleep(wait_time.total_seconds())
    
    # Fetch data
    for symbol in symbols:
        fetch_price_data(symbol)


# Example: Schedule jobs in IST

def schedule_market_jobs():
    """Schedule jobs for market hours."""
    scheduler = BackgroundScheduler()
    
    # Fetch data every 5 minutes during market hours
    scheduler.add_job(
        func=fetch_all_symbols,
        trigger=CronTrigger(minute='*/5', hour='3-10', day_of_week='mon-fri'),
        timezone='UTC',
        id='fetch_prices'
    )
    
    # Performance tracking at market close
    scheduler.add_job(
        func=track_performance,
        trigger=CronTrigger(hour=10, minute=0, day_of_week='mon-fri'),
        timezone='UTC',
        id='track_performance'
    )
    
    # Learning engine at 5:30 PM IST (11:00 AM UTC)
    scheduler.add_job(
        func=update_weights,
        trigger=CronTrigger(hour=11, minute=0, day_of_week='mon-fri'),
        timezone='UTC',
        id='update_weights'
    )
    
    scheduler.start()
    return scheduler
