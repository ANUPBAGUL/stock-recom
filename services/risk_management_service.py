"""Risk Management Service."""

from datetime import datetime
from services.base_service import BaseService
from services.risk_management_models import RiskValidation, RiskLevel, TradeLog
from services.risk_management_repository import RiskRepository
from services.risk_management_validators import (
    StopLossValidator,
    RewardRiskValidator,
    PositionSizer,
    NoTradeZoneValidator
)


class RiskManagementService(BaseService):
    """Validates predictions against risk criteria."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = RiskRepository(db)
        
        self.stop_loss_validator = StopLossValidator(config.get('stop_loss', {}))
        self.reward_risk_validator = RewardRiskValidator(config.get('reward_risk', {}))
        self.position_sizer = PositionSizer(config.get('position_sizing', {}))
        self.no_trade_zone = NoTradeZoneValidator(config.get('no_trade_zones', {}))
        
        self.min_reward_to_risk = config.get('reward_risk', {}).get('min_reward_to_risk', 1.5)
        self.max_daily_loss = config.get('daily_limits', {}).get('max_daily_loss_pct', 2.0)
        self.portfolio_value = config.get('portfolio_value', 10000)
    
    def validate_signal(self, prediction: dict) -> RiskValidation:
        """Wrapper for validate_prediction."""
        return self.validate_prediction(prediction)
    
    def validate_prediction(self, prediction: dict) -> RiskValidation:
        """Validate prediction against all risk criteria."""
        try:
            self.metrics.increment("validations")
            
            reasons = []
            is_valid = True
            risk_level = RiskLevel.LOW
            
            # 1. Check no-trade zones
            if self.no_trade_zone.is_in_no_trade_zone(prediction):
                reasons.append("In no-trade zone")
                is_valid = False
                risk_level = RiskLevel.CRITICAL
            
            # 2. Calculate stop loss
            stop_loss = self.stop_loss_validator.calculate(prediction)
            if stop_loss is None:
                reasons.append("Cannot calculate stop loss")
                is_valid = False
            
            # 3. Calculate take profit
            take_profit = self._calculate_take_profit(prediction, stop_loss)
            
            # 4. Validate reward-to-risk ratio
            reward_to_risk = None
            if stop_loss and take_profit:
                reward_to_risk = self.reward_risk_validator.calculate(
                    entry=prediction.get('current_price', 0),
                    stop_loss=stop_loss,
                    take_profit=take_profit
                )
                
                if reward_to_risk < self.min_reward_to_risk:
                    reasons.append(
                        f"Reward-to-risk {reward_to_risk:.2f} < {self.min_reward_to_risk}"
                    )
                    is_valid = False
                    risk_level = RiskLevel.HIGH
            
            # 5. Calculate position size
            position_size = self.position_sizer.calculate(
                prediction=prediction,
                stop_loss=stop_loss,
                portfolio_value=self.portfolio_value
            )
            
            # 6. Check daily loss limit
            daily_loss = self.repo.get_daily_loss()
            daily_loss_remaining = self.max_daily_loss - daily_loss
            
            if daily_loss_remaining <= 0:
                reasons.append("Daily loss limit reached")
                is_valid = False
                risk_level = RiskLevel.CRITICAL
            
            # 7. Check if position size exceeds remaining daily loss
            if stop_loss:
                potential_loss = position_size * abs(
                    prediction.get('current_price', 0) - stop_loss
                )
                
                if potential_loss > daily_loss_remaining:
                    reasons.append(
                        f"Potential loss exceeds remaining daily loss"
                    )
                    is_valid = False
                    risk_level = RiskLevel.HIGH
            
            validation = RiskValidation(
                is_valid=is_valid,
                risk_level=risk_level,
                reasons=reasons,
                position_size=position_size,
                stop_loss_price=stop_loss,
                take_profit_price=take_profit,
                reward_to_risk_ratio=reward_to_risk,
                daily_loss_so_far=daily_loss,
                max_daily_loss=self.max_daily_loss,
                daily_loss_remaining=daily_loss_remaining
            )
            
            self._log_validation(prediction, validation)
            
            if is_valid:
                self.metrics.increment("validations_passed")
                from services.system_metrics_collector import get_metrics_collector
                get_metrics_collector().record_approval(approved=True)
            else:
                self.metrics.increment("validations_rejected")
                from services.system_metrics_collector import get_metrics_collector
                get_metrics_collector().record_approval(approved=False)
            
            self.logger.info("Prediction validated", extra={
                "symbol": prediction.get('symbol'),
                "is_valid": is_valid,
                "risk_level": risk_level,
                "position_size": position_size
            })
            
            return validation
            
        except Exception as e:
            self.logger.error("Validation failed", extra={"error": str(e)})
            self.metrics.increment("validation_errors")
            raise
    
    def should_trade(self, prediction: dict) -> bool:
        """Quick check if trade should be executed."""
        validation = self.validate_prediction(prediction)
        return validation.is_valid
    
    def _calculate_take_profit(self, prediction: dict, stop_loss: float | None) -> float | None:
        """Calculate take profit based on reward-to-risk ratio."""
        if stop_loss is None:
            return None
        
        current_price = prediction.get('current_price', 0)
        stop_loss_distance = abs(current_price - stop_loss)
        
        target_ratio = self.config.get('reward_risk', {}).get('target_reward_to_risk', 2.0)
        
        if prediction.get('action') == 'BUY':
            take_profit = current_price + (stop_loss_distance * target_ratio)
        else:
            take_profit = current_price - (stop_loss_distance * target_ratio)
        
        return take_profit
    
    def _log_validation(self, prediction: dict, validation: RiskValidation):
        """Log validation to database."""
        self.repo.insert_trade_log(TradeLog(
            symbol=prediction.get('symbol'),
            prediction_id=prediction.get('id'),
            action=prediction.get('action'),
            confidence=prediction.get('confidence', 0),
            position_size=validation.position_size,
            stop_loss=validation.stop_loss_price,
            take_profit=validation.take_profit_price,
            reward_to_risk=validation.reward_to_risk_ratio,
            is_approved=validation.is_valid,
            rejection_reason='; '.join(validation.reasons) if validation.reasons else None
        ))
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'validations': self.metrics.get('validations', 0),
            'validations_passed': self.metrics.get('validations_passed', 0),
            'validations_rejected': self.metrics.get('validations_rejected', 0),
            'validation_errors': self.metrics.get('validation_errors', 0)
        }
