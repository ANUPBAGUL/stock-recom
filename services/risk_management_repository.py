"""Risk management repository."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc
from common.repository import BaseRepository
from services.risk_management_models import TradeLog


class RiskRepository(BaseRepository):
    """Repository for risk management data."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def insert_trade_log(self, trade_log: TradeLog) -> TradeLog:
        """Insert trade log into database."""
        try:
            from models import TradeLogModel
            
            model = TradeLogModel(
                symbol=trade_log.symbol,
                prediction_id=trade_log.prediction_id,
                action=trade_log.action,
                confidence=trade_log.confidence,
                position_size=trade_log.position_size,
                stop_loss=trade_log.stop_loss,
                take_profit=trade_log.take_profit,
                reward_to_risk=trade_log.reward_to_risk,
                is_approved=trade_log.is_approved,
                rejection_reason=trade_log.rejection_reason,
                created_at=datetime.utcnow()
            )
            self.db.add(model)
            self.db.commit()
            return trade_log
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert trade log failed", extra={"error": str(e)})
            raise
    
    def get_daily_loss(self) -> float:
        """Get current daily loss percentage."""
        try:
            from models import TradeLogModel
            
            today = datetime.utcnow().date()
            trades = self.db.query(TradeLogModel).filter(
                TradeLogModel.created_at >= today,
                TradeLogModel.is_approved == True,
                TradeLogModel.pnl.isnot(None)
            ).all()
            
            if not trades:
                return 0.0
            
            total_loss = sum(t.pnl for t in trades if t.pnl < 0)
            return abs(total_loss)
        except Exception as e:
            self.logger.error("Get daily loss failed", extra={"error": str(e)})
            return 0.0
    
    def get_trades_today(self) -> list:
        """Get all trades from today."""
        try:
            from models import TradeLogModel
            
            today = datetime.utcnow().date()
            return self.db.query(TradeLogModel).filter(
                TradeLogModel.created_at >= today
            ).all()
        except Exception as e:
            self.logger.error("Get trades today failed", extra={"error": str(e)})
            return []
    
    def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            from models import TradeLogModel
            self.db.query(TradeLogModel).limit(1).all()
            return True
        except:
            return False
