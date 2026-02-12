#!/usr/bin/env python3
"""Quick start script for Indian market data ingestion."""

import sys
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from common.market_hours import get_ist_now
from services.ingestion.service import IngestionService
from services.ingestion.config import IngestionConfig

# Indian market stocks to ingest
INDIAN_STOCKS = [
    'RELIANCE',      # Reliance Industries
    'TCS',           # Tata Consultancy Services
    'INFY',          # Infosys
    'WIPRO',         # Wipro
    'HDFC',          # HDFC Bank
    'ICICIBANK',     # ICICI Bank
    'SBIN',          # State Bank of India
    'MARUTI',        # Maruti Suzuki
    'BAJAJFINSV',    # Bajaj Finserv
    'LT',            # Larsen & Toubro
]

def test_nse_connection():
    """Test NSE API connection."""
    print("\n🔍 Testing NSE Connection...")
    from services.ingestion.sources.nse_adapter import NSEAdapter
    
    adapter = NSEAdapter({})
    is_connected = adapter.test_connection()
    print(f"   NSE Connected: {'✅' if is_connected else '❌'}")
    return is_connected

def test_bse_connection():
    """Test BSE API connection."""
    print("\n🔍 Testing BSE Connection...")
    from services.ingestion.sources.bse_adapter import BSEAdapter
    
    adapter = BSEAdapter({})
    is_connected = adapter.test_connection()
    print(f"   BSE Connected: {'✅' if is_connected else '❌'}")
    return is_connected

def test_yahoo_connection():
    """Test Yahoo Finance connection."""
    print("\n🔍 Testing Yahoo Finance Connection...")
    from services.ingestion.sources.yahoo_finance import YahooFinanceAdapter
    
    adapter = YahooFinanceAdapter({})
    is_connected = adapter.test_connection()
    print(f"   Yahoo Finance Connected: {'✅' if is_connected else '❌'}")
    return is_connected

def ingest_sample_data():
    """Ingest sample data from Indian market."""
    print("\n📊 Ingesting Sample Data...")
    
    # Setup database
    engine = create_engine('sqlite:///stock_data.db')
    Session = sessionmaker(bind=engine)
    db = Session()
    
    # Create ingestion service
    config = IngestionConfig()
    service = IngestionService(config, db)
    
    # Check source health
    print("\n🏥 Source Health Status:")
    health = service.get_source_health()
    for source, status in health.items():
        health_icon = '✅' if status['healthy'] else '❌'
        print(f"   {health_icon} {source}: {status['circuit_breaker']}")
    
    # Ingest data for sample stocks
    print(f"\n📥 Ingesting data for {len(INDIAN_STOCKS)} stocks...")
    results = service.ingest_all_symbols(INDIAN_STOCKS)
    
    print(f"\n✅ Ingestion Complete:")
    print(f"   Success: {results['success']}")
    print(f"   Failed: {results['failed']}")
    print(f"   Total Candles: {results['total_candles']}")
    
    if results['failed_symbols']:
        print(f"   Failed Symbols: {', '.join(results['failed_symbols'])}")
    
    db.close()

def main():
    """Main entry point."""
    print("=" * 60)
    print("🇮🇳 Indian Market Data Ingestion - Quick Start")
    print("=" * 60)
    
    # Test connections
    nse_ok = test_nse_connection()
    bse_ok = test_bse_connection()
    yahoo_ok = test_yahoo_connection()
    
    if not (nse_ok or bse_ok or yahoo_ok):
        print("\n❌ No data sources available!")
        print("   Please check your internet connection and API configuration.")
        sys.exit(1)
    
    print("\n✅ At least one data source is available!")
    
    # Ingest sample data
    try:
        ingest_sample_data()
    except Exception as e:
        print(f"\n❌ Error during ingestion: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ Indian Market Data Ingestion Ready!")
    print("=" * 60)
    print("\nNext Steps:")
    print("1. Start the scheduler: python orchestrator_scheduler.py")
    print("2. Open dashboard: http://localhost:8000/dashboards/dashboard_sprint15.html")
    print("3. Monitor metrics: http://localhost:8000/metrics/health")
    print("\n" + "=" * 60)

if __name__ == '__main__':
    main()
