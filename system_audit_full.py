import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from common.config import config
from common.market_hours import get_ist_now, IndianMarketHours

print("=" * 100)
print("COMPREHENSIVE SYSTEM AUDIT - ALL SERVICES & MARKET LOGIC")
print("=" * 100)
print()

# 1. MARKET HOURS CHECK
print("[1] MARKET HOURS & TIMING")
print("-" * 100)
ist_now = get_ist_now()
market_open = IndianMarketHours.is_market_hours(ist_now)
is_trading_day = IndianMarketHours.is_trading_day(ist_now)
print(f"Current IST Time: {ist_now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
print(f"Market Hours: 09:15 - 15:30 IST")
print(f"Trading Day: {'YES' if is_trading_day else 'NO'}")
print(f"Market Status: {'OPEN' if market_open else 'CLOSED'}")
print(f"Day of Week: {ist_now.strftime('%A')}")
print()

# 2. SERVICE INITIALIZATION CHECK
print("[2] SERVICE INITIALIZATION")
print("-" * 100)

services_status = {}
services = [
    ("Ingestion Service", "services.ingestion.service", "IngestionService"),
    ("Noise Filter Service", "services.noise_filter.service", "NoiseFilterService"),
    ("Breakout Signal Service", "services.breakout_service", "BreakoutService"),
    ("Momentum Signal Service", "services.momentum_service", "MomentumService"),
    ("Volume Anomaly Service", "services.volume_service", "VolumeAnomalyService"),
    ("Confidence Engine", "services.confidence_engine_service", "ConfidenceEngine"),
    ("Risk Management", "services.risk_management_service", "RiskManagementService"),
    ("Learning Engine", "services.learning_engine_service", "LearningEngine"),
    ("Performance Tracking", "services.performance_tracking_service", "PerformanceTrackingService"),
    ("AI Analyzer", "services.ai_analyzer_service", "AIAnalyzerService"),
    ("Backtesting", "services.backtesting_service", "BacktestingService"),
    ("News Ingestion", "services.ingestion.news_service", "NewsIngestionService"),
    ("News Sentiment", "services.news_sentiment_service", "NewsSentimentService"),
    ("Market Regime", "services.market_regime_service", "MarketRegimeService"),
    ("Signal Weights", "services.signal_weights_service", "SignalWeightsService"),
    ("Prediction Pipeline", "prediction_pipeline", "PredictionPipeline"),
    ("Metrics Routes", "metrics_routes", "router"),
]

for service_name, module_path, class_name in services:
    try:
        module = __import__(module_path, fromlist=[class_name])
        service_class = getattr(module, class_name)
        print(f"[OK] {service_name:40} | Module: {module_path}")
        services_status[service_name] = "OK"
    except Exception as e:
        print(f"[FAIL] {service_name:40} | Error: {str(e)[:50]}")
        services_status[service_name] = "FAIL"

print()

# 3. DATABASE CHECK
print("[3] DATABASE STATUS")
print("-" * 100)
try:
    from sqlalchemy import create_engine, inspect
    engine = create_engine(config.DATABASE_URL)
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"[OK] Database Connected: {config.DATABASE_URL}")
    print(f"[OK] Tables Found: {len(tables)}")
    for table in tables:
        print(f"     - {table}")
except Exception as e:
    print(f"[FAIL] Database Error: {e}")

print()

# 4. MARKET HOURS LOGIC
print("[4] MARKET HOURS LOGIC")
print("-" * 100)
print(f"Pre-Market Hours: 06:00 - 09:15 IST")
print(f"Regular Hours: 09:15 - 15:30 IST")
print(f"Post-Market Hours: 15:30 - 23:59 IST")
print()

hour = ist_now.hour
minute = ist_now.minute
current_time_minutes = hour * 60 + minute

market_start = 9 * 60 + 15
market_end = 15 * 60 + 30

if current_time_minutes < market_start:
    phase = "PRE-MARKET"
    next_phase = "MARKET OPEN"
    next_time = "09:15 IST"
