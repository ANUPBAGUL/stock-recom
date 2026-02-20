"""Diagnostic script to identify data processing issues."""

import sys
from datetime import datetime
from sqlalchemy import text
from common.logging import get_logger
from common.database import SessionLocal
from common.market_hours import get_ist_now

logger = get_logger(__name__)

def check_data_in_database():
    """Check what data exists in database."""
    print("\n" + "="*60)
    print("DATA IN DATABASE")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # Check prices
        price_count = db.execute(text("SELECT COUNT(*) FROM prices_raw")).scalar()
        print("[INFO] prices_raw: {} records".format(price_count))
        
        if price_count > 0:
            latest_price = db.execute(text(
                "SELECT symbol, timestamp, close FROM prices_raw ORDER BY timestamp DESC LIMIT 1"
            )).first()
            print("       Latest: {} at {} = {}".format(
                latest_price[0], latest_price[1], latest_price[2]
            ))
        
        # Check signals
        signal_count = db.execute(text("SELECT COUNT(*) FROM signals")).scalar()
        print("[INFO] signals: {} records".format(signal_count))
        
        if signal_count > 0:
            signal_types = db.execute(text(
                "SELECT signal_type, COUNT(*) FROM signals GROUP BY signal_type"
            )).fetchall()
            for sig_type, count in signal_types:
                print("       {}: {}".format(sig_type, count))
        
        # Check predictions
        pred_count = db.execute(text("SELECT COUNT(*) FROM predictions")).scalar()
        print("[INFO] predictions: {} records".format(pred_count))
        
        if pred_count > 0:
            latest_pred = db.execute(text(
                "SELECT symbol, action, confidence FROM predictions ORDER BY predicted_at DESC LIMIT 1"
            )).first()
            print("       Latest: {} {} (confidence: {})".format(
                latest_pred[0], latest_pred[1], latest_pred[2]
            ))
        
        # Check news
        news_count = db.execute(text("SELECT COUNT(*) FROM news_raw")).scalar()
        print("[INFO] news_raw: {} records".format(news_count))
        
        # Check market regime
        regime_count = db.execute(text("SELECT COUNT(*) FROM market_regime")).scalar()
        print("[INFO] market_regime: {} records".format(regime_count))
        
        db.close()
        
        return price_count > 0
        
    except Exception as e:
        print("[ERROR] Database check failed: {}".format(e))
        db.close()
        return False

def check_scheduler_status():
    """Check if scheduler is running."""
    print("\n" + "="*60)
    print("SCHEDULER STATUS")
    print("="*60)
    
    try:
        from main import app_state
        
        if app_state.scheduler is None:
            print("[WARN] Scheduler not initialized")
            return False
        
        if not app_state.scheduler.running:
            print("[WARN] Scheduler not running")
            return False
        
        print("[OK] Scheduler is running")
        
        # Check jobs
        jobs = app_state.scheduler.get_jobs()
        print("[INFO] Scheduled jobs: {}".format(len(jobs)))
        for job in jobs:
            print("       - {} (next run: {})".format(job.name, job.next_run_time))
        
        return True
        
    except Exception as e:
        print("[ERROR] Scheduler check failed: {}".format(e))
        return False

def check_ingestion_service():
    """Check if ingestion service is initialized."""
    print("\n" + "="*60)
    print("INGESTION SERVICE")
    print("="*60)
    
    try:
        from main import app_state
        
        if app_state.ingestion_service is None:
            print("[WARN] Ingestion service not initialized")
            return False
        
        print("[OK] Ingestion service initialized")
        
        # Try to get service status
        if hasattr(app_state.ingestion_service, 'health_check'):
            health = app_state.ingestion_service.health_check()
            print("[INFO] Health check: {}".format("OK" if health else "FAILED"))
        
        return True
        
    except Exception as e:
        print("[ERROR] Ingestion service check failed: {}".format(e))
        return False

def check_market_hours():
    """Check if we're in market hours."""
    print("\n" + "="*60)
    print("MARKET HOURS")
    print("="*60)
    
    try:
        now = get_ist_now()
        print("[INFO] Current IST time: {}".format(now.isoformat()))
        
        # NSE market hours: 9:15 AM to 3:30 PM IST
        is_market_open = 9 <= now.hour < 16 and (now.hour != 15 or now.minute <= 30)
        
        if is_market_open:
            print("[OK] Market is open")
        else:
            print("[INFO] Market is closed (ingestion may not run)")
        
        return is_market_open
        
    except Exception as e:
        print("[ERROR] Market hours check failed: {}".format(e))
        return False

