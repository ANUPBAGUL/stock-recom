"""Main prediction pipeline orchestrator."""

from datetime import datetime
from common.logging import get_logger
from common.market_hours import IST_TIMEZONE
from services.system_metrics_collector import get_metrics_collector
import time

logger = get_logger(__name__)

class PredictionPipeline:
    """Orchestrates all services for predictions."""
    
    def __init__(self, db, config):
        self.db = db
        self.config = config
        self.logger = logger
        self.metrics = get_metrics_collector()
    
    def generate_prediction(self, symbol: str) -> dict:
        """Generate prediction for a symbol."""
        start_time = time.time()
        try:
            # Get signals (mock for now)
            breakout_signal = self._get_breakout_signal(symbol)
            momentum_signal = self._get_momentum_signal(symbol)
            volume_signal = self._get_volume_signal(symbol)
            
            # Calculate confidence
            confidence = self._calculate_confidence(
                breakout_signal,
                momentum_signal,
                volume_signal
            )
            
            # Make decision
            action = self._make_decision(confidence)
            
            prediction = {
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'timestamp': datetime.now(IST_TIMEZONE).isoformat(),
                'signals': {
                    'breakout': breakout_signal,
                    'momentum': momentum_signal,
                    'volume': volume_signal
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
    
    def _get_breakout_signal(self, symbol: str) -> float:
        """Get breakout signal strength (0-1)."""
        # TODO: Integrate with BreakoutService
        return 0.5
    
    def _get_momentum_signal(self, symbol: str) -> float:
        """Get momentum signal strength (0-1)."""
        # TODO: Integrate with MomentumService
        return 0.5
    
    def _get_volume_signal(self, symbol: str) -> float:
        """Get volume signal strength (0-1)."""
        # TODO: Integrate with VolumeAnomalyService
        return 0.5
    
    def _calculate_confidence(self, breakout: float, momentum: float, volume: float) -> float:
        """Calculate overall confidence (0-1)."""
        weights = {
            'breakout': 0.40,
            'momentum': 0.35,
            'volume': 0.25
        }
        confidence = (
            breakout * weights['breakout'] +
            momentum * weights['momentum'] +
            volume * weights['volume']
        )
        return min(1.0, max(0.0, confidence))
    
    def _make_decision(self, confidence: float) -> str:
        """Make BUY/SELL/HOLD decision based on confidence."""
        if confidence > 0.65:
            return "BUY"
        elif confidence < 0.35:
            return "SELL"
        else:
            return "HOLD"
