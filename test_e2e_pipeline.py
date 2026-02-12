"""End-to-end integration tests for prediction pipeline."""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock
from services.prediction_pipeline import PredictionPipeline
from services.base_signal_service import Signal, SignalDirection
from services.market_regime_models import MarketRegime, RegimeType
from services.confidence_engine_models import Prediction, ActionType


@pytest.fixture
def mock_db():
    """Create mock database."""
    db = Mock()
    db.query = Mock(return_value=Mock())
    return db


@pytest.fixture
def pipeline_config():
    """Pipeline configuration."""
    return {
        'noise_filter': {'default_threshold': 0.5},
        'breakout': {'lookback_candles': 100, 'min_touches': 2},
        'momentum': {'rsi_period': 14, 'macd_fast': 12, 'macd_slow': 26},
        'volume': {'lookback_candles': 20, 'spike_threshold': 2.0},
        'market_regime': {'cache_ttl_seconds': 300},
        'confidence_engine': {
            'weights': {'breakout': 0.40, 'momentum': 0.35, 'volume_anomaly': 0.25},
            'buy_threshold': 0.65,
            'sell_threshold': 0.35
        }
    }


@pytest.fixture
def sample_prices():
    """Generate sample price data."""
    prices = []
    base_price = 100.0
    
    for i in range(100):
        prices.append(Mock(
            timestamp=datetime.utcnow() - timedelta(minutes=5*(100-i)),
            open=base_price + i*0.1,
            high=base_price + i*0.15,
            low=base_price + i*0.05,
            close=base_price + i*0.12,
            volume=1000000 + i*10000
        ))
    
    return prices


class TestPredictionPipeline:
    """Test complete prediction pipeline."""
    
    def test_pipeline_initialization(self, mock_db, pipeline_config):
        """Test pipeline initialization."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        assert pipeline.noise_filter is not None
        assert pipeline.breakout is not None
        assert pipeline.momentum is not None
        assert pipeline.volume is not None
        assert pipeline.regime is not None
        assert pipeline.confidence is not None
    
    def test_pipeline_health_check(self, mock_db, pipeline_config):
        """Test pipeline health check."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        health = pipeline.health_check()
        
        assert 'noise_filter' in health
        assert 'breakout' in health
        assert 'momentum' in health
        assert 'volume' in health
        assert 'regime' in health
        assert 'confidence' in health
    
    def test_pipeline_get_metrics(self, mock_db, pipeline_config):
        """Test pipeline metrics collection."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        metrics = pipeline.get_metrics()
        
        assert 'pipeline' in metrics
        assert 'breakout' in metrics
        assert 'momentum' in metrics
        assert 'volume' in metrics
        assert 'regime' in metrics
        assert 'confidence' in metrics
    
    def test_pipeline_with_all_signals(self, mock_db, pipeline_config):
        """Test pipeline with all signals present."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        # Mock services to return signals
        pipeline.breakout.detect = Mock(return_value=Signal(
            symbol='AAPL',
            signal_type='BreakoutService',
            direction=SignalDirection.BUY,
            strength=0.8,
            reason='Test breakout'
        ))
        
        pipeline.momentum.detect = Mock(return_value=Signal(
            symbol='AAPL',
            signal_type='MomentumService',
            direction=SignalDirection.BUY,
            strength=0.7,
            reason='Test momentum'
        ))
        
        pipeline.volume.detect = Mock(return_value=Signal(
            symbol='AAPL',
            signal_type='VolumeAnomalyService',
            direction=SignalDirection.BUY,
            strength=0.6,
            reason='Test volume'
        ))
        
        pipeline.regime.get_regime = Mock(return_value=MarketRegime(
            symbol='AAPL',
            regime=RegimeType.BULLISH,
            trend_strength=1.0,
            volatility_percentile=50.0,
            adx_value=30.0,
            multiplier=1.2,
            timestamp=datetime.utcnow()
        ))
        
        pipeline.confidence.calculate_confidence = Mock(return_value=Prediction(
            symbol='AAPL',
            action=ActionType.BUY,
            confidence=0.78,
            signal_breakdown={
                'breakout': {'strength': 0.8, 'weight': 0.40, 'contribution': 0.32},
                'momentum': {'strength': 0.7, 'weight': 0.35, 'contribution': 0.245},
                'volume': {'strength': 0.6, 'weight': 0.25, 'contribution': 0.15}
            },
            regime=RegimeType.BULLISH.value,
            regime_multiplier=1.2,
            timestamp=datetime.utcnow()
        ))
        
        prediction = pipeline.generate_prediction('AAPL')
        
        assert prediction is not None
        assert prediction.symbol == 'AAPL'
        assert prediction.action == ActionType.BUY.value
        assert prediction.confidence > 0.65
    
    def test_pipeline_with_no_signals(self, mock_db, pipeline_config):
        """Test pipeline when no signals are generated."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        # Mock services to return None
        pipeline.breakout.detect = Mock(return_value=None)
        pipeline.momentum.detect = Mock(return_value=None)
        pipeline.volume.detect = Mock(return_value=None)
        
        prediction = pipeline.generate_prediction('AAPL')
        
        assert prediction is None
    
    def test_pipeline_with_no_regime(self, mock_db, pipeline_config):
        """Test pipeline when regime cannot be determined."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        # Mock services
        pipeline.breakout.detect = Mock(return_value=Signal(
            symbol='AAPL',
            signal_type='BreakoutService',
            direction=SignalDirection.BUY,
            strength=0.8,
            reason='Test'
        ))
        
        pipeline.regime.get_regime = Mock(return_value=None)
        
        prediction = pipeline.generate_prediction('AAPL')
        
        assert prediction is None
    
    def test_pipeline_error_handling(self, mock_db, pipeline_config):
        """Test pipeline error handling."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        # Mock service to raise exception
        pipeline.breakout.detect = Mock(side_effect=Exception("Test error"))
        
        prediction = pipeline.generate_prediction('AAPL')
        
        assert prediction is None


class TestSignalIntegration:
    """Test signal service integration."""
    
    def test_all_signals_together(self, mock_db, pipeline_config):
        """Test all signal services working together."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        # All services should be initialized
        assert pipeline.breakout is not None
        assert pipeline.momentum is not None
        assert pipeline.volume is not None
    
    def test_signal_weighting(self, mock_db, pipeline_config):
        """Test signal weighting in confidence engine."""
        pipeline = PredictionPipeline(mock_db, pipeline_config)
        
        signals = [
            Signal(symbol='AAPL', signal_type='BreakoutService', direction=SignalDirection.BUY, strength=0.8, reason=''),
            Signal(symbol='AAPL', signal_type='MomentumService', direction=SignalDirection.BUY, strength=0.7, reason=''),
            Signal(symbol='AAPL', signal_type='VolumeAnomalyService', direction=SignalDirection.BUY, strength=0.6, reason='')
        ]
        
        regime = MarketRegime(
            symbol='AAPL',
            regime=RegimeType.BULLISH,
            trend_strength=1.0,
            volatility_percentile=50.0,
            adx_value=30.0,
            multiplier=1.2,
            timestamp=datetime.utcnow()
        )
        
        # Mock repository
        pipeline.confidence.repo = Mock()
        pipeline.confidence.repo.save_prediction = Mock()
        pipeline.confidence.repo.health_check = Mock(return_value=True)
        
        prediction = pipeline.confidence.calculate_confidence(signals, regime)
        
        assert prediction is not None
        assert prediction.confidence > 0.0
        assert prediction.action in [ActionType.BUY.value, ActionType.SELL.value, ActionType.HOLD.value]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
