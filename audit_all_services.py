#!/usr/bin/env python3
"""
Comprehensive Service Audit - Check all services in the system
"""
import os
import sys
import json
import traceback
from datetime import datetime
from typing import Dict, List, Tuple
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from common.logging import get_logger
from common.config import config

logger = get_logger(__name__)

class ServiceAudit:
    def __init__(self):
        self.results = {}
        self.timestamp = datetime.now().isoformat()
        self.total_services = 0
        self.passed_services = 0
        self.failed_services = 0
        
    def audit_database(self) -> Tuple[bool, str]:
        """Audit database connectivity."""
        try:
            from sqlalchemy import create_engine, text
            engine = create_engine(config.DATABASE_URL)
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                return True, "Database connection successful"
        except Exception as e:
            return False, f"Database error: {str(e)}"
    
    def audit_redis(self) -> Tuple[bool, str]:
        """Audit Redis connectivity."""
        try:
            import redis
            redis_url = config.REDIS_URL or "redis://localhost:6379/0"
            r = redis.from_url(redis_url)
            r.ping()
            return True, "Redis connection successful"
        except Exception as e:
            return False, f"Redis error: {str(e)}"
    
    def audit_ingestion_service(self) -> Tuple[bool, str]:
        """Audit data ingestion service."""
        try:
            from services.ingestion.service import IngestionService
            from services.ingestion.config import IngestionConfig
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            config_obj = IngestionConfig()
            service = IngestionService(config_obj, db)
            
            # Check if service has required methods
            required_methods = ['ingest_all_symbols', 'ingest_symbol', 'get_health']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Ingestion service initialized successfully"
        except Exception as e:
            return False, f"Ingestion service error: {str(e)}"
    
    def audit_news_service(self) -> Tuple[bool, str]:
        """Audit news ingestion service."""
        try:
            from services.ingestion.news_service import NewsIngestionService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            news_config = {
                'api_key': os.getenv('NEWSAPI_KEY', ''),
                'timeout': 10,
                'retry_attempts': 3
            }
            service = NewsIngestionService(news_config, db)
            
            required_methods = ['ingest_all_symbols', 'ingest_symbol']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "News service initialized successfully"
        except Exception as e:
            return False, f"News service error: {str(e)}"
    
    def audit_sentiment_service(self) -> Tuple[bool, str]:
        """Audit news sentiment service."""
        try:
            from services.news_sentiment_service import NewsSentimentService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            news_config = {'api_key': os.getenv('NEWSAPI_KEY', '')}
            service = NewsSentimentService(news_config, db)
            
            required_methods = ['analyze_news', 'generate_signal']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Sentiment service initialized successfully"
        except Exception as e:
            return False, f"Sentiment service error: {str(e)}"
    
    def audit_prediction_pipeline(self) -> Tuple[bool, str]:
        """Audit prediction pipeline."""
        try:
            from prediction_pipeline import PredictionPipeline
            
            pipeline = PredictionPipeline(None, config)
            
            required_methods = ['generate_prediction', 'generate_predictions_batch']
            for method in required_methods:
                if not hasattr(pipeline, method):
                    return False, f"Missing method: {method}"
            
            return True, "Prediction pipeline initialized successfully"
        except Exception as e:
            return False, f"Prediction pipeline error: {str(e)}"
    
    def audit_signal_services(self) -> Tuple[bool, str]:
        """Audit signal generation services."""
        try:
            from services.base_signal_service import BaseSignalService
            from services.momentum_service import MomentumService
            from services.breakout_service import BreakoutService
            from services.volume_anomaly_service import VolumeAnomalyService
            
            services = [
                ('Momentum', MomentumService),
                ('Breakout', BreakoutService),
                ('VolumeAnomaly', VolumeAnomalyService)
            ]
            
            for name, service_class in services:
                if not hasattr(service_class, 'generate_signal'):
                    return False, f"{name} service missing generate_signal method"
            
            return True, "Signal services initialized successfully"
        except Exception as e:
            return False, f"Signal services error: {str(e)}"
    
    def audit_risk_management(self) -> Tuple[bool, str]:
        """Audit risk management service."""
        try:
            from services.risk_management_service import RiskManagementService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = RiskManagementService(db)
            
            required_methods = ['validate_signal', 'calculate_position_size', 'check_portfolio_risk']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Risk management service initialized successfully"
        except Exception as e:
            return False, f"Risk management service error: {str(e)}"
    
    def audit_confidence_engine(self) -> Tuple[bool, str]:
        """Audit confidence engine service."""
        try:
            from services.confidence_engine_service import ConfidenceEngineService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = ConfidenceEngineService(db)
            
            required_methods = ['calculate_confidence', 'get_confidence_score']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Confidence engine initialized successfully"
        except Exception as e:
            return False, f"Confidence engine error: {str(e)}"
    
    def audit_market_regime_service(self) -> Tuple[bool, str]:
        """Audit market regime detection service."""
        try:
            from services.market_regime_service import MarketRegimeService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = MarketRegimeService(db)
            
            required_methods = ['detect_regime', 'get_current_regime']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Market regime service initialized successfully"
        except Exception as e:
            return False, f"Market regime service error: {str(e)}"
    
    def audit_learning_engine(self) -> Tuple[bool, str]:
        """Audit learning engine service."""
        try:
            from services.learning_engine_service import LearningEngineService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = LearningEngineService(db)
            
            required_methods = ['learn_from_signal', 'update_model']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Learning engine initialized successfully"
        except Exception as e:
            return False, f"Learning engine error: {str(e)}"
    
    def audit_performance_tracking(self) -> Tuple[bool, str]:
        """Audit performance tracking service."""
        try:
            from services.performance_tracking_service import PerformanceTrackingService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = PerformanceTrackingService(db)
            
            required_methods = ['track_signal', 'calculate_metrics']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Performance tracking service initialized successfully"
        except Exception as e:
            return False, f"Performance tracking service error: {str(e)}"
    
    def audit_explainability_service(self) -> Tuple[bool, str]:
        """Audit explainability service."""
        try:
            from services.explainability_service import ExplainabilityService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = ExplainabilityService(db)
            
            required_methods = ['explain_signal', 'get_explanation']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Explainability service initialized successfully"
        except Exception as e:
            return False, f"Explainability service error: {str(e)}"
    
    def audit_ai_analyzer(self) -> Tuple[bool, str]:
        """Audit AI analyzer service."""
        try:
            from services.ai_analyzer_service import AIAnalyzerService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = AIAnalyzerService(db)
            
            required_methods = ['analyze', 'generate_insights']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "AI analyzer service initialized successfully"
        except Exception as e:
            return False, f"AI analyzer service error: {str(e)}"
    
    def audit_backtesting_service(self) -> Tuple[bool, str]:
        """Audit backtesting service."""
        try:
            from services.backtesting_service import BacktestingService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = BacktestingService(db)
            
            required_methods = ['backtest', 'get_results']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Backtesting service initialized successfully"
        except Exception as e:
            return False, f"Backtesting service error: {str(e)}"
    
    def audit_noise_filter_service(self) -> Tuple[bool, str]:
        """Audit noise filter service."""
        try:
            from services.noise_filter.service import NoiseFilterService
            from sqlalchemy import create_engine
            from sqlalchemy.orm import sessionmaker
            
            engine = create_engine(config.DATABASE_URL)
            Session = sessionmaker(bind=engine)
            db = Session()
            
            service = NoiseFilterService(db)
            
            required_methods = ['filter_signals', 'is_noise']
            for method in required_methods:
                if not hasattr(service, method):
                    return False, f"Missing method: {method}"
            
            db.close()
            return True, "Noise filter service initialized successfully"
        except Exception as e:
            return False, f"Noise filter service error: {str(e)}"
    
    def audit_metrics_system(self) -> Tuple[bool, str]:
        """Audit metrics collection system."""
        try:
            from prometheus_client import Counter, Gauge, Histogram
            from common.metrics import get_metrics_registry
            
            registry = get_metrics_registry()
            if registry is None:
                return False, "Metrics registry not initialized"
            
            return True, "Metrics system initialized successfully"
        except Exception as e:
            return False, f"Metrics system error: {str(e)}"
    
    def audit_cache_system(self) -> Tuple[bool, str]:
        """Audit cache system."""
        try:
            from common.cache import Cache
            
            cache = Cache()
            
            # Test basic operations
            cache.set("test_key", "test_value", ttl=60)
            value = cache.get("test_key")
            
            if value != "test_value":
                return False, "Cache get/set operation failed"
            
            cache.delete("test_key")
            return True, "Cache system working correctly"
        except Exception as e:
            return False, f"Cache system error: {str(e)}"
    
    def audit_rate_limiter(self) -> Tuple[bool, str]:
        """Audit rate limiter."""
        try:
            from common.rate_limit import RateLimiter
            
            limiter = RateLimiter(max_requests=10, window_seconds=60)
            
            # Test rate limiting
            for i in range(5):
                if not limiter.is_allowed("test_key"):
                    return False, "Rate limiter blocking valid requests"
            
            return True, "Rate limiter working correctly"
        except Exception as e:
            return False, f"Rate limiter error: {str(e)}"
    
    def audit_timezone_handling(self) -> Tuple[bool, str]:
        """Audit timezone handling."""
        try:
            from common.timezone import get_ist_now, convert_to_ist
            from datetime import datetime
            
            now = get_ist_now()
            if now is None:
                return False, "IST timezone conversion failed"
            
            return True, "Timezone handling working correctly"
        except Exception as e:
            return False, f"Timezone handling error: {str(e)}"
    
    def run_audit(self) -> Dict:
        """Run complete audit of all services."""
        services = [
            ("Database", self.audit_database),
            ("Redis Cache", self.audit_redis),
            ("Ingestion Service", self.audit_ingestion_service),
            ("News Service", self.audit_news_service),
            ("Sentiment Service", self.audit_sentiment_service),
            ("Prediction Pipeline", self.audit_prediction_pipeline),
            ("Signal Services", self.audit_signal_services),
            ("Risk Management", self.audit_risk_management),
            ("Confidence Engine", self.audit_confidence_engine),
            ("Market Regime Service", self.audit_market_regime_service),
            ("Learning Engine", self.audit_learning_engine),
            ("Performance Tracking", self.audit_performance_tracking),
            ("Explainability Service", self.audit_explainability_service),
            ("AI Analyzer", self.audit_ai_analyzer),
            ("Backtesting Service", self.audit_backtesting_service),
            ("Noise Filter Service", self.audit_noise_filter_service),
            ("Metrics System", self.audit_metrics_system),
            ("Cache System", self.audit_cache_system),
            ("Rate Limiter", self.audit_rate_limiter),
            ("Timezone Handling", self.audit_timezone_handling),
        ]
        
        print("\n" + "="*80)
        print("COMPREHENSIVE SERVICE AUDIT REPORT")
        print("="*80)
        print(f"Timestamp: {self.timestamp}\n")
        
        for service_name, audit_func in services:
            self.total_services += 1
            try:
                success, message = audit_func()
                status = "[PASS]" if success else "[FAIL]"
                
                if success:
                    self.passed_services += 1
                else:
                    self.failed_services += 1
                
                self.results[service_name] = {
                    "status": "PASS" if success else "FAIL",
                    "message": message,
                    "timestamp": datetime.now().isoformat()
                }
                
                print(f"{status} | {service_name:30} | {message}")
                
            except Exception as e:
                self.failed_services += 1
                self.results[service_name] = {
                    "status": "ERROR",
                    "message": str(e),
                    "timestamp": datetime.now().isoformat()
                }
                print(f"[ERROR] | {service_name:30} | {str(e)}")
        
        print("\n" + "="*80)
        print("AUDIT SUMMARY")
        print("="*80)
        print(f"Total Services: {self.total_services}")
        print(f"Passed: {self.passed_services}")
        print(f"Failed: {self.failed_services}")
        print(f"Success Rate: {(self.passed_services/self.total_services)*100:.1f}%")
        print("="*80 + "\n")
        
        return self.results


def main():
    """Main entry point."""
    audit = ServiceAudit()
    results = audit.run_audit()
    
    # Save results to file
    output_file = "SERVICE_AUDIT_RESULTS.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"Detailed results saved to: {output_file}")
    
    # Exit with appropriate code
    sys.exit(0 if audit.failed_services == 0 else 1)


if __name__ == "__main__":
    main()
