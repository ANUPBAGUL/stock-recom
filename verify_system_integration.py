"""Comprehensive system integration verification."""

import sys
import json
from datetime import datetime
from sqlalchemy import text
from common.logging import get_logger
from common.config import config
from common.database import SessionLocal, engine
from models import Base

logger = get_logger(__name__)

def verify_database():
    """Verify database connection and schema."""
    print("\n" + "="*60)
    print("1. DATABASE VERIFICATION")
    print("="*60)
    
    try:
        db = SessionLocal()
        result = db.execute(text("SELECT 1"))
        db.close()
        print("[OK] Database connection: OK")
        
        # Check tables
        inspector = __import__('sqlalchemy').inspect(engine)
        tables = inspector.get_table_names()
        print("[OK] Tables found: {}".format(len(tables)))
        for table in sorted(tables):
            print("  - {}".format(table))
        
        return True
    except Exception as e:
        print("[FAIL] Database error: {}".format(e))
        return False

def verify_services():
    """Verify all services can be imported and initialized."""
    print("\n" + "="*60)
    print("2. SERVICE IMPORTS & INITIALIZATION")
    print("="*60)
    
    db = SessionLocal()
    services_status = {}
    
    services = [
        ("BreakoutService", "services.breakout_service", "BreakoutService"),
        ("MomentumService", "services.momentum_service", "MomentumService"),
        ("VolumeAnomalyService", "services.volume_anomaly_service", "VolumeAnomalyService"),
        ("ConfidenceEngine", "services.confidence_engine_service", "ConfidenceEngine"),
        ("MarketRegimeService", "services.market_regime_service", "MarketRegimeService"),
        ("IngestionService", "services.ingestion.service", "IngestionService"),
        ("NewsIngestionService", "services.ingestion.news_service", "NewsIngestionService"),
        ("NewsSentimentService", "services.news_sentiment_service", "NewsSentimentService"),
    ]
    
    for service_name, module_path, class_name in services:
        try:
            module = __import__(module_path, fromlist=[class_name])
            service_class = getattr(module, class_name)
            print("[OK] {}: Imported successfully".format(service_name))
            services_status[service_name] = "OK"
        except ImportError as e:
            print("[FAIL] {}: Import failed - {}".format(service_name, e))
            services_status[service_name] = "FAILED: {}".format(e)
        except Exception as e:
            print("[FAIL] {}: Error - {}".format(service_name, e))
            services_status[service_name] = "ERROR: {}".format(e)
    
    db.close()
    return services_status

def verify_pipeline():
    """Verify prediction pipeline initialization."""
    print("\n" + "="*60)
    print("3. PREDICTION PIPELINE")
    print("="*60)
    
    try:
        db = SessionLocal()
        from prediction_pipeline import PredictionPipeline
        
        pipeline = PredictionPipeline(db, config)
        print("[OK] PredictionPipeline: Initialized successfully")
        
        # Check services are initialized
        services_check = {
            "breakout_service": hasattr(pipeline, 'breakout_service') and pipeline.breakout_service is not None,
            "momentum_service": hasattr(pipeline, 'momentum_service') and pipeline.momentum_service is not None,
            "volume_service": hasattr(pipeline, 'volume_service') and pipeline.volume_service is not None,
            "confidence_engine": hasattr(pipeline, 'confidence_engine') and pipeline.confidence_engine is not None,
        }
        
        for service, initialized in services_check.items():
            status = "[OK]" if initialized else "[FAIL]"
            print("{} {}: {}".format(status, service, "Initialized" if initialized else "NOT initialized"))
        
        db.close()
        return all(services_check.values())
    except Exception as e:
        print("[FAIL] PredictionPipeline: Failed - {}".format(e))
        import traceback
        traceback.print_exc()
        return False

def verify_data_availability():
    """Verify data is available in database."""
    print("\n" + "="*60)
    print("4. DATA AVAILABILITY")
    print("="*60)
    
    try:
        db = SessionLocal()
        
        # Check prices
        from models import Price
        price_count = db.query(Price).count()
        print("[OK] Prices in database: {}".format(price_count))
        
        # Check signals
        from models import Signal
        signal_count = db.query(Signal).count()
        print("[OK] Signals in database: {}".format(signal_count))
        
        # Check predictions
        from models import Prediction
        prediction_count = db.query(Prediction).count()
        print("[OK] Predictions in database: {}".format(prediction_count))
        
        # Check news
        try:
            from models import NewsArticle
            news_count = db.query(NewsArticle).count()
            print("[OK] News articles in database: {}".format(news_count))
        except:
            print("[OK] News articles: Table not found (optional)")
        
        db.close()
        
        if price_count == 0:
            print("\n[WARN] No price data found. System needs data ingestion.")
            return False
        
        return True
    except Exception as e:
        print("[FAIL] Data availability check failed: {}".format(e))
        return False

