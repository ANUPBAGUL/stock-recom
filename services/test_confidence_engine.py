"""Confidence engine and orchestrator tests."""

import pytest
from datetime import datetime
from unittest.mock import Mock, MagicMock, patch
from services.confidence_engine_service import ConfidenceEngine
from services.confidence_engine_scorers import SignalScorer, EnsembleScorer, DecisionMaker
from services.confidence_engine_models import Prediction, PredictionAction
from orchestrator_pipeline import PredictionPipeline


@pytest.fixture
def mock_db():
    return Mock()


@pytest.fixture
def config():
    return {
        'signal_weights': {
            'breakout': 0.40,
            'momentum': 0.35,
            'volume_anomaly': 0.25
        },
        'min_confidence': 0.30,
        'buy_threshold': 0.60,
        'sell_threshold': 0.60,
        'hold_threshold': 0.40
    }


@pytest.fixture
def engine(mock_db, config):
    return ConfidenceEngine(config, mock_db)


def test_signal_scorer(config):
    """Test signal scoring."""
    scorer = SignalScorer(config)
    
    signals = {
        'breakout': {'strength': 0.8},
        'momentum': {'strength': 0.7},
        'volume_anomaly': {'strength': 0.6}
    }
    
    scores = scorer.score_signals(signals)
    
    assert scores['breakout'] == 0.8
    assert scores['momentum'] == 0.63  # 0.7 * 0.9
    assert scores['volume_anomaly'] == 0.48  # 0.6 * 0.8


def test_ensemble_scorer_buy(config):
    """Test ensemble scoring for BUY."""
    scorer = EnsembleScorer(config)
    
    signal_scores = {
        'breakout': 0.8,
        'momentum': 0.7,
        'volume_anomaly': 0.6
    }
    
    result = scorer.combine(signal_scores)
    
    assert result['direction'] == 'BUY'
    assert 0.6 <= result['confidence'] <= 0.8
    assert result['signal_count'] == 3


def test_ensemble_scorer_sell(config):
    """Test ensemble scoring for SELL."""
    scorer = EnsembleScorer(config)
    
    signal_scores = {
        'breakout': 0.2,
        'momentum': 0.3,
        'volume_anomaly': 0.1
    }
    
    result = scorer.combine(signal_scores)
    
    assert result['direction'] == 'SELL'


def test_ensemble_scorer_hold(config):
    """Test ensemble scoring for HOLD."""
    scorer = EnsembleScorer(config)
    
    signal_scores = {
        'breakout': 0.5,
        'momentum': 0.5,
        'volume_anomaly': 0.5
    }
    
    result = scorer.combine(signal_scores)
    
    assert result['direction'] == 'HOLD'


def test_decision_maker_buy(config):
    """Test decision making for BUY."""
    maker = DecisionMaker(config)
    
    action = maker.decide(
        confidence=0.75,
        direction='BUY',
        regime={'regime': 'bullish'}
    )
    
    assert action == 'BUY'


def test_decision_maker_sell(config):
    """Test decision making for SELL."""
    maker = DecisionMaker(config)
    
    action = maker.decide(
        confidence=0.75,
        direction='SELL',
        regime={'regime': 'bearish'}
    )
    
    assert action == 'SELL'


def test_decision_maker_hold_low_confidence(config):
    """Test decision making for HOLD (low confidence)."""
    maker = DecisionMaker(config)
    
    action = maker.decide(
        confidence=0.35,
        direction='BUY',
        regime={'regime': 'bullish'}
    )
    
    assert action == 'HOLD'


def test_decision_maker_sideways_market(config):
    """Test decision making in sideways market."""
    maker = DecisionMaker(config)
    
    action = maker.decide(
        confidence=0.65,
        direction='BUY',
        regime={'regime': 'sideways'}
    )
    
    assert action == 'HOLD'


def test_confidence_engine_calculate(engine, mock_db):
    """Test confidence calculation."""
    signals = {
        'breakout': {'strength': 0.8, 'direction': 'BUY'},
        'momentum': {'strength': 0.7, 'direction': 'BUY'}
    }
    
    regime = {
        'regime': 'bullish',
        'trend_strength': 0.8,
        'confidence': 0.75
    }
    
    engine.repo.get_latest_signal = Mock(side_effect=lambda s, t: signals.get(t))
    engine.repo.get_latest_regime = Mock(return_value=regime)
    engine.repo.insert_prediction = Mock()
    
    prediction = engine.calculate_confidence('AAPL')
    
    assert prediction is not None
    assert prediction.symbol == 'AAPL'
    assert prediction.action in ['BUY', 'SELL', 'HOLD']
    assert 0 <= prediction.confidence <= 1.0


