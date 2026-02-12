"""Learning engine tests."""

import pytest
from services.learning_engine_models import SignalWeights, WeightUpdate, WeightRollback
from services.learning_engine_service import BayesianOptimizer, L2Regularizer, DriftDetector


class TestBayesianOptimizer:
    """Test Bayesian weight optimization."""
    
    @pytest.fixture
    def optimizer(self):
        config = {'optimization': {'learning_rate': 0.1}}
        return BayesianOptimizer(config)
    
    @pytest.fixture
    def current_weights(self):
        return SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
    
    def test_bayesian_update_good_performance(self, optimizer, current_weights):
        """Test Bayesian update with good performance."""
        performance = {
            'breakout': {'win_rate': 0.7},      # Good
            'momentum': {'win_rate': 0.5},      # Average
            'volume_anomaly': {'win_rate': 0.3} # Poor
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Breakout should increase, volume should decrease
        assert new_weights.breakout_weight > current_weights.breakout_weight
        assert new_weights.volume_weight < current_weights.volume_weight
        assert abs(new_weights.total_weight - 1.0) < 0.01
    
    def test_bayesian_update_poor_performance(self, optimizer, current_weights):
        """Test Bayesian update with poor performance."""
        performance = {
            'breakout': {'win_rate': 0.3},      # Poor
            'momentum': {'win_rate': 0.5},      # Average
            'volume_anomaly': {'win_rate': 0.7} # Good
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Breakout should decrease, volume should increase
        assert new_weights.breakout_weight < current_weights.breakout_weight
        assert new_weights.volume_weight > current_weights.volume_weight
        assert abs(new_weights.total_weight - 1.0) < 0.01
    
    def test_bayesian_update_equal_performance(self, optimizer, current_weights):
        """Test Bayesian update with equal performance."""
        performance = {
            'breakout': {'win_rate': 0.5},
            'momentum': {'win_rate': 0.5},
            'volume_anomaly': {'win_rate': 0.5}
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Weights should remain similar
        assert abs(new_weights.breakout_weight - current_weights.breakout_weight) < 0.05
        assert abs(new_weights.total_weight - 1.0) < 0.01


class TestL2Regularizer:
    """Test L2 regularization."""
    
    @pytest.fixture
    def regularizer(self):
        config = {'regularization': {'lambda': 0.01}}
        return L2Regularizer(config)
    
    def test_regularization_pulls_toward_equal(self, regularizer):
        """Test regularization pulls toward equal weights."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.8,
            momentum_weight=0.15,
            volume_weight=0.05
        )
        
        regularized = regularizer.apply(weights)
        
        # Should pull toward equal weights (0.333 each)
        assert regularized.breakout_weight < weights.breakout_weight
        assert regularized.volume_weight > weights.volume_weight
        assert abs(regularized.total_weight - 1.0) < 0.01
    
    def test_regularization_equal_weights(self, regularizer):
        """Test regularization with equal weights."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.333,
            momentum_weight=0.333,
            volume_weight=0.334
        )
        
        regularized = regularizer.apply(weights)
        
        # Should remain similar
        assert abs(regularized.breakout_weight - weights.breakout_weight) < 0.01
        assert abs(regularized.total_weight - 1.0) < 0.01
    
    def test_regularization_prevents_extreme_weights(self, regularizer):
        """Test regularization prevents extreme weights."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.95,
            momentum_weight=0.03,
            volume_weight=0.02
        )
        
        regularized = regularizer.apply(weights)
        
        # No weight should be extreme
        assert regularized.breakout_weight < 0.95
        assert regularized.volume_weight > 0.02
        assert abs(regularized.total_weight - 1.0) < 0.01


class TestDriftDetector:
    """Test weight drift detection."""
    
    @pytest.fixture
    def detector(self):
        config = {'drift_detection': {'max_drift_pct': 20}}
        return DriftDetector(config)
    
    def test_drift_detection_large_change(self, detector):
        """Test drift detection with large change."""
        old_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        new_weights = SignalWeights(
            version=2,
            breakout_weight=0.6,  # 50% increase
            momentum_weight=0.25,
            volume_weight=0.15
        )
        
        result = detector.detect(old_weights, new_weights)
        
        assert result['is_drifting'] == True
        assert result['magnitude'] > 20
    
    def test_drift_detection_small_change(self, detector):
        """Test drift detection with small change."""
        old_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        new_weights = SignalWeights(
            version=2,
            breakout_weight=0.42,  # 5% increase
            momentum_weight=0.34,
            volume_weight=0.24
        )
        
        result = detector.detect(old_weights, new_weights)
        
        assert result['is_drifting'] == False
        assert result['magnitude'] < 20
    
    def test_drift_detection_no_change(self, detector):
        """Test drift detection with no change."""
        old_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        new_weights = SignalWeights(
            version=2,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        result = detector.detect(old_weights, new_weights)
        
        assert result['is_drifting'] == False
        assert result['magnitude'] == 0


class TestWeightValidation:
    """Test weight validation."""
    
    def test_weights_sum_to_one(self):
        """Test weights sum to 1.0."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        assert abs(weights.total_weight - 1.0) < 0.01
    
    def test_weights_positive(self):
        """Test all weights are positive."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        assert weights.breakout_weight > 0
        assert weights.momentum_weight > 0
        assert weights.volume_weight > 0
    
    def test_weights_in_range(self):
        """Test weights in valid range."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        assert 0 <= weights.breakout_weight <= 1.0
        assert 0 <= weights.momentum_weight <= 1.0
        assert 0 <= weights.volume_weight <= 1.0


class TestWeightModels:
    """Test weight models."""
    
    def test_signal_weights_creation(self):
        """Test SignalWeights model creation."""
        weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        assert weights.version == 1
        assert weights.is_active == True
        assert weights.total_weight == pytest.approx(1.0, 0.01)
    
    def test_weight_update_creation(self):
        """Test WeightUpdate model creation."""
        update = WeightUpdate(
            from_version=1,
            to_version=2,
            breakout_change=0.05,
            momentum_change=-0.02,
            volume_change=-0.03,
            reason="Performance improvement",
            performance_before=0.55,
            performance_after=0.60
        )
        
        assert update.from_version == 1
        assert update.to_version == 2
        assert update.performance_after > update.performance_before
    
    def test_weight_rollback_creation(self):
        """Test WeightRollback model creation."""
        rollback = WeightRollback(
            from_version=2,
            to_version=1,
            reason="Performance degradation"
        )
        
        assert rollback.from_version == 2
        assert rollback.to_version == 1


class TestEdgeCases:
    """Test edge cases."""
    
    def test_zero_performance(self):
        """Test with zero performance."""
        optimizer = BayesianOptimizer({'optimization': {'learning_rate': 0.1}})
        
        current_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        performance = {
            'breakout': {'win_rate': 0.0},
            'momentum': {'win_rate': 0.0},
            'volume_anomaly': {'win_rate': 0.0}
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Should still produce valid weights
        assert abs(new_weights.total_weight - 1.0) < 0.01
    
    def test_perfect_performance(self):
        """Test with perfect performance."""
        optimizer = BayesianOptimizer({'optimization': {'learning_rate': 0.1}})
        
        current_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        performance = {
            'breakout': {'win_rate': 1.0},
            'momentum': {'win_rate': 1.0},
            'volume_anomaly': {'win_rate': 1.0}
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Should still produce valid weights
        assert abs(new_weights.total_weight - 1.0) < 0.01
    
    def test_missing_performance_data(self):
        """Test with missing performance data."""
        optimizer = BayesianOptimizer({'optimization': {'learning_rate': 0.1}})
        
        current_weights = SignalWeights(
            version=1,
            breakout_weight=0.4,
            momentum_weight=0.35,
            volume_weight=0.25
        )
        
        performance = {
            'breakout': {'win_rate': 0.6}
            # Missing momentum and volume
        }
        
        new_weights = optimizer.update(current_weights, performance)
        
        # Should handle missing data gracefully
        assert abs(new_weights.total_weight - 1.0) < 0.01


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
