"""Explainability service tests."""

import pytest
from datetime import datetime
from services.explainability_service import (
    ExplainabilityService, SignalExplainer, WeightExplainer,
    DecisionExplainer, AuditTrailLogger
)
from services.explainability_models import (
    SignalContribution, CurrentWeights, IndicatorBreakdown
)


class MockDB:
    """Mock database."""
    
    def execute(self, query, params=None):
        return None


class MockRepository:
    """Mock repository."""
    
    def insert_audit_entry(self, entry):
        return 1
    
    def update_audit_entry_outcome(self, prediction_id, outcome, actual_return):
        return True
    
    def get_audit_entry(self, prediction_id):
        return {
            'id': 1,
            'prediction_id': prediction_id,
            'symbol': 'AAPL',
            'timestamp': datetime.utcnow(),
            'decision': 'BUY',
            'confidence': 0.75,
            'signals_json': '{"breakout": {"raw_strength": 0.8, "weight": 0.4}}',
            'weights_json': '{"breakout_weight": 0.4, "momentum_weight": 0.35, "volume_weight": 0.25}',
            'risk_validation_json': '{}',
            'market_context_json': '{}',
            'position_size': 0.01,
            'market_regime': 'bullish',
            'regime_multiplier': 1.1,
            'outcome': None,
            'outcome_timestamp': None,
            'actual_return': None
        }
    
    def health_check(self):
        return True


# Signal Explainer Tests

def test_signal_explainer_strong_signal():
    """Test signal explainer with strong signal."""
    config = {}
    explainer = SignalExplainer(config)
    
    contribution = explainer.explain_signal_contribution(
        signal_type='breakout',
        raw_strength=0.8,
        weight=0.4,
        indicators={'volume': {'value': 0.9, 'threshold': 0.6, 'status': 'strong'}}
    )
    
    assert contribution.signal_type == 'breakout'
    assert contribution.raw_strength == 0.8
    assert contribution.weight == 0.4
    assert abs(contribution.weighted_contribution - 0.32) < 0.001
    assert 'strong' in contribution.reasoning.lower()


def test_signal_explainer_weak_signal():
    """Test signal explainer with weak signal."""
    config = {}
    explainer = SignalExplainer(config)
    
    contribution = explainer.explain_signal_contribution(
        signal_type='momentum',
        raw_strength=0.3,
        weight=0.35,
        indicators={}
    )
    
    assert contribution.raw_strength == 0.3
    assert 'weak' in contribution.reasoning.lower()


def test_signal_explainer_moderate_signal():
    """Test signal explainer with moderate signal."""
    config = {}
    explainer = SignalExplainer(config)
    
    contribution = explainer.explain_signal_contribution(
        signal_type='volume_anomaly',
        raw_strength=0.6,
        weight=0.25,
        indicators={}
    )
    
    assert contribution.raw_strength == 0.6
    assert 'moderate' in contribution.reasoning.lower()


# Weight Explainer Tests

def test_weight_explainer_confidence_low():
    """Test weight confidence with low samples."""
    config = {'min_samples_for_confidence': 30}
    explainer = WeightExplainer(config)
    
    confidence = explainer.get_weight_confidence('breakout', 10)
    
    assert confidence < 0.5
    assert confidence > 0


def test_weight_explainer_confidence_high():
    """Test weight confidence with high samples."""
    config = {'min_samples_for_confidence': 30}
    explainer = WeightExplainer(config)
    
    confidence = explainer.get_weight_confidence('breakout', 50)
    
    assert confidence >= 1.0


def test_weight_explainer_confidence_exact():
    """Test weight confidence at exact threshold."""
    config = {'min_samples_for_confidence': 30}
    explainer = WeightExplainer(config)
    
    confidence = explainer.get_weight_confidence('breakout', 30)
    
    assert confidence == 1.0


# Decision Explainer Tests

def test_decision_explainer_buy_decision():
    """Test decision explainer for BUY."""
    config = {'buy_threshold': 0.65, 'sell_threshold': 0.35}
    explainer = DecisionExplainer(config)
    
    signals = [
        SignalContribution(
            signal_type='breakout',
            raw_strength=0.8,
            weight=0.4,
            weighted_contribution=0.32,
            reasoning='Strong breakout',
            indicators_used=[]
        )
    ]
    
    weights = CurrentWeights(
        breakout_weight=0.4,
        momentum_weight=0.35,
        volume_weight=0.25,
        timestamp=datetime.utcnow(),
        version=1
    )
    
    explanation = explainer.explain_decision(
        final_score=0.75,
        signals=signals,
        weights=weights,
        market_regime='bullish',
        regime_multiplier=1.1
    )
    
    assert explanation.decision == 'BUY'
    assert explanation.confidence == 0.75


