"""Prediction pipeline orchestrator."""

from datetime import datetime
from common.logging import get_logger
from common.metrics import MetricsCollector
from services.noise_filter.service import NoiseFilterService
from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from services.market_regime_service import MarketRegimeService
from services.confidence_engine_service import ConfidenceEngine


class PredictionPipeline:
    """Orchestrates all services to generate predictions."""
    
    def __init__(self, db, config: dict):
        self.db = db
        self.config = config
        self.logger = get_logger(__name__)
        self.metrics = MetricsCollector("pipeline")
        
        # Initialize services
        self.noise_filter = NoiseFilterService(config.get('noise_filter', {}), db)
        self.breakout = BreakoutService(config.get('breakout', {}), db)
        self.momentum = MomentumService(config.get('momentum', {}), db)
        self.volume = VolumeAnomalyService(config.get('volume', {}), db)
        self.regime = MarketRegimeService(config.get('market_regime', {}), db)
        self.confidence = ConfidenceEngine(config.get('confidence_engine', {}), db)
    
    def generate_prediction(self, symbol: str):
        """Generate prediction for symbol."""
        try:
            self.metrics.increment("pipeline_executions")
            
            self.logger.info("Starting prediction pipeline", extra={"symbol": symbol})
            
            # 1. Generate signals (parallel execution)
            breakout_signal = self.breakout.detect(symbol)
            momentum_signal = self.momentum.detect(symbol)
            volume_signal = self.volume.detect(symbol)
            
            signals = [s for s in [breakout_signal, momentum_signal, volume_signal] if s]
            
            if not signals:
                self.logger.warning("No signals generated", extra={"symbol": symbol})
                return None
            
            # 2. Get market regime
            market_regime = self.regime.get_regime(symbol)
            if market_regime is None:
                self.logger.warning("Could not determine market regime", extra={"symbol": symbol})
                return None
            
            # 3. Calculate confidence
            prediction = self.confidence.calculate_confidence(signals, market_regime)
            
            if prediction:
                self.logger.info("Prediction generated", extra={
                    "symbol": symbol,
                    "action": prediction.action,
                    "confidence": prediction.confidence
                })
                self.metrics.increment("pipeline_success")
            else:
                self.metrics.increment("pipeline_failures")
            
            return prediction
            
        except Exception as e:
            self.logger.error("Pipeline failed", extra={"symbol": symbol, "error": str(e)})
            self.metrics.increment("pipeline_errors")
            return None
    
    def health_check(self) -> dict:
        """Check health of all services."""
        return {
            'noise_filter': self.noise_filter.health_check(),
            'breakout': self.breakout.health_check(),
            'momentum': self.momentum.health_check(),
            'volume': self.volume.health_check(),
            'regime': self.regime.health_check(),
            'confidence': self.confidence.health_check()
        }
    
    def get_metrics(self) -> dict:
        """Get metrics from all services."""
        return {
            'pipeline': self.metrics.get_all(),
            'noise_filter': self.noise_filter.get_metrics(),
            'breakout': self.breakout.get_metrics(),
            'momentum': self.momentum.get_metrics(),
            'volume': self.volume.get_metrics(),
            'regime': self.regime.get_metrics(),
            'confidence': self.confidence.get_metrics()
        }
