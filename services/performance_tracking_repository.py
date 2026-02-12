"""Performance tracking repository."""

from common.repository import BaseRepository
from services.performance_tracking_models import PredictionOutcome, SignalMetrics
from datetime import datetime, timedelta
from sqlalchemy.orm import Session


class PerformanceRepository(BaseRepository):
    """Repository for performance tracking data."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def insert_outcome(self, outcome: PredictionOutcome) -> int:
        """Insert prediction outcome."""
        try:
            from models import PredictionOutcomeModel
            
            model = PredictionOutcomeModel(
                prediction_id=outcome.prediction_id,
                symbol=outcome.symbol,
                action=outcome.action,
                confidence=outcome.confidence,
                entry_price=outcome.entry_price,
                entry_time=outcome.entry_time,
                exit_price=outcome.exit_price,
                exit_time=outcome.exit_time,
                outcome=outcome.outcome.value,
                pnl=outcome.pnl,
                pnl_pct=outcome.pnl_pct,
                holding_minutes=outcome.holding_minutes,
                created_at=outcome.created_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert outcome failed", extra={"error": str(e)})
            raise
    
    def insert_signal_metrics(self, metrics: SignalMetrics) -> int:
        """Insert signal performance metrics."""
        try:
            from models import SignalPerformanceModel
            
            model = SignalPerformanceModel(
                signal_type=metrics.signal_type,
                total_signals=metrics.total_signals,
                winning_signals=metrics.winning_signals,
                losing_signals=metrics.losing_signals,
                breakeven_signals=metrics.breakeven_signals,
                win_rate=metrics.win_rate,
                loss_rate=metrics.loss_rate,
                total_pnl=metrics.total_pnl,
                avg_win=metrics.avg_win,
                avg_loss=metrics.avg_loss,
                profit_factor=metrics.profit_factor,
                max_drawdown=metrics.max_drawdown,
                sharpe_ratio=metrics.sharpe_ratio,
                avg_confidence_winners=metrics.avg_confidence_winners,
                avg_confidence_losers=metrics.avg_confidence_losers,
                updated_at=metrics.updated_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert signal metrics failed", extra={"error": str(e)})
            raise
    
    def get_prediction(self, prediction_id: int) -> dict | None:
        """Get prediction by ID."""
        try:
            from models import PredictionModel
            
            pred = self.db.query(PredictionModel).filter(
                PredictionModel.id == prediction_id
            ).first()
            
            if not pred:
                return None
            
            return {
                'id': pred.id,
                'symbol': pred.symbol,
                'action': pred.action,
                'confidence': pred.confidence,
                'current_price': pred.current_price,
                'predicted_at': pred.predicted_at
            }
        except Exception as e:
            self.logger.error("Get prediction failed", extra={"error": str(e)})
            return None
    
    def get_price_at_time(self, symbol: str, timestamp: datetime) -> float | None:
        """Get price at specific time (next day close)."""
        try:
            from models import PriceModel
            
            price = self.db.query(PriceModel).filter(
                PriceModel.symbol == symbol,
                PriceModel.timestamp <= timestamp
            ).order_by(PriceModel.timestamp.desc()).first()
            
            return price.close_price if price else None
        except Exception as e:
            self.logger.error("Get price failed", extra={"error": str(e)})
            return None
    
    def get_outcomes_by_signal(self, signal_type: str, days: int = 30) -> list[dict]:
        """Get outcomes for a signal type."""
        try:
            from models import PredictionOutcomeModel, PredictionModel, SignalModel
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            outcomes = self.db.query(
                PredictionOutcomeModel.id,
                PredictionOutcomeModel.outcome,
                PredictionOutcomeModel.pnl,
                PredictionOutcomeModel.confidence,
                SignalModel.signal_type
            ).join(
                PredictionModel, PredictionOutcomeModel.prediction_id == PredictionModel.id
            ).join(
                SignalModel, PredictionModel.id == SignalModel.prediction_id
            ).filter(
                SignalModel.signal_type == signal_type,
                PredictionOutcomeModel.created_at >= cutoff_date
            ).order_by(PredictionOutcomeModel.created_at.desc()).all()
            
            return [
                {
                    'id': o[0],
                    'outcome': o[1],
                    'pnl': o[2],
                    'confidence': o[3],
                    'signal_type': o[4]
                }
                for o in outcomes
            ]
        except Exception as e:
            self.logger.error("Get outcomes by signal failed", extra={"error": str(e)})
            return []
    
    def get_all_outcomes(self, days: int = 30) -> list[dict]:
        """Get all outcomes for period."""
        try:
            from models import PredictionOutcomeModel, PredictionModel, SignalModel
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            outcomes = self.db.query(
                PredictionOutcomeModel.id,
                PredictionOutcomeModel.outcome,
                PredictionOutcomeModel.pnl,
                PredictionOutcomeModel.confidence,
                SignalModel.signal_type
            ).join(
                PredictionModel, PredictionOutcomeModel.prediction_id == PredictionModel.id
            ).join(
                SignalModel, PredictionModel.id == SignalModel.prediction_id
            ).filter(
                PredictionOutcomeModel.created_at >= cutoff_date
            ).order_by(PredictionOutcomeModel.created_at.desc()).all()
            
            return [
                {
                    'id': o[0],
                    'outcome': o[1],
                    'pnl': o[2],
                    'confidence': o[3],
                    'signal_type': o[4]
                }
                for o in outcomes
            ]
        except Exception as e:
            self.logger.error("Get all outcomes failed", extra={"error": str(e)})
            return []
