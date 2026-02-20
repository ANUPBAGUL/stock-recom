"""Performance tracking service."""

from datetime import datetime, timedelta
from common.base_service import BaseService
from services.system_metrics_collector import get_metrics_collector
from services.performance_tracking_models import (
    PredictionOutcome, SignalMetrics, OverallPerformance, OutcomeType
)
from services.performance_tracking_repository import PerformanceRepository


class PerformanceTrackingService(BaseService):
    """Tracks prediction performance and calculates metrics."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = PerformanceRepository(db)
        self.metrics_collector = get_metrics_collector()
        self.holding_period_hours = config.get('tracking', {}).get('holding_period_hours', 24)
    
    def track_prediction(self, prediction_id: int) -> PredictionOutcome | None:
        """Wrapper for track_prediction_outcome."""
        return self.track_prediction_outcome(prediction_id)
    
    def track_prediction_outcome(self, prediction_id: int) -> PredictionOutcome | None:
        """Track outcome of a prediction."""
        try:
            self.metrics.increment("track_attempts")
            self.metrics_collector.record_trade("track_attempt")
            
            # Fetch prediction
            prediction = self.repo.get_prediction(prediction_id)
            if not prediction:
                self.logger.warning("Prediction not found", extra={"prediction_id": prediction_id})
                return None
            
            # Fetch actual price (next day close)
            actual_price = self.repo.get_price_at_time(
                prediction['symbol'],
                prediction['predicted_at'] + timedelta(hours=self.holding_period_hours)
            )
            
            if actual_price is None:
                self.logger.warning("Actual price not found", extra={
                    "symbol": prediction['symbol'],
                    "prediction_id": prediction_id
                })
                return None
            
            # Calculate entry/exit
            entry_price = prediction['current_price']
            exit_price = actual_price
            
            # Determine outcome
            outcome = self._determine_outcome(
                action=prediction['action'],
                entry=entry_price,
                exit=exit_price
            )
            
            # Calculate P&L
            pnl, pnl_pct = self._calculate_pnl(
                action=prediction['action'],
                entry=entry_price,
                exit=exit_price
            )
            
            # Create outcome
            prediction_outcome = PredictionOutcome(
                prediction_id=prediction_id,
                symbol=prediction['symbol'],
                action=prediction['action'],
                confidence=prediction['confidence'],
                entry_price=entry_price,
                entry_time=prediction['predicted_at'],
                exit_price=exit_price,
                exit_time=datetime.utcnow(),
                outcome=outcome,
                pnl=pnl,
                pnl_pct=pnl_pct,
                holding_minutes=self.holding_period_hours * 60
            )
            
            # Persist
            self.repo.insert_outcome(prediction_outcome)
            
            self.metrics.increment("track_success")
            self.metrics_collector.record_trade(outcome.value)
            self.logger.info("Outcome tracked", extra={
                "symbol": prediction['symbol'],
                "outcome": outcome.value,
                "pnl": pnl,
                "pnl_pct": pnl_pct
            })
            
            return prediction_outcome
            
        except Exception as e:
            self.logger.error("Outcome tracking failed", extra={
                "prediction_id": prediction_id,
                "error": str(e)
            })
            self.metrics.increment("track_errors")
            self.metrics_collector.record_error("performance_track_failed")
            return None
    
    def calculate_signal_performance(
        self,
        signal_type: str,
        period_days: int = 30
    ) -> SignalMetrics | None:
        """Calculate performance metrics for a signal type."""
        try:
            self.metrics.increment("signal_metrics_attempts")
            self.metrics_collector.record_data(1, f"signal_metrics_{signal_type}")
            
            # Fetch outcomes
            outcomes = self.repo.get_outcomes_by_signal(signal_type, days=period_days)
            
            if not outcomes:
                self.logger.warning("No outcomes found", extra={"signal_type": signal_type})
                return None
            
            # Calculate counts
            total = len(outcomes)
            wins = sum(1 for o in outcomes if o['outcome'] == 'win')
            losses = sum(1 for o in outcomes if o['outcome'] == 'loss')
            breakeven = sum(1 for o in outcomes if o['outcome'] == 'breakeven')
            
            # Calculate profit metrics
            total_pnl = sum(o['pnl'] for o in outcomes)
            avg_win = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win') / wins if wins > 0 else 0
            avg_loss = sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss') / losses if losses > 0 else 0
            
            # Profit factor
            total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
            total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
            profit_factor = total_wins / total_losses if total_losses > 0 else 0
            
            # Max drawdown
            max_drawdown = self._calculate_max_drawdown(outcomes)
            
            # Confidence metrics
            winner_confidences = [o['confidence'] for o in outcomes if o['outcome'] == 'win']
            loser_confidences = [o['confidence'] for o in outcomes if o['outcome'] == 'loss']
            
            avg_confidence_winners = sum(winner_confidences) / len(winner_confidences) if winner_confidences else 0
            avg_confidence_losers = sum(loser_confidences) / len(loser_confidences) if loser_confidences else 0
            
            # Create metrics
            metrics = SignalMetrics(
                signal_type=signal_type,
                total_signals=total,
                winning_signals=wins,
                losing_signals=losses,
                breakeven_signals=breakeven,
                win_rate=wins / total if total > 0 else 0,
                loss_rate=losses / total if total > 0 else 0,
                total_pnl=total_pnl,
                avg_win=avg_win,
                avg_loss=avg_loss,
                profit_factor=profit_factor,
                max_drawdown=max_drawdown,
                avg_confidence_winners=avg_confidence_winners,
                avg_confidence_losers=avg_confidence_losers
            )
            
            # Persist
            self.repo.insert_signal_metrics(metrics)
            
            self.metrics.increment("signal_metrics_success")
            self.logger.info("Signal metrics calculated", extra={
                "signal_type": signal_type,
                "win_rate": metrics.win_rate,
                "profit_factor": metrics.profit_factor
            })
            
            return metrics
            
        except Exception as e:
            self.logger.error("Signal metrics calculation failed", extra={
                "signal_type": signal_type,
                "error": str(e)
            })
            self.metrics.increment("signal_metrics_errors")
            self.metrics_collector.record_error("performance_signal_metrics_failed")
            return None
    
    def get_overall_metrics(self, period_days: int = 30) -> OverallPerformance | None:
        """Get overall system performance metrics."""
        try:
            self.metrics.increment("overall_metrics_attempts")
            self.metrics_collector.record_data(1, "overall_metrics")
            
            # Fetch all outcomes
            outcomes = self.repo.get_all_outcomes(days=period_days)
            
            if not outcomes:
                return None
            
            # Calculate overall metrics
            total = len(outcomes)
            wins = sum(1 for o in outcomes if o['outcome'] == 'win')
            losses = sum(1 for o in outcomes if o['outcome'] == 'loss')
            breakeven = sum(1 for o in outcomes if o['outcome'] == 'breakeven')
            
            total_pnl = sum(o['pnl'] for o in outcomes)
            avg_pnl = total_pnl / total if total > 0 else 0
            
            # Profit factor
            total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
            total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
            profit_factor = total_wins / total_losses if total_losses > 0 else 0
            
            # Drawdown
            max_drawdown = self._calculate_max_drawdown(outcomes)
            
            # Consecutive losses
            max_consecutive = self._calculate_max_consecutive_losses(outcomes)
            
            # Per-signal metrics
            signal_types = set(o['signal_type'] for o in outcomes)
            signal_metrics = {}
            for signal_type in signal_types:
                metrics = self.calculate_signal_performance(signal_type, period_days)
                if metrics:
                    signal_metrics[signal_type] = metrics
            
            # Create overall performance
            overall = OverallPerformance(
                total_predictions=total,
                total_outcomes=total,
                total_wins=wins,
                total_losses=losses,
                total_breakeven=breakeven,
                win_rate=wins / total if total > 0 else 0,
                loss_rate=losses / total if total > 0 else 0,
                total_pnl=total_pnl,
                avg_pnl_per_trade=avg_pnl,
                profit_factor=profit_factor,
                max_drawdown=max_drawdown,
                max_consecutive_losses=max_consecutive,
                signal_metrics=signal_metrics,
                period_start=datetime.utcnow() - timedelta(days=period_days),
                period_end=datetime.utcnow()
            )
            
            self.metrics.increment("overall_metrics_success")
            return overall
            
        except Exception as e:
            self.logger.error("Overall metrics calculation failed", extra={"error": str(e)})
            self.metrics.increment("overall_metrics_errors")
            self.metrics_collector.record_error("performance_overall_metrics_failed")
            return None
    
    def _determine_outcome(self, action: str, entry: float, exit: float) -> OutcomeType:
        """Determine if trade was win/loss/breakeven."""
        pnl = exit - entry if action == 'BUY' else entry - exit
        
        if pnl > 0:
            return OutcomeType.WIN
        elif pnl < 0:
            return OutcomeType.LOSS
        else:
            return OutcomeType.BREAKEVEN
    
    def _calculate_pnl(self, action: str, entry: float, exit: float) -> tuple[float, float]:
        """Calculate P&L in dollars and percentage."""
        if action == 'BUY':
            pnl = exit - entry
        else:
            pnl = entry - exit
        
        pnl_pct = (pnl / entry) * 100 if entry != 0 else 0
        
        return pnl, pnl_pct
    
    def _calculate_max_drawdown(self, outcomes: list) -> float:
        """Calculate maximum drawdown."""
        if not outcomes:
            return 0
        
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for outcome in outcomes:
            cumulative_pnl += outcome['pnl']
            
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            
            drawdown = peak - cumulative_pnl
            max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
    
    def _calculate_max_consecutive_losses(self, outcomes: list) -> int:
        """Calculate maximum consecutive losses."""
        max_consecutive = 0
        current_consecutive = 0
        
        for outcome in outcomes:
            if outcome['outcome'] == 'loss':
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'track_attempts': self.metrics.get('track_attempts', 0),
            'track_success': self.metrics.get('track_success', 0),
            'track_errors': self.metrics.get('track_errors', 0),
            'signal_metrics_attempts': self.metrics.get('signal_metrics_attempts', 0),
            'signal_metrics_success': self.metrics.get('signal_metrics_success', 0),
            'signal_metrics_errors': self.metrics.get('signal_metrics_errors', 0),
            'overall_metrics_attempts': self.metrics.get('overall_metrics_attempts', 0),
            'overall_metrics_success': self.metrics.get('overall_metrics_success', 0),
            'overall_metrics_errors': self.metrics.get('overall_metrics_errors', 0)
        }
