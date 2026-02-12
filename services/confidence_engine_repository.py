"""Confidence engine repository."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc
from common.repository import BaseRepository
from services.confidence_engine_models import Prediction


class PredictionRepository(BaseRepository):
    """Repository for prediction persistence."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def insert_prediction(self, prediction: Prediction) -> Prediction:
        """Insert prediction into database."""
        try:
            from models import PredictionModel
            
            model = PredictionModel(
                symbol=prediction.symbol,
                action=prediction.action,
                confidence=prediction.confidence,
                breakout_signal=prediction.breakout_signal,
                momentum_signal=prediction.momentum_signal,
                volume_signal=prediction.volume_signal,
                regime=prediction.regime,
                regime_multiplier=prediction.regime_multiplier,
                reason=prediction.reason,
                signal_breakdown=prediction.signal_breakdown,
                predicted_at=prediction.predicted_at,
                created_at=datetime.utcnow()
            )
            self.db.add(model)
            self.db.commit()
            return prediction
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert prediction failed", extra={"error": str(e)})
            raise
    
    def get_latest_signal(self, symbol: str, signal_type: str) -> dict | None:
        """Get latest signal of specific type."""
        try:
            from models import Signal as SignalModel
            
            result = self.db.query(SignalModel).filter(
                SignalModel.symbol == symbol,
                SignalModel.signal_type == signal_type
            ).order_by(desc(SignalModel.created_at)).first()
            
            if not result:
                return None
            
            return {
                'symbol': result.symbol,
                'signal_type': result.signal_type,
                'direction': result.direction,
                'strength': result.strength,
                'reason': result.reason,
                'metadata': result.metadata,
                'created_at': result.created_at
            }
        except Exception as e:
            self.logger.error("Get latest signal failed", extra={"error": str(e)})
            return None
    
    def get_latest_regime(self, symbol: str) -> dict | None:
        """Get latest market regime."""
        try:
            from models import MarketRegimeModel
            
            result = self.db.query(MarketRegimeModel).filter(
                MarketRegimeModel.symbol == symbol
            ).order_by(desc(MarketRegimeModel.created_at)).first()
            
            if not result:
                return None
            
            return {
                'symbol': result.symbol,
                'regime': result.regime,
                'trend_strength': result.trend_strength,
                'confidence': result.confidence,
                'sma_short': result.sma_short,
                'sma_long': result.sma_long,
                'atr': result.atr,
                'adx': result.adx,
                'created_at': result.created_at
            }
        except Exception as e:
            self.logger.error("Get latest regime failed", extra={"error": str(e)})
            return None
    
    def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            from models import PredictionModel
            self.db.query(PredictionModel).limit(1).all()
            return True
        except:
            return False