def test_confidence_engine_no_signals(engine, mock_db):
    """Test confidence calculation with no signals."""
    engine.repo.get_latest_signal = Mock(return_value=None)
    
    prediction = engine.calculate_confidence('AAPL')
    
    assert prediction is None


def test_confidence_engine_no_regime(engine, mock_db):
    """Test confidence calculation with no regime."""
    signals = {
        'breakout': {'strength': 0.8}
    }
    
    engine.repo.get_latest_signal = Mock(side_effect=lambda s, t: signals.get(t))
    engine.repo.get_latest_regime = Mock(return_value=None)
    
    prediction = engine.calculate_confidence('AAPL')
    
    assert prediction is None


def test_regime_multiplier_aligned_buy(engine):
    """Test regime multiplier for aligned BUY."""
    regime = {'regime': 'bullish', 'trend_strength': 0.8}
    
    multiplier = engine._get_regime_multiplier(regime, 'BUY')
    
    assert multiplier > 1.0
    assert multiplier <= 1.5


def test_regime_multiplier_misaligned_sell(engine):
    """Test regime multiplier for misaligned SELL."""
    regime = {'regime': 'bullish', 'trend_strength': 0.8}
    
    multiplier = engine._get_regime_multiplier(regime, 'SELL')
    
    assert multiplier < 1.0
    assert multiplier >= 0.5


def test_regime_multiplier_sideways(engine):
    """Test regime multiplier in sideways market."""
    regime = {'regime': 'sideways', 'trend_strength': 0.2}
    
    multiplier = engine._get_regime_multiplier(regime, 'BUY')
    
    assert multiplier == 0.8


def test_health_check(engine, mock_db):
    """Test health check."""
    engine.repo.health_check = Mock(return_value=True)
    
    assert engine.health_check() is True


def test_get_metrics(engine):
    """Test metrics collection."""
    engine.metrics.get = Mock(side_effect=lambda k, d: d)
    
    metrics = engine.get_metrics()
    
    assert 'calculate_attempts' in metrics
    assert 'prediction_generated' in metrics
    assert 'calculation_errors' in metrics


def test_prediction_pipeline_generate(mock_db):
    """Test prediction pipeline."""
    config = {
        'noise_filter': {},
        'breakout': {},
        'momentum': {},
        'volume_anomaly': {},
        'market_regime': {},
        'confidence_engine': {},
        'risk_management': {},
        'parallel_workers': 4
    }
    
    pipeline = PredictionPipeline(mock_db, config)
    
    # Mock all services
    pipeline.noise_filter.filter_moves = Mock(return_value=[])
    pipeline.breakout.detect = Mock(return_value={'strength': 0.8})
    pipeline.momentum.detect = Mock(return_value={'strength': 0.7})
    pipeline.volume.detect = Mock(return_value={'strength': 0.6})
    pipeline.market_regime.get_current_regime = Mock(return_value={'regime': 'bullish'})
    pipeline.confidence.calculate_confidence = Mock(return_value=Mock(
        symbol='AAPL',
        action='BUY',
        confidence=0.75
    ))
    pipeline.risk.validate_prediction = Mock(return_value={'is_valid': True})
    
    result = pipeline.generate_prediction('AAPL')
    
    assert result is not None
    assert result['status'] == 'success'


def test_prediction_pipeline_health(mock_db):
    """Test pipeline health check."""
    config = {
        'noise_filter': {},
        'breakout': {},
        'momentum': {},
        'volume_anomaly': {},
        'market_regime': {},
        'confidence_engine': {},
        'risk_management': {},
        'parallel_workers': 4
    }
    
    pipeline = PredictionPipeline(mock_db, config)
    
    # Mock all services
    pipeline.noise_filter.health_check = Mock(return_value=True)
    pipeline.breakout.health_check = Mock(return_value=True)
    pipeline.momentum.health_check = Mock(return_value=True)
    pipeline.volume.health_check = Mock(return_value=True)
    pipeline.market_regime.health_check = Mock(return_value=True)
    pipeline.confidence.health_check = Mock(return_value=True)
    pipeline.risk.health_check = Mock(return_value=True)
    
    health = pipeline.get_health_status()
    
    assert all(health.values())
