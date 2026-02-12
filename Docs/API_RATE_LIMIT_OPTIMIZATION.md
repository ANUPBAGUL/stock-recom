"""
API Rate Limit Optimization Strategy for Indian Market
======================================================

Problem:
- 1000+ symbols to fetch every 5 minutes
- Tight API rate limits (5-120 calls/min depending on source)
- Need 99%+ uptime during market hours (9:15 AM - 3:30 PM IST)

Solution: Multi-layered approach combining batching, caching, and smart scheduling.
"""

# LAYER 1: SYMBOL BATCHING
# ========================

# Example: 1000 symbols, 5 calls/min, 5-min interval
# Available calls: 5 calls/min × 5 min = 25 calls
# Symbols per call: 10 (batch size)
# Symbols per interval: 25 × 10 = 250 symbols

# Strategy:
# - Divide 1000 symbols into 4 groups of 250
# - Fetch group 1 in interval 1 (0-5 min)
# - Fetch group 2 in interval 2 (5-10 min)
# - Fetch group 3 in interval 3 (10-15 min)
# - Fetch group 4 in interval 4 (15-20 min)
# - Repeat cycle every 20 minutes

# Result: All symbols fetched every 20 minutes (instead of 5)
# Trade-off: Data is 0-20 minutes old instead of 0-5 minutes


# LAYER 2: INTELLIGENT CACHING
# =============================

# Cache Strategy:
# 1. Cache all fetched data with 5-minute TTL
# 2. If cache hit, use cached data (no API call)
# 3. If cache miss, fetch from API
# 4. Prioritize refresh for oldest data first

# Example:
# - Symbol A: cached 4 minutes ago (use cache)
# - Symbol B: cached 6 minutes ago (refresh from API)
# - Symbol C: never cached (fetch from API)

# Result: Reduces API calls by 60-80% during normal operation


# LAYER 3: SMART SCHEDULING
# ==========================

# Market Hours: 9:15 AM - 3:30 PM IST (6 hours 15 minutes)
# Total symbols: 1000
# Fetch interval: 20 minutes (due to rate limits)
# Fetches per day: 6.25 hours / 20 min = ~18 fetches

# Schedule:
# 9:15 AM: Fetch symbols 1-250
# 9:20 AM: Fetch symbols 251-500
# 9:25 AM: Fetch symbols 501-750
# 9:30 AM: Fetch symbols 751-1000
# 9:35 AM: Refresh symbols 1-250 (if needed)
# ... repeat

# Result: All symbols refreshed every 20 minutes


# LAYER 4: FALLBACK SOURCES
# ==========================

# Primary: Yahoo Finance (120 calls/min, can batch)
# Fallback 1: Alpha Vantage (5 calls/min, single symbol)
# Fallback 2: NSE India API (60 calls/min, can batch)

# Strategy:
# - Try Yahoo Finance first (highest rate limit)
# - If rate limited, use NSE India API
# - If both fail, use cached data
# - Never fail completely

# Result: Resilient to API failures


# LAYER 5: MARKET HOURS OPTIMIZATION
# ===================================

# IST Market Hours: 9:15 AM - 3:30 PM (6h 15m)
# Pre-market: 9:00 AM - 9:15 AM (warm cache)
# Post-market: 3:30 PM - 4:00 PM (final update)

# Strategy:
# - 9:00-9:15 AM: Warm cache with all symbols (no rate limit pressure)
# - 9:15-3:30 PM: Fetch on schedule (20-min cycle)
# - 3:30-4:00 PM: Final update for all symbols

# Result: Better data freshness at market open


# IMPLEMENTATION EXAMPLE
# ======================

from common.rate_limit import APIRateLimitOptimizer, get_config
from common.cache import InMemoryCache, PriceDataCache, SmartRefreshStrategy
from common.timezone import is_market_hours, get_ist_now

# Configuration
config = get_config('yahoo_finance')
optimizer = APIRateLimitOptimizer(config)
cache = InMemoryCache(max_entries=10000)
price_cache = PriceDataCache(cache)
refresh_strategy = SmartRefreshStrategy(max_age_seconds=300)

