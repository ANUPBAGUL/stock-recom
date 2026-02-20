"""Main prediction pipeline orchestrator."""

from datetime import datetime
from common.logging import get_logger
from common.market_hours import IST_TIMEZONE
from services.system_metrics_collector import get_metrics_collector
from services.breakout_service import BreakoutService
from services.momentum_service import MomentumService
from services.volume_anomaly_service import VolumeAnomalyService
from services.confidence_engine_service import ConfidenceEngine
import time

logger = get_logger(__name__)

class PredictionPipeline:
    """Orchestrates all services for predictions."""
    
    def __init__(self, db, config):
        self.db = db
        self.config = config
        self.logger = logger
        self.metrics = get_metrics_collector()
        
        # Initialize signal services
        self.breakout_service = BreakoutService(config.get_signal_config().get('breakout', {}), db)
        self.momentum_service = MomentumService(config.get_signal_config().get('momentum', {}), db)
        self.volume_service = VolumeAnomalyService(config.get_signal_config().get('volume', {}), db)
        self.confidence_engine = ConfidenceEngine(config.get_confidence_engine_config(), db)
    
    def generate_prediction(self, symbol: str) -> dict:
        """Generate prediction for a symbol."""
        start_time = time.time()
        try:
            # Get signals from all services
            breakout_signal = self.breakout_service.detect(symbol)
            momentum_signal = self.momentum_service.detect(symbol)
            volume_signal = self.volume_service.detect(symbol)
            
            # Extract signal strengths
            breakout_strength = breakout_signal.strength if breakout_signal else 0.0
            momentum_strength = momentum_signal.strength if momentum_signal else 0.0
            volume_strength = volume_signal.strength if volume_signal else 0.0
            
            # Calculate confidence using confidence engine
            confidence = self.confidence_engine.calculate_confidence(
                breakout=breakout_strength,
                momentum=momentum_strength,
                volume=volume_strength
            )
            
            # Make decision
            action = self._make_decision(confidence)
            
            prediction = {
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'timestamp': datetime.now(IST_TIMEZONE).isoformat(),
                'signals': {
                    'breakout': {
                        'strength': breakout_strength,
                        'direction': breakout_signal.direction if breakout_signal else None,
                        'reason': breakout_signal.reason if breakout_signal else None
                    },
                    'momentum': {
                        'strength': momentum_strength,
                        'direction': momentum_signal.direction if momentum_signal else None,
                        'reason': momentum_signal.reason if momentum_signal else None
                    },
                    'volume': {
                        'strength': volume_strength,
                        'direction': volume_signal.direction if volume_signal else None,
                        'reason': volume_signal.reason if volume_signal else None
                    }
                }
            }
            
            # Record metrics
            self.metrics.record_prediction(confidence)
            latency_ms = (time.time() - start_time) * 1000
            self.metrics.record_latency(latency_ms)
            
            self.logger.info(
                "Prediction generated",
                extra={
                    "symbol": symbol,
                    "action": action,
                    "confidence": confidence
                }
            )
            
            return prediction
            
        except Exception as e:
            self.metrics.record_error()
            self.logger.error(f"Prediction failed for {symbol}: {str(e)}")
            raise
    
    def generate_predictions_batch(self, symbols: list[str]) -> dict:
        """Generate predictions for multiple symbols."""
        predictions = {}
        for symbol in symbols:
            try:
                predictions[symbol] = self.generate_prediction(symbol)
            except Exception as e:
                self.logger.error(f"Failed to generate prediction for {symbol}: {str(e)}")
                predictions[symbol] = {
                    'symbol': symbol,
                    'action': 'HOLD',
                    'confidence': 0.0,
                    'error': str(e)
                }
        return predictions
    
    def _make_decision(self, confidence: float) -> str:
        """Make BUY/SELL/HOLD decision based on confidence."""
        if confidence > 0.65:
            return "BUY"
        elif confidence < 0.35:
            return "SELL"
        else:
            return "HOLD"