elif current_time_minutes >= market_end:
    phase = "POST-MARKET"
    next_phase = "MARKET OPEN (Next Day)"
    next_time = "09:15 IST"
else:
    phase = "REGULAR MARKET"
    next_phase = "MARKET CLOSE"
    next_time = "15:30 IST"

print(f"Current Phase: {phase}")
print(f"Next Phase: {next_phase} at {next_time}")
print()

# 5. PRE-MARKET OPERATIONS
print("[5] PRE-MARKET OPERATIONS (06:00 - 09:15)")
print("-" * 100)
pre_market_ops = [
    "Load historical data for technical analysis",
    "Initialize signal weights from previous day",
    "Prepare market regime indicators",
    "Load news from overnight sources",
    "Calculate pre-market sentiment",
    "Validate all service connections",
    "Warm up ML models"
]
for op in pre_market_ops:
    print(f"  - {op}")
print()

# 6. REGULAR MARKET OPERATIONS
print("[6] REGULAR MARKET OPERATIONS (09:15 - 15:30)")
print("-" * 100)
regular_ops = [
    "Ingest live price data (every minute)",
    "Apply noise filter to raw data",
    "Generate breakout signals",
    "Generate momentum signals",
    "Generate volume signals",
    "Calculate confidence scores",
    "Apply risk management rules",
    "Generate predictions",
    "Track performance metrics",
    "Update signal weights (learning)",
    "Ingest news in real-time",
    "Analyze news sentiment",
    "Generate news-based signals",
    "Update market regime"
]
for op in regular_ops:
    print(f"  - {op}")
print()

# 7. POST-MARKET OPERATIONS
print("[7] POST-MARKET OPERATIONS (15:30 - 23:59)")
print("-" * 100)
post_market_ops = [
    "Finalize daily performance metrics",
    "Calculate daily P&L",
    "Update signal performance statistics",
    "Adjust signal weights based on daily results",
    "Generate end-of-day reports",
    "Archive daily data",
    "Prepare next day's initial state",
    "Backtest strategies on daily data",
    "Update ML models with daily results"
]
for op in post_market_ops:
    print(f"  - {op}")
print()

# 8. DATA PIPELINE FLOW
print("[8] DATA PIPELINE FLOW")
print("-" * 100)
pipeline_flow = [
    "Raw Price Data (NSE/BSE/Yahoo) -> prices_raw",
    "Noise Filter -> filtered_moves",
    "Signal Generation (3 types) -> signals",
    "Confidence Engine -> predictions",
    "Risk Management -> approved/rejected",
    "Performance Tracking -> signal_performance",
    "Learning Engine -> signal_weights",
    "News Ingestion -> news_raw",
    "Sentiment Analysis -> news_sentiment",
    "News Signals -> news_signal",
    "Market Regime Detection -> market_regime"
]
for i, flow in enumerate(pipeline_flow, 1):
    print(f"  {i:2}. {flow}")
print()

# 9. SERVICE SUMMARY
print("[9] SERVICE SUMMARY")
print("-" * 100)
ok_count = sum(1 for v in services_status.values() if v == "OK")
fail_count = sum(1 for v in services_status.values() if v == "FAIL")
print(f"Total Services: {len(services_status)}")
print(f"Operational: {ok_count}")
print(f"Failed: {fail_count}")
print(f"Health: {'HEALTHY' if fail_count == 0 else 'DEGRADED'}")
print()

# 10. RECOMMENDATIONS
print("[10] RECOMMENDATIONS")
print("-" * 100)
if market_open:
    print("Market is OPEN - System should be actively collecting and processing data")
    print("Check ingestion logs for real-time data flow")
else:
    print("Market is CLOSED - System is in standby mode")
    if is_trading_day:
        print("Pre/Post-market operations may be running depending on configuration")
    else:
        print("Not a trading day - no market operations scheduled")
    print("Next market open: 09:15 IST (next trading day)")

if fail_count == 0:
    print("\n[SUCCESS] All services operational!")
else:
    print(f"\n[WARNING] {fail_count} service(s) failed to initialize")
    print("Review service imports and dependencies")

print()
print("=" * 100)
