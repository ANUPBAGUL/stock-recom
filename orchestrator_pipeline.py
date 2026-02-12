"""Prediction Pipeline Orchestrator."""

from datetime import datetime
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from common.logging import get_logger
from common.metrics import MetricsCollector
from common.timezone import get_ist_now, format_ist


class PredictionPipeline:
    """Orchestrates all services to generate predictions."""
    
    def __init__(self, db, config: dict):
        self.db = db
        self.config = config
        self.logger = get_logger(__name__)
        self.metrics = MetricsCollector('orchestrator')
        
        # Initialize all services
        from services.noise_filter.service import NoiseFilterService
        from services.breakout_service import BreakoutService
        from services.momentum_service import MomentumService
        from services.volume_anomaly_service import VolumeAnomalyService
        from services.market_regime_service import MarketRegimeService
        from services.confidence_engine_service import ConfidenceEngine
        from services.risk_management_service import RiskManagementService
        
        self.noise_filter = NoiseFilterService(config.get('noise_filter', {}), db)
        self.breakout = BreakoutService(config.get('breakout', {}), db)
        self.momentum = MomentumService(config.get('momentum', {}), db)
        self.volume = VolumeAnomalyService(config.get('volume_anomaly', {}), db)
        self.market_regime = MarketRegimeService(config.get('market_regime', {}), db)
        self.confidence = ConfidenceEngine(config.get('confidence_engine', {}), db)
        self.risk = RiskManagementService(config.get('risk_management', {}), db)
    
    def generate_prediction(self, symbol: str) -> dict | None:
        """Generate prediction for symbol."""
        start_time = get_ist_now()
        
        try:
            self.metrics.increment("pipeline_starts")
            
            self.logger.info("Starting prediction pipeline", extra={"symbol": symbol})
            
            # 1. Filter noise
            self.logger.debug("Step 1: Filtering noise")
            filtered_data = self.noise_filter.filter_moves(symbol)
            if not filtered_data:
                self.logger.warning("No filtered data", extra={"symbol": symbol})
                return None
            
            # 2. Generate signals (parallel)
            self.logger.debug("Step 2: Generating signals")
            breakout_signal = self.breakout.detect(symbol)
            momentum_signal = self.momentum.detect(symbol)
            volume_signal = self.volume.detect(symbol)
            
            signals = {
                'breakout': breakout_signal,
                'momentum': momentum_signal,
                'volume': volume_signal
            }
            
            signals = {k: v for k, v in signals.items() if v is not None}
            
            if not signals:
                self.logger.warning("No signals generated", extra={"symbol": symbol})
                return None
            
            # 3. Get market regime
            self.logger.debug("Step 3: Detecting market regime")
            regime = self.market_regime.get_current_regime(symbol)
            if not regime:
                self.logger.warning("No regime found", extra={"symbol": symbol})
                return None
            
            # 4. Calculate confidence
            self.logger.debug("Step 4: Calculating confidence")
            prediction = self.confidence.calculate_confidence(symbol)
            if not prediction:
                self.logger.warning("Confidence calculation failed", extra={"symbol": symbol})
                return None
            
            # 5. Apply risk filters
            self.logger.debug("Step 5: Applying risk filters")
            risk_validation = self.risk.validate_prediction(prediction)
            
            if not risk_validation.get('is_valid', False):
                self.logger.info("Risk filter rejected trade", extra={
                    "symbol": symbol,
                    "reason": risk_validation.get('reason', 'Unknown')
                })
                prediction.action = 'HOLD'
                prediction.reason = f"Risk filter: {risk_validation.get('reason', 'Unknown')}"
            
            execution_time = (datetime.utcnow() - start_time).total_seconds()
            
            result = {
                'prediction': prediction,
                'signals': signals,
                'regime': regime,
                'risk_validation': risk_validation,
                'execution_time_seconds': execution_time,
                'status': 'success'
            }
            
            self.metrics.increment("pipeline_success")
            self.logger.info("Prediction pipeline complete", extra={
                "symbol": symbol,
                "action": prediction.action,
                "confidence": prediction.confidence,
                "execution_time": execution_time
            })
            
            return result
            
        except Exception as e:
            self.logger.error("Prediction pipeline failed", extra={
                "symbol": symbol,
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            self.metrics.increment("pipeline_errors")
            return None
    
    def generate_predictions_batch(self, symbols: list[str]) -> dict:
        """Generate predictions for multiple symbols."""
        results = {}
        workers = self.config.get('parallel_workers', 4)
        
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(self.generate_prediction, symbol): symbol
                for symbol in symbols
            }
            
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    result = future.result()
                    results[symbol] = result
                except Exception as e:
                    self.logger.error(f"Failed to generate prediction for {symbol}", extra={
                        "error": str(e)
                    })
                    results[symbol] = {'status': 'error', 'error': str(e)}
        
        return results
    
    def get_health_status(self) -> dict:
        """Get health status of all services."""
        return {
            'noise_filter': self.noise_filter.health_check(),
            'breakout': self.breakout.health_check(),
            'momentum': self.momentum.health_check(),
            'volume': self.volume.health_check(),
            'market_regime': self.market_regime.health_check(),
            'confidence': self.confidence.health_check(),
            'risk': self.risk.health_check()
        }
    
    def get_metrics(self) -> dict:
        """Get orchestrator metrics."""
        return {
            'pipeline_starts': self.metrics.get('pipeline_starts', 0),
            'pipeline_success': self.metrics.get('pipeline_success', 0),
            'pipeline_errors': self.metrics.get('pipeline_errors', 0)
        }