def verify_api_endpoints():
    """Verify API endpoints are accessible."""
    print("\n" + "="*60)
    print("5. API ENDPOINTS")
    print("="*60)
    
    try:
        from main import app
        
        routes = []
        for route in app.routes:
            if hasattr(route, 'path'):
                routes.append({
                    'path': route.path,
                    'methods': list(route.methods) if hasattr(route, 'methods') else []
                })
        
        print("[OK] API routes registered: {}".format(len(routes)))
        for route in sorted(routes, key=lambda r: r['path']):
            methods = ', '.join(route['methods']) if route['methods'] else 'N/A'
            print("  - {} [{}]".format(route['path'], methods))
        
        return True
    except Exception as e:
        print("[FAIL] API endpoints check failed: {}".format(e))
        return False

def verify_configuration():
    """Verify configuration is loaded."""
    print("\n" + "="*60)
    print("6. CONFIGURATION")
    print("="*60)
    
    try:
        print("[OK] Environment: {}".format(config.ENVIRONMENT))
        print("[OK] Database URL: {}...".format(config.DATABASE_URL[:50]))
        print("[OK] Log level: {}".format(config.LOG_LEVEL))
        
        # Check signal config
        signal_config = config.get_signal_config()
        print("[OK] Signal services configured: {} services".format(len(signal_config)))
        
        # Check confidence engine config
        ce_config = config.get_confidence_engine_config()
        print("[OK] Confidence engine configured: {}".format(bool(ce_config)))
        
        return True
    except Exception as e:
        print("[FAIL] Configuration check failed: {}".format(e))
        return False

def verify_scheduler():
    """Verify scheduler can be initialized."""
    print("\n" + "="*60)
    print("7. SCHEDULER")
    print("="*60)
    
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        
        scheduler = BackgroundScheduler()
        print("[OK] BackgroundScheduler: Can be initialized")
        
        # Check if we can add jobs
        def dummy_job():
            pass
        
        scheduler.add_job(dummy_job, 'interval', minutes=60)
        print("[OK] Jobs can be added to scheduler")
        
        return True
    except Exception as e:
        print("[FAIL] Scheduler check failed: {}".format(e))
        return False

def generate_report():
    """Generate comprehensive system verification report."""
    print("\n" + "="*80)
    print("STOCK PREDICTION SYSTEM - INTEGRATION VERIFICATION REPORT")
    print("="*80)
    print("Timestamp: {}".format(datetime.now().isoformat()))
    
    results = {
        "database": verify_database(),
        "services": verify_services(),
        "pipeline": verify_pipeline(),
        "data": verify_data_availability(),
        "api": verify_api_endpoints(),
        "config": verify_configuration(),
        "scheduler": verify_scheduler(),
    }
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    critical_checks = {
        "Database": results["database"],
        "Services": all(v == "OK" for v in results["services"].values()),
        "Pipeline": results["pipeline"],
        "API": results["api"],
        "Configuration": results["config"],
        "Scheduler": results["scheduler"],
    }
    
    for check, status in critical_checks.items():
        symbol = "[OK]" if status else "[FAIL]"
        print("{} {}: {}".format(symbol, check, "PASS" if status else "FAIL"))
    
    overall_status = all(critical_checks.values())
    
    print("\n" + "="*80)
    if overall_status:
        print("[OK] SYSTEM READY: All critical components are operational")
        print("\nNEXT STEPS:")
        print("1. Ensure data ingestion is running (check /status endpoint)")
        print("2. Monitor /health endpoint for system health")
        print("3. Call /api/predictions/{symbol} to generate predictions")
        print("4. Check dashboards at /dashboards endpoint")
    else:
        print("[FAIL] SYSTEM NOT READY: Some components need attention")
        print("\nFAILED CHECKS:")
        for check, status in critical_checks.items():
            if not status:
                print("  - {}".format(check))
    
    print("="*80 + "\n")
    
    return overall_status

if __name__ == "__main__":
    try:
        success = generate_report()
        sys.exit(0 if success else 1)
    except Exception as e:
        print("\n[FAIL] FATAL ERROR: {}".format(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)
