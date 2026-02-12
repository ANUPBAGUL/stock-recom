"""Learning engine service."""

from datetime import datetime, timedelta
from common.base_service import BaseService
from services.system_metrics_collector import get_metrics_collector
from services.learning_engine_models import SignalWeights, WeightUpdate, WeightRollback
from services.learning_engine_repository import WeightRepository


class BayesianOptimizer:
    """Updates weights using Bayesian approach."""
    
    def __init__(self, config: dict):
        self.learning_rate = config.get('optimization', {}).get('learning_rate', 0.1)
    
    def update(self, current_weights: SignalWeights, performance: dict) -> SignalWeights:
        """Update weights using Bayesian approach."""
        new_weights = {}
        
        signal_map = {
            'breakout': 'breakout_weight',
            'momentum': 'momentum_weight',
            'volume_anomaly': 'volume_weight'
        }
        
        for signal_type, weight_key in signal_map.items():
            old_weight = getattr(current_weights, weight_key)
            perf = performance.get(signal_type, {})
            
            # Calculate performance delta (-1 to +1)
            win_rate = perf.get('win_rate', 0.5)
            performance_delta = (win_rate - 0.5) * 2
            
            # Update weight
            new_weight = old_weight * (1 + self.learning_rate * performance_delta)
            new_weights[weight_key] = max(0, new_weight)
        
        # Normalize to sum to 1.0
        total = sum(new_weights.values())
        if total > 0:
            new_weights = {k: v / total for k, v in new_weights.items()}
        
        return SignalWeights(
            version=current_weights.version + 1,
            breakout_weight=new_weights['breakout_weight'],
            momentum_weight=new_weights['momentum_weight'],
            volume_weight=new_weights['volume_weight']
        )


class L2Regularizer:
    """Applies L2 regularization to prevent overfitting."""
    
    def __init__(self, config: dict):
        self.lambda_param = config.get('regularization', {}).get('lambda', 0.01)
        self.default_weight = 1.0 / 3
    
    def apply(self, weights: SignalWeights) -> SignalWeights:
        """Apply L2 regularization."""
        regularized = {}
        
        signal_map = {
            'breakout': 'breakout_weight',
            'momentum': 'momentum_weight',
            'volume_anomaly': 'volume_weight'
        }
        
        for signal_type, weight_key in signal_map.items():
            weight = getattr(weights, weight_key)
            
            # Apply regularization
            regularized_weight = weight - self.lambda_param * (weight - self.default_weight)
            regularized[weight_key] = max(0, regularized_weight)
        
        # Normalize to sum to 1.0
        total = sum(regularized.values())
        if total > 0:
            regularized = {k: v / total for k, v in regularized.items()}
        
        return SignalWeights(
            version=weights.version,
            breakout_weight=regularized['breakout_weight'],
            momentum_weight=regularized['momentum_weight'],
            volume_weight=regularized['volume_weight']
        )


class DriftDetector:
    """Detects weight drift (sudden large changes)."""
    
    def __init__(self, config: dict):
        self.max_drift_pct = config.get('drift_detection', {}).get('max_drift_pct', 20)
    
    def detect(self, old_weights: SignalWeights, new_weights: SignalWeights) -> dict:
        """Detect weight drift."""
        max_change = 0
        drifting_signal = None
        
        signal_map = {
            'breakout': 'breakout_weight',
            'momentum': 'momentum_weight',
            'volume_anomaly': 'volume_weight'
        }
        
        for signal_type, weight_key in signal_map.items():
            old = getattr(old_weights, weight_key)
            new = getattr(new_weights, weight_key)
            
            # Calculate percentage change
            if old > 0:
                pct_change = abs((new - old) / old) * 100
            else:
                pct_change = 0
            
            if pct_change > max_change:
                max_change = pct_change
                drifting_signal = signal_type
        
        is_drifting = max_change > self.max_drift_pct
        
        return {
            'is_drifting': is_drifting,
            'magnitude': max_change,
            'signal': drifting_signal,
            'reason': f'{drifting_signal} weight changed {max_change:.1f}%' if drifting_signal else 'No drift'
        }


