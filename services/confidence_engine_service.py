"""Confidence Engine Service."""

from datetime import datetime
from services.base_service import BaseService
from services.confidence_engine_models import Prediction, PredictionAction
from services.confidence_engine_repository import PredictionRepository
from services.confidence_engine_scorers import SignalScorer, EnsembleScorer, DecisionMaker
from services.market_regime_service import MarketRegimeService


class ConfidenceEngine(BaseService):
    """Combines signals into predictions with confidence scores."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = PredictionRepository(db)
        self.regime_service = MarketRegimeService(config.get('market_regime', {}), db)
        
        self.signal_scorer = SignalScorer(config)
        self.ensemble_scorer = EnsembleScorer(config)
        self.decision_maker = DecisionMaker(config)
    
    def calculate_confidence(self, symbol: str) -> Prediction | None:
        """Calculate prediction confidence for symbol."""
        try:
            self.metrics.increment("calculate_attempts")
            
            signals = self._fetch_latest_signals(symbol)
            if not signals:
                self.logger.warning("No signals found", extra={"symbol": symbol})
                return None
            
            regime = self._fetch_market_regime(symbol)
            if not regime:
                self.logger.warning("No regime found", extra={"symbol": symbol})
                return None
            
            signal_scores = self.signal_scorer.score_signals(signals)
            combined_score = self.ensemble_scorer.combine(signal_scores)
            
            regime_multiplier = self._get_regime_multiplier(
                regime, 
                combined_score['direction']
            )
            adjusted_confidence = combined_score['confidence'] * regime_multiplier
            adjusted_confidence = min(adjusted_confidence, 1.0)
            
            action = self.decision_maker.decide(
                confidence=adjusted_confidence,
                direction=combined_score['direction'],
                regime=regime
            )
            
            reason = self._generate_reason(
                signal_scores,
                regime,
                action,
                adjusted_confidence
            )
            
            prediction = Prediction(
                symbol=symbol,
                action=action,
                confidence=adjusted_confidence,
                breakout_signal=signal_scores.get('breakout'),
                momentum_signal=signal_scores.get('momentum'),
                volume_anomaly=signal_scores.get('volume_anomaly'),
                regime=regime.get('regime'),
                regime_multiplier=regime_multiplier,
                reason=reason,
                signal_breakdown={
                    'raw_signals': signal_scores,
                    'combined_score': combined_score,
                    'regime_multiplier': regime_multiplier
                },
                predicted_at=datetime.utcnow()
            )
            
            self.repo.insert_prediction(prediction)
            
            self.metrics.increment("prediction_generated")
            from services.system_metrics_collector import get_metrics_collector
            get_metrics_collector().record_prediction(adjusted_confidence)
            self.logger.info("Prediction generated", extra={
                "symbol": symbol,
                "action": action,
                "confidence": adjusted_confidence
            })
            
            return prediction
            
        except Exception as e:
            self.logger.error("Confidence calculation failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("calculation_errors")
            return None
    
    def _fetch_latest_signals(self, symbol: str) -> dict | None:
        """Fetch latest signals from all signal services."""
        signals = {}
        
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            signal = self.repo.get_latest_signal(symbol, signal_type)
            if signal:
                signals[signal_type] = signal
        
        return signals if signals else None
    
    def _fetch_market_regime(self, symbol: str) -> dict | None:
        """Fetch current market regime."""
        # Try to get from database first
        regime = self.repo.get_latest_regime(symbol)
        
        # If not found, detect it now
        if not regime:
            regime = self.regime_service.detect_regime(symbol)
        
        return regime
    
    def _get_regime_multiplier(self, regime: dict, direction: str) -> float:
        """Get regime multiplier based on alignment."""
        return self.regime_service.get_regime_multiplier(regime, direction)
    
    def _generate_reason(self, signal_scores: dict, regime: dict, action: str, confidence: float) -> str:
        """Generate human-readable reason for prediction."""
        reasons = []
        
        if signal_scores.get('breakout', 0) > 0.5:
            reasons.append(f"Breakout ({signal_scores['breakout']:.0%})")
        
        if signal_scores.get('momentum', 0) > 0.5:
            reasons.append(f"Momentum ({signal_scores['momentum']:.0%})")
        
        if signal_scores.get('volume_anomaly', 0) > 0.5:
            reasons.append(f"Volume ({signal_scores['volume_anomaly']:.0%})")
        
        regime_text = regime.get('regime', 'unknown').capitalize()
        reasons.append(f"{regime_text} market")
        
        reason = f"{action}: {', '.join(reasons)} ({confidence:.0%})"
        return reason
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'calculate_attempts': self.metrics.get('calculate_attempts', 0),
            'prediction_generated': self.metrics.get('prediction_generated', 0),
            'calculation_errors': self.metrics.get('calculation_errors', 0)
        }