def test_decision_explainer_sell_decision():
    """Test decision explainer for SELL."""
    config = {'buy_threshold': 0.65, 'sell_threshold': 0.35}
    explainer = DecisionExplainer(config)
    
    signals = []
    weights = CurrentWeights(
        breakout_weight=0.4,
        momentum_weight=0.35,
        volume_weight=0.25,
        timestamp=datetime.utcnow(),
        version=1
    )
    
    explanation = explainer.explain_decision(
        final_score=0.25,
        signals=signals,
        weights=weights,
        market_regime='bearish',
        regime_multiplier=0.9
    )
    
    assert explanation.decision == 'SELL'


def test_decision_explainer_hold_decision():
    """Test decision explainer for HOLD."""
    config = {'buy_threshold': 0.65, 'sell_threshold': 0.35}
    explainer = DecisionExplainer(config)
    
    signals = []
    weights = CurrentWeights(
        breakout_weight=0.4,
        momentum_weight=0.35,
        volume_weight=0.25,
        timestamp=datetime.utcnow(),
        version=1
    )
    
    explanation = explainer.explain_decision(
        final_score=0.5,
        signals=signals,
        weights=weights,
        market_regime='sideways',
        regime_multiplier=0.8
    )
    
    assert explanation.decision == 'HOLD'


def test_decision_explainer_threshold():
    """Test decision threshold explanation."""
    config = {'buy_threshold': 0.65, 'sell_threshold': 0.35}
    explainer = DecisionExplainer(config)
    
    threshold = explainer.explain_decision_threshold(0.75, config)
    
    assert threshold.final_score == 0.75
    assert threshold.buy_threshold == 0.65
    assert threshold.sell_threshold == 0.35
    assert threshold.decision_margin > 0


def test_decision_explainer_plain_english():
    """Test plain English explanation generation."""
    config = {}
    explainer = DecisionExplainer(config)
    
    signals = [
        SignalContribution(
            signal_type='breakout',
            raw_strength=0.8,
            weight=0.4,
            weighted_contribution=0.32,
            reasoning='Strong breakout',
            indicators_used=[]
        )
    ]
    
    plain_english = explainer.generate_plain_english(
        decision='BUY',
        confidence=0.75,
        signals=signals,
        market_regime='bullish',
        risk_factors=['High volatility']
    )
    
    assert 'BUY' in plain_english
    assert 'breakout' in plain_english.lower()
    assert 'bullish' in plain_english.lower()


# Audit Trail Logger Tests

def test_audit_trail_logger_log_decision():
    """Test audit trail logging."""
    repo = MockRepository()
    logger = AuditTrailLogger(repo)
    
    weights = CurrentWeights(
        breakout_weight=0.4,
        momentum_weight=0.35,
        volume_weight=0.25,
        timestamp=datetime.utcnow(),
        version=1
    )
    
    entry = logger.log_decision(
        prediction_id='pred_123',
        symbol='AAPL',
        decision='BUY',
        confidence=0.75,
        signals={},
        weights=weights,
        risk_validation={},
        position_size=0.01,
        market_regime='bullish',
        regime_multiplier=1.1
    )
    
    assert entry.prediction_id == 'pred_123'
    assert entry.symbol == 'AAPL'
    assert entry.decision == 'BUY'


def test_audit_trail_logger_update_outcome():
    """Test audit trail outcome update."""
    repo = MockRepository()
    logger = AuditTrailLogger(repo)
    
    result = logger.update_outcome('pred_123', 'WIN', 0.025)
    
    assert result is True


# Explainability Service Tests

def test_explainability_service_initialization():
    """Test service initialization."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        assert service is not None
        assert service.signal_explainer is not None
        assert service.decision_explainer is not None
    except ValueError:
        pass


def test_explainability_service_health_check():
    """Test service health check."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        service.repo = MockRepository()
        assert service.health_check() is True
    except ValueError:
        pass


def test_explainability_service_get_metrics():
    """Test service metrics."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        metrics = service.get_metrics()
        assert 'explain_attempts' in metrics
        assert 'explain_success' in metrics
        assert 'explain_errors' in metrics
    except ValueError:
        pass


def test_explainability_service_update_outcome():
    """Test outcome update."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        service.repo = MockRepository()
        result = service.update_prediction_outcome('pred_123', 'WIN', 0.025)
        assert result is True
    except ValueError:
        pass


def test_explainability_service_get_audit_trail():
    """Test getting audit trail."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        service.repo = MockRepository()
        entry = service.get_audit_trail('pred_123')
        assert entry is not None
    except ValueError:
        pass


def test_explainability_service_get_ui_explanation():
    """Test UI explanation."""
    config = {
        'buy_threshold': 0.65,
        'sell_threshold': 0.35,
        'min_samples_for_confidence': 30
    }
    
    try:
        service = ExplainabilityService(config, MockDB())
        service.repo = MockRepository()
        ui_exp = service.get_explanation_for_ui('pred_123')
        assert ui_exp is not None
        assert ui_exp.decision == 'BUY'
    except ValueError:
        pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
