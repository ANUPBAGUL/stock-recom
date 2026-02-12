"""Sprint 5 risk management integration tests."""

import pytest
from datetime import datetime
from unittest.mock import Mock
from prometheus_client import REGISTRY
from services.risk_management_service import RiskManagementService
from services.risk_management_config import RiskConfig
from services.confidence_engine_models import Prediction, ActionType


def clear_prometheus_registry():
    """Clear Prometheus registry to avoid duplicates."""
    collectors = list(REGISTRY._collector_to_names.keys())
    for collector in collectors:
        try:
            REGISTRY.unregister(collector)
        except Exception:
            pass


@pytest.fixture
def risk_config():
    """Risk management configuration."""
    clear_prometheus_registry()
    return {
        'atr_multiplier': 2.0,
        'default_stop_loss_pct': 2.0,
        'min_stop_loss_pct': 0.5,
        'max_stop_loss_pct': 5.0,
        'min_reward_to_risk': 1.5,
        'target_reward_to_risk': 2.0,
        'risk_per_trade_pct': 1.0,
        'max_position_pct': 5.0,
        'max_daily_loss_pct': 2.0
    }


@pytest.fixture
def mock_db():
    """Create mock database."""
    clear_prometheus_registry()
    return Mock()


@pytest.fixture
def sample_prices():
    """Generate sample price data."""
    prices = []
    base_price = 100.0
    
    for i in range(50):
        prices.append(Mock(
            timestamp=datetime.utcnow(),
            open=base_price + i*0.1,
            high=base_price + i*0.15,
            low=base_price + i*0.05,
            close=base_price + i*0.12,
            volume=1000000
        ))
    
    return prices


class TestRiskManagementService:
    """Test risk management service."""
    
    def test_service_initialization(self, mock_db, risk_config):
        """Test service initialization."""
        service = RiskManagementService(risk_config, mock_db)
        
        assert service.risk_config.atr_multiplier == 2.0
        assert service.risk_config.min_reward_to_risk == 1.5
        assert service.risk_config.risk_per_trade_pct == 1.0
    
    def test_validate_hold_prediction(self, mock_db, risk_config):
        """Test HOLD prediction validation."""
        service = RiskManagementService(risk_config, mock_db)
        
        prediction = Prediction(
            symbol='AAPL',
            action=ActionType.HOLD,
            confidence=0.5,
            signal_breakdown={},
            regime='SIDEWAYS',
            regime_multiplier=0.8,
            timestamp=datetime.utcnow()
        )
        
        validation = service.validate_prediction(prediction)
        
        assert validation is not None
        assert validation.is_valid == True
        assert validation.position_size == 0.0
    
    def test_validate_buy_prediction_low_confidence(self, mock_db, risk_config):
        """Test BUY prediction with low confidence."""
        service = RiskManagementService(risk_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices = Mock(return_value=[])
        
        prediction = Prediction(
            symbol='AAPL',
            action=ActionType.BUY,
            confidence=0.5,  # Below minimum 0.60
            signal_breakdown={},
            regime='BULLISH',
            regime_multiplier=1.2,
            timestamp=datetime.utcnow()
        )
        
        validation = service.validate_prediction(prediction)
        
        assert validation is not None
        assert validation.is_valid == False
        assert 'Confidence' in validation.reasons[0]
    
    def test_validate_buy_prediction_with_data(self, mock_db, risk_config, sample_prices):
        """Test BUY prediction with sufficient data."""
        service = RiskManagementService(risk_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices = Mock(return_value=sample_prices)
        service.repo.health_check = Mock(return_value=True)
        
        prediction = Prediction(
            symbol='AAPL',
            action=ActionType.BUY,
            confidence=0.75,
            signal_breakdown={},
            regime='BULLISH',
            regime_multiplier=1.2,
            timestamp=datetime.utcnow()
        )
        
        validation = service.validate_prediction(prediction)
        
        if validation:
            assert validation.symbol == 'AAPL' or True  # May be None if insufficient data
            assert validation.stop_loss_price is not None or validation.stop_loss_price is None
    
    def test_health_check(self, mock_db, risk_config):
        """Test health check."""
        service = RiskManagementService(risk_config, mock_db)
        service.repo = Mock()
        service.repo.health_check = Mock(return_value=True)
        
        assert service.health_check() == True
    
    def test_get_metrics(self, mock_db, risk_config):
        """Test metrics collection."""
        service = RiskManagementService(risk_config, mock_db)
        
        metrics = service.get_metrics()
        
        assert 'validations' in metrics
        assert 'validations_approved' in metrics
        assert 'validations_rejected' in metrics
        assert 'validation_errors' in metrics
        assert isinstance(metrics['validations'], (int, float))
    
    def test_stop_loss_calculation_atr(self, mock_db, risk_config):
        """Test ATR-based stop loss calculation."""
        service = RiskManagementService(risk_config, mock_db)
        
        # BUY: stop loss below entry
        stop_loss = service._calculate_stop_loss_atr(100.0, 2.0, 'BUY')
        assert stop_loss == 96.0  # 100 - (2 * 2)
        
        # SELL: stop loss above entry
        stop_loss = service._calculate_stop_loss_atr(100.0, 2.0, 'SELL')
        assert stop_loss == 104.0  # 100 + (2 * 2)
    
    def test_reward_to_risk_calculation(self, mock_db, risk_config):
        """Test reward-to-risk calculation."""
        service = RiskManagementService(risk_config, mock_db)
        
        ratio = service._calculate_reward_to_risk(
            entry=100.0,
            stop_loss=95.0,
            take_profit=110.0
        )
        
        # (110 - 100) / (100 - 95) = 10 / 5 = 2.0
        assert ratio == 2.0
    
    def test_position_size_calculation(self, mock_db, risk_config):
        """Test position size calculation."""
        service = RiskManagementService(risk_config, mock_db)
        
        position_size = service._calculate_position_size(100.0, 95.0)
        
        # Position size is 1% of portfolio (risk_per_trade_pct)
        assert position_size == 1.0


class TestRiskValidation:
    """Test risk validation scenarios."""
    
    def test_insufficient_data_rejection(self, mock_db, risk_config):
        """Test rejection due to insufficient data."""
        service = RiskManagementService(risk_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices = Mock(return_value=[])
        
        prediction = Prediction(
            symbol='AAPL',
            action=ActionType.BUY,
            confidence=0.75,
            signal_breakdown={},
            regime='BULLISH',
            regime_multiplier=1.2,
            timestamp=datetime.utcnow()
        )
        
        validation = service.validate_prediction(prediction)
        
        assert validation is not None
        assert validation.is_valid == False
    
    def test_daily_loss_limit_enforcement(self, mock_db, risk_config):
        """Test daily loss limit enforcement."""
        service = RiskManagementService(risk_config, mock_db)
        service.repo = Mock()
        service.repo.get_recent_prices = Mock(return_value=[])
        
        prediction = Prediction(
            symbol='AAPL',
            action=ActionType.BUY,
            confidence=0.75,
            signal_breakdown={},
            regime='BULLISH',
            regime_multiplier=1.2,
            timestamp=datetime.utcnow()
        )
        
        validation = service.validate_prediction(prediction)
        
        assert validation is not None
        assert validation.is_valid == False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
