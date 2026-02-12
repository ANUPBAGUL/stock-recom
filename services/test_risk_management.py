"""Risk management service tests."""

import pytest
from datetime import datetime
from unittest.mock import Mock
from services.risk_management_service import RiskManagementService
from services.risk_management_validators import (
    StopLossValidator,
    RewardRiskValidator,
    PositionSizer,
    NoTradeZoneValidator
)
from services.risk_management_models import RiskLevel


@pytest.fixture
def mock_db():
    return Mock()


@pytest.fixture
def config():
    return {
        'stop_loss': {
            'atr_multiplier': 2.0,
            'default_stop_loss_pct': 2.0,
            'min_stop_loss_pct': 0.5,
            'max_stop_loss_pct': 5.0
        },
        'reward_risk': {
            'min_reward_to_risk': 1.5,
            'target_reward_to_risk': 2.0
        },
        'position_sizing': {
            'risk_per_trade_pct': 1.0,
            'max_position_pct': 5.0
        },
        'daily_limits': {
            'max_daily_loss_pct': 2.0
        },
        'no_trade_zones': {
            'market_open_hour': 9,
            'market_close_hour': 16,
            'opening_minutes': 30,
            'closing_minutes': 30
        },
        'portfolio_value': 10000
    }


@pytest.fixture
def service(mock_db, config):
    return RiskManagementService(config, mock_db)


def test_stop_loss_atr_based(config):
    """Test ATR-based stop loss calculation."""
    validator = StopLossValidator(config['stop_loss'])
    
    prediction = {
        'action': 'BUY',
        'current_price': 100,
        'atr': 2.0
    }
    
    stop_loss = validator.calculate(prediction)
    
    assert stop_loss == 96.0  # 100 - (2.0 * 2.0)


def test_stop_loss_percentage_based(config):
    """Test percentage-based stop loss calculation."""
    validator = StopLossValidator(config['stop_loss'])
    
    prediction = {
        'action': 'BUY',
        'current_price': 100,
        'atr': None
    }
    
    stop_loss = validator.calculate(prediction)
    
    assert stop_loss == 98.0  # 100 - (100 * 0.02)


def test_stop_loss_sell(config):
    """Test stop loss for SELL action."""
    validator = StopLossValidator(config['stop_loss'])
    
    prediction = {
        'action': 'SELL',
        'current_price': 100,
        'atr': 2.0
    }
    
    stop_loss = validator.calculate(prediction)
    
    assert stop_loss == 104.0  # 100 + (2.0 * 2.0)


def test_reward_risk_ratio(config):
    """Test reward-to-risk ratio calculation."""
    validator = RewardRiskValidator(config['reward_risk'])
    
    ratio = validator.calculate(
        entry=100,
        stop_loss=95,
        take_profit=110
    )
    
    assert ratio == 2.0  # (110 - 100) / (100 - 95) = 10 / 5


def test_position_sizing(config):
    """Test position size calculation."""
    sizer = PositionSizer(config['position_sizing'])
    
    prediction = {
        'action': 'BUY',
        'current_price': 100
    }
    
    position_size = sizer.calculate(
        prediction=prediction,
        stop_loss=95,
        portfolio_value=10000
    )
    
    # Risk: $100 (1% of $10k), Distance: $5, Position: 100/5 = 20
    assert position_size == 20


def test_position_sizing_max_limit(config):
    """Test position sizing respects max limit."""
    sizer = PositionSizer(config['position_sizing'])
    
    prediction = {
        'action': 'BUY',
        'current_price': 100
    }
    
    position_size = sizer.calculate(
        prediction=prediction,
        stop_loss=99,  # Very tight stop loss
        portfolio_value=10000
    )
    
    # Should be capped at max position (5% of portfolio / price)
    max_position = (10000 * 0.05) / 100
    assert position_size <= max_position


def test_no_trade_zone_outside_hours(config):
    """Test no-trade zone detection outside market hours."""
    validator = NoTradeZoneValidator(config['no_trade_zones'])
    
    # Mock time outside market hours
    with Mock() as mock_datetime:
        # This would be outside 9-16 hours
        assert validator.is_in_no_trade_zone() == True


def test_validation_valid_prediction(service, mock_db):
    """Test validation of valid prediction."""
    service.repo.get_daily_loss = Mock(return_value=0.0)
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150,
        'atr': 2.0
    }
    
    validation = service.validate_prediction(prediction)
    
    assert validation.is_valid == True
    assert validation.position_size > 0
    assert validation.stop_loss_price is not None
    assert validation.take_profit_price is not None


def test_validation_low_reward_risk(service, mock_db):
    """Test validation rejects low reward-to-risk."""
    service.repo.get_daily_loss = Mock(return_value=0.0)
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 100,
        'atr': 10.0  # Very large stop loss
    }
    
    validation = service.validate_prediction(prediction)
    
    assert validation.is_valid == False
    assert validation.risk_level == RiskLevel.HIGH


def test_validation_daily_loss_limit(service, mock_db):
    """Test validation rejects when daily loss limit reached."""
    service.repo.get_daily_loss = Mock(return_value=2.0)  # Already at limit
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150,
        'atr': 2.0
    }
    
    validation = service.validate_prediction(prediction)
    
    assert validation.is_valid == False
    assert validation.risk_level == RiskLevel.CRITICAL


def test_should_trade_valid(service, mock_db):
    """Test should_trade returns True for valid prediction."""
    service.repo.get_daily_loss = Mock(return_value=0.0)
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150,
        'atr': 2.0
    }
    
    assert service.should_trade(prediction) == True


def test_should_trade_invalid(service, mock_db):
    """Test should_trade returns False for invalid prediction."""
    service.repo.get_daily_loss = Mock(return_value=2.0)
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150,
        'atr': 2.0
    }
    
    assert service.should_trade(prediction) == False


def test_health_check(service, mock_db):
    """Test health check."""
    service.repo.health_check = Mock(return_value=True)
    
    assert service.health_check() is True


def test_get_metrics(service):
    """Test metrics collection."""
    service.metrics.get = Mock(side_effect=lambda k, d: d)
    
    metrics = service.get_metrics()
    
    assert 'validations' in metrics
    assert 'validations_passed' in metrics
    assert 'validations_rejected' in metrics
    assert 'validation_errors' in metrics