class LearningEngine(BaseService):
    """Auto-adjusts signal weights based on performance."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = WeightRepository(db)
        
        self.bayesian = BayesianOptimizer(config)
        self.regularizer = L2Regularizer(config)
        self.drift_detector = DriftDetector(config)
        self.metrics_collector = get_metrics_collector()
        
        self.min_trades = config.get('optimization', {}).get('min_trades_for_update', 20)
        self.win_rate_threshold = config.get('rollback', {}).get('win_rate_threshold', 0.05)
    
    def optimize_weights(self) -> SignalWeights | None:
        """Optimize signal weights based on performance."""
        try:
            self.metrics.increment("optimize_attempts")
            self.metrics_collector.record_learning_adjustment("optimize_attempt")
            
            # Fetch current weights
            current_weights = self.repo.get_current_weights()
            if not current_weights:
                self.logger.warning("No current weights found")
                return None
            
            # Fetch performance metrics
            performance = self._fetch_performance_metrics()
            if not performance:
                self.logger.warning("No performance metrics found")
                return None
            
            # Check minimum trades
            total_trades = sum(p.get('total_signals', 0) for p in performance.values())
            if total_trades < self.min_trades:
                self.logger.info("Insufficient trades for update", extra={"trades": total_trades})
                return None
            
            # Bayesian update
            new_weights = self.bayesian.update(current_weights, performance)
            
            # L2 regularization
            new_weights = self.regularizer.apply(new_weights)
            
            # Drift detection
            drift = self.drift_detector.detect(current_weights, new_weights)
            
            if drift['is_drifting']:
                self.logger.warning("Weight drift detected", extra={
                    "drift_magnitude": drift['magnitude'],
                    "reason": drift['reason']
                })
                self.metrics.increment("drift_detected")
                self.metrics_collector.record_error("learning_drift_detected")
            
            # Validate weights
            if not self._validate_weights(new_weights):
                self.logger.error("Weight validation failed")
                self.metrics_collector.record_error("learning_validation_failed")
                return None
            
            # Persist new weights
            new_version = current_weights.version + 1
            new_weights.version = new_version
            self.repo.insert_weights(new_weights)
            
            # Log update
            self._log_weight_update(
                from_version=current_weights.version,
                to_version=new_version,
                old_weights=current_weights,
                new_weights=new_weights,
                performance=performance
            )
            
            # Check if rollback needed
            if self._should_rollback(performance):
                self.logger.warning("Rollback triggered")
                self.rollback_weights(current_weights.version)
                self.metrics.increment("rollback_triggered")
                self.metrics_collector.record_learning_adjustment("rollback_triggered")
                return current_weights
            
            self.metrics.increment("optimize_success")
            self.metrics_collector.record_learning_adjustment("optimize_success")
            self.logger.info("Weights optimized", extra={
                "version": new_version,
                "breakout": f"{new_weights.breakout_weight:.3f}",
                "momentum": f"{new_weights.momentum_weight:.3f}",
                "volume": f"{new_weights.volume_weight:.3f}"
            })
            
            return new_weights
            
        except Exception as e:
            self.logger.error("Weight optimization failed", extra={"error": str(e)})
            self.metrics.increment("optimize_errors")
            self.metrics_collector.record_error("learning_optimize_failed")
            return None
    
    def get_current_weights(self) -> SignalWeights | None:
        """Get current active weights."""
        return self.repo.get_current_weights()
    
    def rollback_weights(self, target_version: int) -> bool:
        """Rollback weights to previous version."""
        try:
            current = self.repo.get_current_weights()
            target = self.repo.get_weights_by_version(target_version)
            
            if not target:
                self.logger.error("Target version not found", extra={"version": target_version})
                return False
            
            # Deactivate current
            current.is_active = False
            self.repo.update_weights(current)
            
            # Activate target
            target.is_active = True
            self.repo.update_weights(target)
            
            # Log rollback
            self.repo.insert_rollback(WeightRollback(
                from_version=current.version,
                to_version=target_version,
                reason="Performance degradation detected"
            ))
            
            self.metrics.increment("rollback_success")
            self.metrics_collector.record_learning_adjustment("rollback_success")
            self.logger.info("Weights rolled back", extra={
                "from_version": current.version,
                "to_version": target_version
            })
            
            return True
            
        except Exception as e:
            self.logger.error("Rollback failed", extra={"error": str(e)})
            self.metrics.increment("rollback_errors")
            self.metrics_collector.record_error("learning_rollback_failed")
            return False
    
    def _fetch_performance_metrics(self) -> dict | None:
        """Fetch performance metrics for each signal."""
        try:
            metrics = {}
            
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                perf = self.repo.get_signal_performance(signal_type)
                if perf:
                    metrics[signal_type] = perf
                else:
                    metrics[signal_type] = {'win_rate': 0.5, 'total_signals': 0}
            
            return metrics if metrics else None
            
        except Exception as e:
            self.logger.error("Failed to fetch metrics", extra={"error": str(e)})
            return None
    
    def _validate_weights(self, weights: SignalWeights) -> bool:
        """Validate weights."""
        # Check sum is 1.0
        total = weights.total_weight
        if abs(total - 1.0) > 0.01:
            self.logger.error("Weights don't sum to 1.0", extra={"total": total})
            return False
        
        # Check all weights are positive
        if any(w < 0 for w in [
            weights.breakout_weight,
            weights.momentum_weight,
            weights.volume_weight
        ]):
            self.logger.error("Negative weights detected")
            return False
        
        return True
    
    def _should_rollback(self, performance: dict) -> bool:
        """Check if rollback is needed."""
        prev_performance = self.repo.get_previous_performance()
        
        if not prev_performance:
            return False
        
        # Calculate current win rate
        current_win_rate = sum(p.get('win_rate', 0) for p in performance.values()) / len(performance)
        prev_win_rate = prev_performance.get('win_rate', 0)
        
        # Rollback if win rate dropped > threshold
        if current_win_rate < prev_win_rate - self.win_rate_threshold:
            return True
        
        return False
    
    def _log_weight_update(
        self,
        from_version: int,
        to_version: int,
        old_weights: SignalWeights,
        new_weights: SignalWeights,
        performance: dict
    ):
        """Log weight update."""
        current_win_rate = sum(p.get('win_rate', 0) for p in performance.values()) / len(performance)
        prev_perf = self.repo.get_previous_performance()
        prev_win_rate = prev_perf.get('win_rate', 0) if prev_perf else 0
        
        self.repo.insert_weight_update(WeightUpdate(
            from_version=from_version,
            to_version=to_version,
            breakout_change=new_weights.breakout_weight - old_weights.breakout_weight,
            momentum_change=new_weights.momentum_weight - old_weights.momentum_weight,
            volume_change=new_weights.volume_weight - old_weights.volume_weight,
            reason="Bayesian optimization with L2 regularization",
            performance_before=prev_win_rate,
            performance_after=current_win_rate
        ))
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            weights = self.repo.get_current_weights()
            return weights is not None
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'optimize_attempts': self.metrics.get('optimize_attempts', 0),
            'optimize_success': self.metrics.get('optimize_success', 0),
            'optimize_errors': self.metrics.get('optimize_errors', 0),
            'drift_detected': self.metrics.get('drift_detected', 0),
            'rollback_triggered': self.metrics.get('rollback_triggered', 0),
            'rollback_success': self.metrics.get('rollback_success', 0),
            'rollback_errors': self.metrics.get('rollback_errors', 0)
        }