# Calculate strategy
symbols = ['AAPL', 'MSFT', 'GOOGL', ...]  # 1000 symbols
strategy = optimizer.calculate_fetch_strategy(
    total_symbols=len(symbols),
    interval_minutes=5
)

print(f"Strategy: {strategy}")
# Output:
# {
#     'total_symbols': 1000,
#     'calls_per_interval': 25,
#     'symbols_per_call': 10,
#     'symbols_per_interval': 250,
#     'intervals_needed': 4,
#     'total_time_minutes': 20,
#     'feasible': True
# }

# Get fetch schedule
schedule = optimizer.get_fetch_schedule(symbols, interval_minutes=5)

# Fetch with caching
for batch_info in schedule:
    batch_symbols = batch_info['symbols']
    
    for symbol in batch_symbols:
        # Try cache first
        cached = price_cache.get_prices(symbol)
        if cached:
            print(f"{symbol}: Using cached data")
            continue
        
        # Fetch from API
        try:
            data = fetch_from_api(symbol)
            price_cache.set_prices(symbol, data, ttl_seconds=300)
            print(f"{symbol}: Fetched from API")
        except RateLimitError:
            # Use cached data or skip
            print(f"{symbol}: Rate limited, using cache")


# EXPECTED RESULTS
# ================

# Before optimization:
# - 1000 symbols × 5 min = 200 API calls/min needed
# - Rate limit: 5-120 calls/min
# - Result: IMPOSSIBLE

# After optimization:
# - Batching: 200 calls → 25 calls/min (8x reduction)
# - Caching: 25 calls → 5-10 calls/min (2-5x reduction)
# - Total: 200 calls → 5-10 calls/min (20-40x reduction)
# - Result: FEASIBLE ✓

# Data freshness:
# - Before: 0-5 minutes old
# - After: 0-20 minutes old
# - Trade-off: Acceptable for swing trading


# CONFIGURATION FOR DIFFERENT MARKETS
# ====================================

# Indian Market (NSE)
# - Market hours: 9:15 AM - 3:30 PM IST
# - Symbols: ~1500 (NSE 500 + BSE 1000)
# - Recommended: Yahoo Finance + NSE API
# - Fetch interval: 20 minutes
# - Cache TTL: 5 minutes

# US Market (NYSE/NASDAQ)
# - Market hours: 9:30 AM - 4:00 PM EST
# - Symbols: ~5000
# - Recommended: Yahoo Finance + Polygon
# - Fetch interval: 30 minutes
# - Cache TTL: 5 minutes

# European Market (LSE/Euronext)
# - Market hours: 8:00 AM - 4:30 PM GMT
# - Symbols: ~3000
# - Recommended: Yahoo Finance + Alpha Vantage
# - Fetch interval: 25 minutes
# - Cache TTL: 5 minutes


# MONITORING & ALERTS
# ===================

# Track these metrics:
# 1. API call rate (calls/min)
# 2. Cache hit rate (%)
# 3. Data freshness (max age in seconds)
# 4. Rate limit errors (count)
# 5. Fallback usage (%)

# Alerts:
# - API call rate > 80% of limit
# - Cache hit rate < 50%
# - Data freshness > 30 minutes
# - Rate limit errors > 5 per hour
# - Fallback usage > 20%


# TESTING STRATEGY
# ================

# Test 1: Verify batching
# - Input: 1000 symbols
# - Expected: 4 batches of 250 symbols each
# - Verify: All symbols covered, no duplicates

# Test 2: Verify caching
# - Fetch symbol A (cache miss)
# - Fetch symbol A again (cache hit)
# - Verify: Second fetch uses cache

# Test 3: Verify rate limiting
# - Make 25 calls in 1 minute
# - Verify: 26th call is blocked

# Test 4: Verify fallback
# - Primary source fails
# - Verify: Falls back to secondary source

# Test 5: Verify market hours
# - Check during market hours (9:15-3:30 IST)
# - Check outside market hours
# - Verify: Correct behavior in both cases

# Test 6: Load test
# - Simulate 1000 symbols
# - Simulate 5-minute fetch cycle
# - Verify: Completes within rate limits
# - Verify: No data loss
# - Verify: Cache hit rate > 60%
