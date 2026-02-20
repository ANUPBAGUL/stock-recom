#!/usr/bin/env python3
"""
Comprehensive Service Audit Script
Checks all services in the system for functionality and health
"""

import sys
import traceback
from datetime import datetime
from typing import Dict, List, Tuple
import json
import os

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

# Color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

class ServiceAudit:
    def __init__(self):
        self.results = {}
        self.total_services = 0
        self.passed_services = 0
        self.failed_services = 0
        
    def log(self, level: str, message: str):
        """Log with color coding"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if level == "PASS":
            print(f"{GREEN}[PASS]{RESET} {timestamp} - {message}")
        elif level == "FAIL":
            print(f"{RED}[FAIL]{RESET} {timestamp} - {message}")
        elif level == "WARN":
            print(f"{YELLOW}[WARN]{RESET} {timestamp} - {message}")
        elif level == "INFO":
            print(f"{BLUE}[INFO]{RESET} {timestamp} - {message}")
    
    def test_ingestion_service(self) -> Tuple[bool, str]:
        """Test Data Ingestion Service"""
        try:
            from services.ingestion.service import IngestionService
            from services.ingestion.config import IngestionConfig
            from common.database import get_db
            
            config = IngestionConfig()
            db = next(get_db())
            service = IngestionService(config, db)
            
            # Check if service has required methods
            assert hasattr(service, 'ingest_all_symbols'), "Missing ingest_all_symbols method"
            assert hasattr(service, 'ingest_symbol'), "Missing ingest_symbol method"
            
            return True, "Ingestion service initialized successfully"
        except Exception as e:
            return False, f"Ingestion service error: {str(e)}"
    
    def test_news_ingestion_service(self) -> Tuple[bool, str]:
        """Test News Ingestion Service"""
        try:
            from services.ingestion.news_service import NewsIngestionService
            from common.database import get_db
            import yaml
            import os
            
            config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            db = next(get_db())
            service = NewsIngestionService(config, db)
            
            assert hasattr(service, 'ingest_all_symbols'), "Missing ingest_all_symbols method"
            assert hasattr(service, 'ingest_symbol'), "Missing ingest_symbol method"
            
            return True, "News ingestion service initialized successfully"
        except Exception as e:
            return False, f"News ingestion service error: {str(e)}"
    
    def test_news_sentiment_service(self) -> Tuple[bool, str]:
        """Test News Sentiment Analysis Service"""
        try:
            from services.news_sentiment_service import NewsSentimentService
            from common.database import get_db
            import yaml
            import os
            
            config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            db = next(get_db())
            service = NewsSentimentService(config, db)
            
            assert hasattr(service, 'analyze_news'), "Missing analyze_news method"
            assert hasattr(service, 'generate_signal'), "Missing generate_signal method"
            
            return True, "News sentiment service initialized successfully"
        except Exception as e:
            return False, f"News sentiment service error: {str(e)}"
    
    def test_confidence_engine_service(self) -> Tuple[bool, str]:
        """Test Confidence Engine Service"""
        try:
            from services.confidence_engine_service import ConfidenceEngineService
            from common.database import get_db
            
            db = next(get_db())
            service = ConfidenceEngineService(db)
            
            assert hasattr(service, 'calculate_confidence'), "Missing calculate_confidence method"
            assert hasattr(service, 'score_signal'), "Missing score_signal method"
            
            return True, "Confidence engine service initialized successfully"
        except Exception as e:
            return False, f"Confidence engine service error: {str(e)}"
    
    def test_risk_management_service(self) -> Tuple[bool, str]:
        """Test Risk Management Service"""
        try:
            from services.risk_management_service import RiskManagementService
            from common.database import get_db
            
            db = next(get_db())
            service = RiskManagementService(db)
            
            assert hasattr(service, 'validate_signal'), "Missing validate_signal method"
            assert hasattr(service, 'calculate_risk'), "Missing calculate_risk method"
            
            return True, "Risk management service initialized successfully"
        except Exception as e:
            return False, f"Risk management service error: {str(e)}"
    
    def test_market_regime_service(self) -> Tuple[bool, str]:
        """Test Market Regime Detection Service"""
        try:
            from services.market_regime_service import MarketRegimeService
            from common.database import get_db
            
            db = next(get_db())
            service = MarketRegimeService(db)
            
            assert hasattr(service, 'detect_regime'), "Missing detect_regime method"
            assert hasattr(service, 'get_current_regime'), "Missing get_current_regime method"
            
            return True, "Market regime service initialized successfully"
        except Exception as e:
            return False, f"Market regime service error: {str(e)}"
    
    def test_learning_engine_service(self) -> Tuple[bool, str]:
        """Test Learning Engine Service"""
        try:
            from services.learning_engine_service import LearningEngineService
            from common.database import get_db
            
            db = next(get_db())
            service = LearningEngineService(db)
            
            assert hasattr(service, 'learn_from_signal'), "Missing learn_from_signal method"
            assert hasattr(service, 'update_model'), "Missing update_model method"
            
            return True, "Learning engine service initialized successfully"
        except Exception as e:
            return False, f"Learning engine service error: {str(e)}"
    
    def test_performance_tracking_service(self) -> Tuple[bool, str]:
        """Test Performance Tracking Service"""
        try:
            from services.performance_tracking_service import PerformanceTrackingService
            from common.database import get_db
            
            db = next(get_db())
            service = PerformanceTrackingService(db)
            
            assert hasattr(service, 'track_prediction'), "Missing track_prediction method"
            assert hasattr(service, 'get_performance_metrics'), "Missing get_performance_metrics method"
            
            return True, "Performance tracking service initialized successfully"
        except Exception as e:
            return False, f"Performance tracking service error: {str(e)}"
    
    def test_explainability_service(self) -> Tuple[bool, str]:
        """Test Explainability Service"""
        try:
            from services.explainability_service import ExplainabilityService
            from common.database import get_db
            
            db = next(get_db())
            service = ExplainabilityService(db)
            
            assert hasattr(service, 'explain_prediction'), "Missing explain_prediction method"
            assert hasattr(service, 'get_feature_importance'), "Missing get_feature_importance method"
            
            return True, "Explainability service initialized successfully"
        except Exception as e:
            return False, f"Explainability service error: {str(e)}"
    
    def test_ai_analyzer_service(self) -> Tuple[bool, str]:
        """Test AI Analyzer Service"""
        try:
            from services.ai_analyzer_service import AIAnalyzerService
            from common.database import get_db
            
            db = next(get_db())
            service = AIAnalyzerService(db)
            
            assert hasattr(service, 'analyze'), "Missing analyze method"
            assert hasattr(service, 'generate_insights'), "Missing generate_insights method"
            
            return True, "AI analyzer service initialized successfully"
        except Exception as e:
            return False, f"AI analyzer service error: {str(e)}"
    
    def test_backtesting_service(self) -> Tuple[bool, str]:
        """Test Backtesting Service"""
        try:
            from services.backtesting_service import BacktestingService
            from common.database import get_db
            
            db = next(get_db())
            service = BacktestingService(db)
            
            assert hasattr(service, 'backtest'), "Missing backtest method"
            assert hasattr(service, 'get_results'), "Missing get_results method"
            
            return True, "Backtesting service initialized successfully"
        except Exception as e:
            return False, f"Backtesting service error: {str(e)}"
    
    def test_noise_filter_service(self) -> Tuple[bool, str]:
        """Test Noise Filter Service"""
        try:
            from services.noise_filter.service import NoiseFilterService
            from common.database import get_db
            
            db = next(get_db())
            service = NoiseFilterService(db)
            
            assert hasattr(service, 'filter_signals'), "Missing filter_signals method"
            assert hasattr(service, 'apply_filters'), "Missing apply_filters method"
            
            return True, "Noise filter service initialized successfully"
        except Exception as e:
            return False, f"Noise filter service error: {str(e)}"
    
    def test_signal_services(self) -> Tuple[bool, str]:
        """Test Signal Generation Services"""
        try:
            from services.momentum_service import MomentumService
            from services.breakout_service import BreakoutService
            from services.volume_anomaly_service import VolumeAnomalyService
            from common.database import get_db
            
            db = next(get_db())
            
            momentum = MomentumService(db)
            assert hasattr(momentum, 'generate_signal'), "Momentum: Missing generate_signal"
            
            breakout = BreakoutService(db)
            assert hasattr(breakout, 'generate_signal'), "Breakout: Missing generate_signal"
            
            volume = VolumeAnomalyService(db)
            assert hasattr(volume, 'generate_signal'), "Volume: Missing generate_signal"
            
            return True, "All signal services initialized successfully"
        except Exception as e:
            return False, f"Signal services error: {str(e)}"
    
    def test_database_connection(self) -> Tuple[bool, str]:
        """Test Database Connection"""
        try:
            from common.database import get_db
            from models import Base
            from sqlalchemy import create_engine
            from common.config import config
            
            engine = create_engine(config.DATABASE_URL)
            Base.metadata.create_all(engine)
            
            db = next(get_db())
            assert db is not None, "Database session is None"
            
            return True, "Database connection and tables created successfully"
        except Exception as e:
            return False, f"Database connection error: {str(e)}"
    
    def test_cache_service(self) -> Tuple[bool, str]:
        """Test Cache Service"""
        try:
            from common.cache import cache_manager
            
            # Test basic cache operations
            cache_manager.set("test_key", "test_value", ttl=60)
            value = cache_manager.get("test_key")
            assert value == "test_value", "Cache get/set failed"
            
            cache_manager.delete("test_key")
            
            return True, "Cache service working correctly"
        except Exception as e:
            return False, f"Cache service error: {str(e)}"
    
    def test_metrics_service(self) -> Tuple[bool, str]:
        """Test Metrics Collection Service"""
        try:
            from services.system_metrics_collector import SystemMetricsCollector
            
            collector = SystemMetricsCollector()
            assert hasattr(collector, 'collect'), "Missing collect method"
            assert hasattr(collector, 'get_metrics'), "Missing get_metrics method"
            
            return True, "Metrics service initialized successfully"
        except Exception as e:
            return False, f"Metrics service error: {str(e)}"
    
    def run_audit(self):
        """Run complete service audit"""
        print(f"\n{BLUE}{'='*70}")
        print(f"STOCK RECOMMENDATION SYSTEM - SERVICE AUDIT")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*70}{RESET}\n", flush=True)
        
        services = [
            ("Database Connection", self.test_database_connection),
            ("Cache Service", self.test_cache_service),
            ("Ingestion Service", self.test_ingestion_service),
            ("News Ingestion Service", self.test_news_ingestion_service),
            ("News Sentiment Service", self.test_news_sentiment_service),
            ("Confidence Engine", self.test_confidence_engine_service),
            ("Risk Management", self.test_risk_management_service),
            ("Market Regime Detection", self.test_market_regime_service),
            ("Learning Engine", self.test_learning_engine_service),
            ("Performance Tracking", self.test_performance_tracking_service),
            ("Explainability Service", self.test_explainability_service),
            ("AI Analyzer", self.test_ai_analyzer_service),
            ("Backtesting Service", self.test_backtesting_service),
            ("Noise Filter Service", self.test_noise_filter_service),
            ("Signal Services", self.test_signal_services),
            ("Metrics Service", self.test_metrics_service),
        ]
        
        self.total_services = len(services)
        
        for service_name, test_func in services:
            try:
                passed, message = test_func()
                self.results[service_name] = {"passed": passed, "message": message}
                
                if passed:
                    self.log("PASS", f"{service_name}: {message}")
                    self.passed_services += 1
                else:
                    self.log("FAIL", f"{service_name}: {message}")
                    self.failed_services += 1
            except Exception as e:
                self.log("FAIL", f"{service_name}: Unexpected error - {str(e)}")
                self.results[service_name] = {"passed": False, "message": str(e)}
                self.failed_services += 1
        
        self.print_summary()
    
    def print_summary(self):
        """Print audit summary"""
        print(f"\n{BLUE}{'='*70}")
        print(f"AUDIT SUMMARY")
        print(f"{'='*70}{RESET}")
        print(f"Total Services: {self.total_services}")
        print(f"{GREEN}Passed: {self.passed_services}{RESET}")
        print(f"{RED}Failed: {self.failed_services}{RESET}")
        print(f"Success Rate: {(self.passed_services/self.total_services*100):.1f}%")
        print(f"{'='*70}\n", flush=True)
        
        if self.failed_services > 0:
            print(f"{RED}Failed Services:{RESET}")
            for service_name, result in self.results.items():
                if not result["passed"]:
                    print(f"  - {service_name}: {result['message']}")
        
        return self.failed_services == 0

if __name__ == "__main__":
    try:
        audit = ServiceAudit()
        success = audit.run_audit()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"Audit failed with error: {str(e)}")
        traceback.print_exc()
        sys.exit(1)
