"""Signal repository for database operations."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc
from common.repository import BaseRepository
from models import Signal as SignalModel


class SignalRepository(BaseRepository):
    """Repository for signal persistence and retrieval."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def save(self, signal_data: dict) -> SignalModel:
        """Save signal to database."""
        signal = SignalModel(
            symbol=signal_data['symbol'],
            signal_type=signal_data['signal_type'],
            direction=signal_data['direction'],
            strength=signal_data['strength'],
            reason=signal_data['reason'],
            metadata=signal_data.get('metadata', {}),
            detected_at=signal_data['detected_at'],
            created_at=datetime.utcnow()
        )
        self.db.add(signal)
        self.db.commit()
        return signal
    
    def save_batch(self, signals: list[dict]) -> list[SignalModel]:
        """Save multiple signals."""
        models = []
        for signal_data in signals:
            model = SignalModel(
                symbol=signal_data['symbol'],
                signal_type=signal_data['signal_type'],
                direction=signal_data['direction'],
                strength=signal_data['strength'],
                reason=signal_data['reason'],
                metadata=signal_data.get('metadata', {}),
                detected_at=signal_data['detected_at'],
                created_at=datetime.utcnow()
            )
            models.append(model)
        
        self.db.add_all(models)
        self.db.commit()
        return models
    
    def get_recent_signals(
        self,
        symbol: str,
        signal_type: str = None,
        hours: int = 24
    ) -> list[SignalModel]:
        """Get recent signals for symbol."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        query = self.db.query(SignalModel).filter(
            SignalModel.symbol == symbol,
            SignalModel.created_at >= cutoff
        )
        
        if signal_type:
            query = query.filter(SignalModel.signal_type == signal_type)
        
        return query.order_by(desc(SignalModel.created_at)).all()
    
    def get_recent_prices(
        self,
        symbol: str,
        lookback: int = 100
    ) -> list:
        """Get recent price data for indicator calculation."""
        from models import PriceRaw
        
        results = self.db.query(PriceRaw).filter(
            PriceRaw.symbol == symbol
        ).order_by(desc(PriceRaw.timestamp)).limit(lookback).all()
        
        # Reverse to get chronological order
        return list(reversed(results))
    
    def save_prediction(self, prediction) -> None:
        """Save prediction to database."""
        from models import Prediction as PredictionModel
        
        pred = PredictionModel(
            symbol=prediction.symbol,
            action=prediction.action,
            confidence=prediction.confidence,
            signal_breakdown=prediction.signal_breakdown,
            regime=prediction.regime,
            regime_multiplier=prediction.regime_multiplier,
            created_at=prediction.timestamp
        )
        self.db.add(pred)
        self.db.commit()
    
    def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            self.db.query(SignalModel).limit(1).all()
            return True
        except Exception:
            return False
