"""Manual data ingestion trigger for testing."""

import sys
import json
from datetime import datetime
from common.logging import get_logger
from common.database import SessionLocal
from common.config import config
from services.ingestion.service import IngestionService
from services.ingestion.config import IngestionConfig

logger = get_logger(__name__)

def trigger_ingestion():
    """Manually trigger data ingestion."""
    print("\n" + "="*60)
    print("MANUAL DATA INGESTION TRIGGER")
    print("="*60)
    print("Timestamp: {}".format(datetime.now().isoformat()))
    
    db = SessionLocal()
    
    try:
        # Load stock list
        try:
            with open('nse_stocks.json', 'r') as f:
                stocks = json.load(f)
        except:
            stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC']
        
        print("\n[INFO] Stocks to ingest: {}".format(len(stocks)))
        print("[INFO] Sample stocks: {}".format(stocks[:5]))
        
        # Initialize ingestion service
        print("\n[INFO] Initializing IngestionService...")
        ingestion_config = IngestionConfig()
        service = IngestionService(ingestion_config, db)
        
        # Check source health
        print("\n[INFO] Checking data source health...")
        health = service.get_source_health()
        for source, status in health.items():
            print("  - {}: {} (circuit: {})".format(
                source,
                "OK" if status['healthy'] else "FAILED",
                status['circuit_breaker']
            ))
        
        # Ingest data
        print("\n[INFO] Starting ingestion for {} stocks...".format(len(stocks)))
        results = service.ingest_all_symbols(stocks)
        
        print("\n[RESULTS]")
        print("  Success: {}".format(results['success']))
        print("  Failed: {}".format(results['failed']))
        print("  Total candles: {}".format(results['total_candles']))
        
        if results['failed_symbols']:
            print("  Failed symbols: {}".format(results['failed_symbols']))
        
        # Verify data in database
        print("\n[INFO] Verifying data in database...")
        from sqlalchemy import text
        
        price_count = db.execute(text("SELECT COUNT(*) FROM prices_raw")).scalar()
        print("  prices_raw: {} records".format(price_count))
        
        if price_count > 0:
            latest = db.execute(text(
                "SELECT symbol, timestamp, close FROM prices_raw ORDER BY timestamp DESC LIMIT 1"
            )).first()
            print("  Latest: {} at {} = {}".format(latest[0], latest[1], latest[2]))
        
        signal_count = db.execute(text("SELECT COUNT(*) FROM signals")).scalar()
        print("  signals: {} records".format(signal_count))
        
        prediction_count = db.execute(text("SELECT COUNT(*) FROM predictions")).scalar()
        print("  predictions: {} records".format(prediction_count))
        
        print("\n[OK] Ingestion complete!")
        return True
        
    except Exception as e:
        print("\n[ERROR] Ingestion failed: {}".format(e))
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        db.close()

if __name__ == "__main__":
    try:
        success = trigger_ingestion()
        sys.exit(0 if success else 1)
    except Exception as e:
        print("\n[FATAL] {}".format(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)
