"""Tests for scheduler and market hours."""

import pytest
from datetime import datetime, timedelta
import pytz
from services.ingestion.market_hours import MarketHours, IST


class TestMarketHours:
    """Tests for market hours utility."""
    
    def test_market_open_during_hours(self):
        """Test market open detection during market hours."""
        # Monday 10:00 IST
        dt = datetime(2024, 1, 15, 10, 0, tzinfo=IST)
        assert MarketHours.is_market_open(dt) == True
    
    def test_market_closed_before_open(self):
        """Test market closed before opening."""
        # Monday 09:00 IST (before 09:15)
        dt = datetime(2024, 1, 15, 9, 0, tzinfo=IST)
        assert MarketHours.is_market_open(dt) == False
    
    def test_market_closed_after_close(self):
        """Test market closed after closing."""
        # Monday 16:00 IST (after 15:30)
        dt = datetime(2024, 1, 15, 16, 0, tzinfo=IST)
        assert MarketHours.is_market_open(dt) == False
    
    def test_market_closed_weekend(self):
        """Test market closed on weekend."""
        # Saturday 10:00 IST
        dt = datetime(2024, 1, 20, 10, 0, tzinfo=IST)
        assert MarketHours.is_market_open(dt) == False
    
    def test_next_market_open_today(self):
        """Test next market open is today if before open."""
        # Monday 09:00 IST
        dt = datetime(2024, 1, 15, 9, 0, tzinfo=IST)
        next_open = MarketHours.next_market_open(dt)
        
        assert next_open.day == 15
        assert next_open.hour == 9
        assert next_open.minute == 15
    
    def test_next_market_open_tomorrow(self):
        """Test next market open is tomorrow if after close."""
        # Monday 16:00 IST
        dt = datetime(2024, 1, 15, 16, 0, tzinfo=IST)
        next_open = MarketHours.next_market_open(dt)
        
        assert next_open.day == 16
        assert next_open.hour == 9
        assert next_open.minute == 15
    
    def test_next_market_open_skip_weekend(self):
        """Test next market open skips weekend."""
        # Friday 16:00 IST
        dt = datetime(2024, 1, 19, 16, 0, tzinfo=IST)
        next_open = MarketHours.next_market_open(dt)
        
        # Should be Monday
        assert next_open.weekday() == 0
        assert next_open.hour == 9
        assert next_open.minute == 15
    
    def test_next_market_close_today(self):
        """Test next market close is today if before close."""
        # Monday 10:00 IST
        dt = datetime(2024, 1, 15, 10, 0, tzinfo=IST)
        next_close = MarketHours.next_market_close(dt)
        
        assert next_close.day == 15
        assert next_close.hour == 15
        assert next_close.minute == 30
    
    def test_next_market_close_tomorrow(self):
        """Test next market close is tomorrow if after close."""
        # Monday 16:00 IST
        dt = datetime(2024, 1, 15, 16, 0, tzinfo=IST)
        next_close = MarketHours.next_market_close(dt)
        
        assert next_close.day == 16
        assert next_close.hour == 15
        assert next_close.minute == 30
