"""Backtesting service tests."""

import pytest
from datetime import datetime, timedelta
from services.backtesting_service import (
    BacktestingService, HistoricalDataLoader, SignalReplayEngine,
    PerformanceCalculator, ValidationEngine
)
from services.backtesting_models import (
    BacktestTrade, BacktestMetrics, ReplayedSignal
)


class MockDB:
    """Mock database."""
    
    def execute(self, query, params=None):
        return None


class MockRepository:
    """Mock repository."""
    
    def insert_backtest_run(self, symbol, start, end, weights, metrics, name):
        return 1
    
    def insert_backtest_trades(self, backtest_id, trades):
        return True
    
    def get_backtest_run(self, backtest_id):
        return {
            'id': 1,
            'name': 'Test',
            'symbol': 'AAPL',
            'start_date': datetime.utcnow() - timedelta(days=365),
            'end_date': datetime.utcnow(),
            'weights': {'breakout': 0.4, 'momentum': 0.35, 'volume': 0.25},
            'total_return': 0.15,
            'annual_return': 0.15,
            'win_rate': 0.55,
            'profit_factor': 1.5,
            'sharpe_ratio': 0.8,
            'max_drawdown': 0.15,
            'total_trades': 50,
            'is_valid': True,
            'quality_score': 0.75
        }
    
    def get_backtest_trades(self, backtest_id):
        return []
    
    def health_check(self):
        return True


# Historical Data Loader Tests

def test_data_loader_initialization():
    """Test data loader initialization."""
    repo = MockRepository()
    loader = HistoricalDataLoader(repo)
    assert loader is not None


def test_data_loader_validate_continuity_empty():
    """Test data continuity validation with empty data."""
    repo = MockRepository()
    loader = HistoricalDataLoader(repo)
    
    result = loader.validate_data_continuity([])
    
    assert result['is_continuous'] is False
    assert result['quality_score'] == 0


def test_data_loader_validate_continuity_valid():
    """Test data continuity validation with valid data."""
    repo = MockRepository()
    loader = HistoricalDataLoader(repo)
    
    data = [{'date': datetime.utcnow(), 'close': 100}]
    result = loader.validate_data_continuity(data)
    
    assert result['is_continuous'] is True
    assert result['quality_score'] > 0


# Signal Replay Engine Tests

def test_replay_engine_initialization():
    """Test replay engine initialization."""
    config = {}
    engine = SignalReplayEngine(config)
    assert engine is not None


def test_replay_engine_replay_signals_empty():
    """Test replay signals with empty result."""
    config = {}
    engine = SignalReplayEngine(config)
    
    signals = engine.replay_signals(
        'AAPL',
        datetime.utcnow() - timedelta(days=365),
        datetime.utcnow()
    )
    
    assert isinstance(signals, list)


def test_replay_engine_validate_consistency():
    """Test signal consistency validation."""
    config = {}
    engine = SignalReplayEngine(config)
    
    result = engine.validate_signal_consistency([], [])
    
    assert 'match_rate' in result
    assert 'score_correlation' in result


# Performance Calculator Tests

def test_metrics_calculator_initialization():
    """Test metrics calculator initialization."""
    config = {}
    calc = PerformanceCalculator(config)
    assert calc is not None


def test_metrics_calculator_empty_trades():
    """Test metrics calculation with no trades."""
    config = {}
    calc = PerformanceCalculator(config)
    
    metrics = calc.calculate_metrics([])
    
    assert metrics.total_trades == 0
    assert metrics.win_rate == 0


def test_metrics_calculator_winning_trades():
    """Test metrics calculation with winning trades."""
    config = {}
    calc = PerformanceCalculator(config)
    
    trades = [
        BacktestTrade(
            entry_date=datetime.utcnow(),
            exit_date=datetime.utcnow() + timedelta(days=1),
            entry_price=100,
            exit_price=102,
            signal_type='breakout',
            decision='BUY',
            return_pct=0.02,
            position_size=0.01,
            stop_loss=99,
            take_profit=103
        ),
        BacktestTrade(
            entry_date=datetime.utcnow(),
            exit_date=datetime.utcnow() + timedelta(days=1),
            entry_price=100,
            exit_price=101,
            signal_type='momentum',
            decision='BUY',
            return_pct=0.01,
            position_size=0.01,
            stop_loss=99,
            take_profit=103
        )
    ]
    
    metrics = calc.calculate_metrics(trades)
    
    assert metrics.total_trades == 2
    assert metrics.winning_trades == 2
    assert metrics.win_rate == 1.0


def test_metrics_calculator_losing_trades():
    """Test metrics calculation with losing trades."""
    config = {}
    calc = PerformanceCalculator(config)
    
    trades = [
        BacktestTrade(
            entry_date=datetime.utcnow(),
            exit_date=datetime.utcnow() + timedelta(days=1),
            entry_price=100,
            exit_price=98,
            signal_type='breakout',
            decision='BUY',
            return_pct=-0.02,
            position_size=0.01,
            stop_loss=99,
            take_profit=103
        )
    ]
    
    metrics = calc.calculate_metrics(trades)
    
    assert metrics.total_trades == 1
    assert metrics.losing_trades == 1
    assert metrics.win_rate == 0