def check_configuration():
    """Check configuration."""
    print("\n" + "="*60)
    print("CONFIGURATION")
    print("="*60)
    
    try:
        from common.config import config
        
        print("[OK] Environment: {}".format(config.ENVIRONMENT))
        print("[OK] Database: {}".format(config.DATABASE_URL[:50]))
        
        # Check signal config
        signal_config = config.get_signal_config()
        print("[OK] Signal services: {}".format(len(signal_config)))
        
        # Check if we have stock list
        import json
        try:
            with open('nse_stocks.json', 'r') as f:
                stocks = json.load(f)
            print("[OK] Stock list: {} stocks".format(len(stocks)))
        except:
            print("[WARN] Stock list not found (nse_stocks.json)")
        
        return True
        
    except Exception as e:
        print("[ERROR] Configuration check failed: {}".format(e))
        return False

def check_pipeline():
    """Check if pipeline can generate predictions."""
    print("\n" + "="*60)
    print("PIPELINE TEST")
    print("="*60)
    
    try:
        from main import app_state
        
        if app_state.pipeline is None:
            print("[WARN] Pipeline not initialized")
            return False
        
        print("[OK] Pipeline initialized")
        
        # Try to generate a test prediction
        try:
            prediction = app_state.pipeline.generate_prediction('RELIANCE')
            print("[OK] Test prediction generated")
            print("     Action: {}".format(prediction.get('action')))
            print("     Confidence: {}".format(prediction.get('confidence')))
            return True
        except Exception as e:
            print("[WARN] Test prediction failed: {}".format(e))
            return False
        
    except Exception as e:
        print("[ERROR] Pipeline check failed: {}".format(e))
        return False

def generate_diagnostic_report():
    """Generate comprehensive diagnostic report."""
    print("\n" + "="*80)
    print("STOCK PREDICTION SYSTEM - DIAGNOSTIC REPORT")
    print("="*80)
    print("Timestamp: {}".format(datetime.now().isoformat()))
    
    checks = {
        "Data in Database": check_data_in_database(),
        "Scheduler Status": check_scheduler_status(),
        "Ingestion Service": check_ingestion_service(),
        "Market Hours": check_market_hours(),
        "Configuration": check_configuration(),
        "Pipeline": check_pipeline(),
    }
    
    print("\n" + "="*80)
    print("DIAGNOSTIC SUMMARY")
    print("="*80)
    
    for check, status in checks.items():
        symbol = "[OK]" if status else "[WARN]"
        print("{} {}: {}".format(symbol, check, "PASS" if status else "NEEDS ATTENTION"))
    
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    if not checks["Data in Database"]:
        print("\n1. NO DATA IN DATABASE")
        print("   - Ingestion service needs to fetch data")
        print("   - Check if scheduler is running")
        print("   - Verify market hours (9:15 AM - 3:30 PM IST)")
        print("   - Check API keys in .env file")
        print("   - Try manual ingestion:")
        print("     from services.ingestion.service import IngestionService")
        print("     service = IngestionService(config, db)")
        print("     service.ingest_all_symbols(['RELIANCE', 'TCS'])")
    
    if not checks["Scheduler Status"]:
        print("\n2. SCHEDULER NOT RUNNING")
        print("   - Scheduler should start automatically on app startup")
        print("   - Check main.py lifespan context manager")
        print("   - Verify no errors during app initialization")
    
    if not checks["Market Hours"]:
        print("\n3. MARKET HOURS")
        print("   - System only ingests data during market hours")
        print("   - NSE market: 9:15 AM - 3:30 PM IST")
        print("   - Current time: {}".format(get_ist_now().isoformat()))
        print("   - For testing, manually trigger ingestion")
    
    if not checks["Pipeline"]:
        print("\n4. PIPELINE ISSUES")
        print("   - Check signal service initialization")
        print("   - Verify database has sufficient data (50+ candles)")
        print("   - Check error logs for details")
    
    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("\n1. Check /status endpoint for real-time system status")
    print("2. Monitor /metrics/data-pipeline for data flow")
    print("3. Check /metrics/signals for signal generation")
    print("4. View /dashboards for visual monitoring")
    print("5. Check application logs for errors")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    try:
        generate_diagnostic_report()
    except Exception as e:
        print("\n[ERROR] Diagnostic failed: {}".format(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)
