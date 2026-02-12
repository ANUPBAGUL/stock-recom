"""Learning engine repository."""

from common.repository import BaseRepository
from services.learning_engine_models import SignalWeights, WeightUpdate, WeightRollback
from datetime import datetime, timedelta
from sqlalchemy.orm import Session


class WeightRepository(BaseRepository):
    """Repository for weight management."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def get_current_weights(self) -> SignalWeights | None:
        """Get current active weights."""
        try:
            from models import SignalWeightsModel
            
            weights = self.db.query(SignalWeightsModel).filter(
                SignalWeightsModel.is_active == True
            ).order_by(SignalWeightsModel.version.desc()).first()
            
            if not weights:
                return None
            
            return SignalWeights(
                id=weights.id,
                version=weights.version,
                breakout_weight=weights.breakout_weight,
                momentum_weight=weights.momentum_weight,
                volume_weight=weights.volume_weight,
                is_active=weights.is_active,
                created_at=weights.created_at,
                updated_at=weights.updated_at
            )
        except Exception as e:
            self.logger.error("Get current weights failed", extra={"error": str(e)})
            return None
    
    def get_weights_by_version(self, version: int) -> SignalWeights | None:
        """Get weights by version."""
        try:
            from models import SignalWeightsModel
            
            weights = self.db.query(SignalWeightsModel).filter(
                SignalWeightsModel.version == version
            ).first()
            
            if not weights:
                return None
            
            return SignalWeights(
                id=weights.id,
                version=weights.version,
                breakout_weight=weights.breakout_weight,
                momentum_weight=weights.momentum_weight,
                volume_weight=weights.volume_weight,
                is_active=weights.is_active,
                created_at=weights.created_at,
                updated_at=weights.updated_at
            )
        except Exception as e:
            self.logger.error("Get weights by version failed", extra={"error": str(e)})
            return None
    
    def insert_weights(self, weights: SignalWeights) -> int:
        """Insert new weights."""
        try:
            from models import SignalWeightsModel
            
            model = SignalWeightsModel(
                version=weights.version,
                breakout_weight=weights.breakout_weight,
                momentum_weight=weights.momentum_weight,
                volume_weight=weights.volume_weight,
                is_active=weights.is_active,
                created_at=weights.created_at,
                updated_at=weights.updated_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert weights failed", extra={"error": str(e)})
            raise
    
    def update_weights(self, weights: SignalWeights) -> bool:
        """Update weights."""
        try:
            from models import SignalWeightsModel
            
            model = self.db.query(SignalWeightsModel).filter(
                SignalWeightsModel.id == weights.id
            ).first()
            
            if not model:
                return False
            
            model.is_active = weights.is_active
            model.updated_at = datetime.utcnow()
            self.db.commit()
            return True
        except Exception as e:
            self.db.rollback()
            self.logger.error("Update weights failed", extra={"error": str(e)})
            return False
    
    def insert_weight_update(self, update: WeightUpdate) -> int:
        """Insert weight update record."""
        try:
            from models import WeightUpdateModel
            
            model = WeightUpdateModel(
                from_version=update.from_version,
                to_version=update.to_version,
                breakout_change=update.breakout_change,
                momentum_change=update.momentum_change,
                volume_change=update.volume_change,
                reason=update.reason,
                performance_before=update.performance_before,
                performance_after=update.performance_after,
                created_at=update.created_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert weight update failed", extra={"error": str(e)})
            raise
    
    def insert_rollback(self, rollback: WeightRollback) -> int:
        """Insert rollback record."""
        try:
            from models import WeightRollbackModel
            
            model = WeightRollbackModel(
                from_version=rollback.from_version,
                to_version=rollback.to_version,
                reason=rollback.reason,
                created_at=rollback.created_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert rollback failed", extra={"error": str(e)})
            raise
    
    def get_signal_performance(self, signal_type: str) -> dict | None:
        """Get performance metrics for signal type."""
        try:
            from models import SignalPerformanceModel
            
            perf = self.db.query(SignalPerformanceModel).filter(
                SignalPerformanceModel.signal_type == signal_type
            ).order_by(SignalPerformanceModel.updated_at.desc()).first()
            
            if not perf:
                return None
            
            return {
                'signal_type': perf.signal_type,
                'win_rate': perf.win_rate,
                'profit_factor': perf.profit_factor,
                'total_signals': perf.total_signals,
                'avg_win': perf.avg_win,
                'avg_loss': perf.avg_loss
            }
        except Exception as e:
            self.logger.error("Get signal performance failed", extra={"error": str(e)})
            return None
    
    def get_previous_performance(self) -> dict | None:
        """Get previous overall performance."""
        try:
            from models import SignalPerformanceModel
            
            # Get average of all signals from previous day
            cutoff = datetime.utcnow() - timedelta(days=1)
            
            perfs = self.db.query(SignalPerformanceModel).filter(
                SignalPerformanceModel.updated_at < cutoff
            ).all()
            
            if not perfs:
                return None
            
            avg_win_rate = sum(p.win_rate for p in perfs) / len(perfs)
            
            return {'win_rate': avg_win_rate}
        except Exception as e:
            self.logger.error("Get previous performance failed", extra={"error": str(e)})
            return None