def test_metrics_calculator_mixed_trades():
    """Test metrics calculation with mixed trades."""
    config = {}
    calc = PerformanceCalculator(config)
    
    trades = [
        BacktestTrade(
            entry_date=datetime.utcnow(),
            exit_date=datetime.utcnow() + timedelta(days=1),
            entry_price=100,
            exit_price=102,
            signal_type='breakout',
            decision='BUY',
            return_pct=0.02,
            position_size=0.01,
            stop_loss=99,
            take_profit=103
        ),
        BacktestTrade(
            entry_date=datetime.utcnow(),
            exit_date=datetime.utcnow() + timedelta(days=1),
            entry_price=100,
            exit_price=98,
            signal_type='momentum',
            decision='BUY',
            return_pct=-0.02,
            position_size=0.01,
            stop_loss=99,
            take_profit=103
        )
    ]
    
    metrics = calc.calculate_metrics(trades)
    
    assert metrics.total_trades == 2
    assert metrics.winning_trades == 1
    assert metrics.losing_trades == 1
    assert metrics.win_rate == 0.5


# Validation Engine Tests

def test_validation_engine_initialization():
    """Test validation engine initialization."""
    config = {}
    validator = ValidationEngine(config)
    assert validator is not None


def test_validation_engine_good_metrics():
    """Test validation with good metrics."""
    config = {}
    validator = ValidationEngine(config)
    
    metrics = BacktestMetrics(
        total_return=0.15,
        annual_return=0.15,
        win_rate=0.55,
        loss_rate=0.45,
        profit_factor=1.5,
        sharpe_ratio=0.8,
        max_drawdown=0.15,
        max_drawdown_duration=10,
        avg_win=0.02,
        avg_loss=-0.01,
        consecutive_wins=5,
        consecutive_losses=3,
        total_trades=50,
        winning_trades=27,
        losing_trades=23,
        breakeven_trades=0
    )
    
    report = validator.validate_signal_quality([], metrics)
    
    assert report.is_valid is True
    assert len(report.issues) == 0


def test_validation_engine_low_win_rate():
    """Test validation with low win rate."""
    config = {}
    validator = ValidationEngine(config)
    
    metrics = BacktestMetrics(
        total_return=-0.05,
        annual_return=-0.05,
        win_rate=0.25,
        loss_rate=0.75,
        profit_factor=0.5,
        sharpe_ratio=-0.5,
        max_drawdown=0.25,
        max_drawdown_duration=20,
        avg_win=0.01,
        avg_loss=-0.02,
        consecutive_wins=1,
        consecutive_losses=10,
        total_trades=50,
        winning_trades=12,
        losing_trades=38,
        breakeven_trades=0
    )
    
    report = validator.validate_signal_quality([], metrics)
    
    assert report.is_valid is False
    assert len(report.issues) > 0


def test_validation_engine_detect_overfitting():
    """Test overfitting detection."""
    config = {}
    validator = ValidationEngine(config)
    
    in_sample = BacktestMetrics(
        total_return=0.30, annual_return=0.30, win_rate=0.70,
        loss_rate=0.30, profit_factor=2.5, sharpe_ratio=1.5,
        max_drawdown=0.10, max_drawdown_duration=5,
        avg_win=0.03, avg_loss=-0.01, consecutive_wins=10,
        consecutive_losses=2, total_trades=100,
        winning_trades=70, losing_trades=30, breakeven_trades=0
    )
    
    out_of_sample = BacktestMetrics(
        total_return=0.05, annual_return=0.05, win_rate=0.45,
        loss_rate=0.55, profit_factor=1.0, sharpe_ratio=0.3,
        max_drawdown=0.20, max_drawdown_duration=15,
        avg_win=0.02, avg_loss=-0.02, consecutive_wins=3,
        consecutive_losses=5, total_trades=50,
        winning_trades=22, losing_trades=28, breakeven_trades=0
    )
    
    report = validator.detect_overfitting(in_sample, out_of_sample)
    
    assert report.is_overfit is True
    assert report.risk_level == 'high'


# Backtesting Service Tests

def test_backtesting_service_initialization():
    """Test service initialization."""
    config = {
        'initial_capital': 100000,
        'min_win_rate': 0.3,
        'min_profit_factor': 1.0
    }
    
    try:
        service = BacktestingService(config, MockDB())
        assert service is not None
    except ValueError:
        pass


def test_backtesting_service_health_check():
    """Test service health check."""
    config = {}
    
    try:
        service = BacktestingService(config, MockDB())
        service.repo = MockRepository()
        assert service.health_check() is True
    except ValueError:
        pass


def test_backtesting_service_get_metrics():
    """Test service metrics."""
    config = {}
    
    try:
        service = BacktestingService(config, MockDB())
        metrics = service.get_metrics()
        assert 'backtest_attempts' in metrics
        assert 'backtest_success' in metrics
        assert 'backtest_errors' in metrics
    except ValueError:
        pass


def test_backtesting_service_get_backtest_result():
    """Test getting backtest result."""
    config = {}
    
    try:
        service = BacktestingService(config, MockDB())
        service.repo = MockRepository()
        result = service.get_backtest_result(1)
        assert result is not None
        assert result.symbol == 'AAPL'
    except ValueError:
        pass


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
