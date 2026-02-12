"""Backtesting models."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List


class OHLCV(BaseModel):
    """OHLCV data."""
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int


class HistoricalDataset(BaseModel):
    """Historical dataset."""
    symbol: str
    data: List[OHLCV]
    start_date: datetime
    end_date: datetime
    total_bars: int
    data_quality: float


class DataQualityReport(BaseModel):
    """Data quality report."""
    is_continuous: bool
    gap_count: int
    missing_bars: int
    outlier_count: int
    quality_score: float


class ReplayedSignal(BaseModel):
    """Replayed signal."""
    signal_date: datetime
    symbol: str
    breakout_strength: float
    momentum_strength: float
    volume_strength: float
    market_regime: str
    regime_multiplier: float
    final_score: float
    decision: str
    confidence: float


class BacktestTrade(BaseModel):
    """Backtest trade."""
    entry_date: datetime
    exit_date: datetime
    entry_price: float
    exit_price: float
    signal_type: str
    decision: str
    return_pct: float
    position_size: float
    stop_loss: float
    take_profit: float


class BacktestMetrics(BaseModel):
    """Backtest metrics."""
    total_return: float
    annual_return: float
    win_rate: float
    loss_rate: float
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float
    max_drawdown_duration: int
    avg_win: float
    avg_loss: float
    consecutive_wins: int
    consecutive_losses: int
    total_trades: int
    winning_trades: int
    losing_trades: int
    breakeven_trades: int


class SignalMetrics(BaseModel):
    """Signal metrics."""
    signal_type: str
    total_trades: int
    win_rate: float
    profit_factor: float
    avg_return: float


class ValidationIssue(BaseModel):
    """Validation issue."""
    severity: str
    message: str
    recommendation: str


class SignalQualityReport(BaseModel):
    """Signal quality report."""
    is_valid: bool
    issues: List[ValidationIssue] = []
    warnings: List[str] = []
    quality_score: float


class RiskValidationReport(BaseModel):
    """Risk validation report."""
    all_trades_have_stop_loss: bool
    all_trades_have_position_size: bool
    reward_risk_ratio_met: bool
    no_trade_zones_respected: bool
    daily_loss_limits_respected: bool
    violations: List[str] = []


class OverfittingReport(BaseModel):
    """Overfitting report."""
    is_overfit: bool
    performance_degradation: float
    sharpe_ratio_change: float
    win_rate_change: float
    risk_level: str


class BacktestResult(BaseModel):
    """Backtest result."""
    backtest_id: int | None = None
    symbol: str
    start_date: datetime
    end_date: datetime
    weights: Dict[str, float]
    metrics: BacktestMetrics
    trades: List[BacktestTrade]
    equity_curve: List[float]
    validation: SignalQualityReport


class WeightScenario(BaseModel):
    """Weight scenario."""
    name: str
    weights: Dict[str, float]
    metrics: BacktestMetrics


class OutOfSampleResult(BaseModel):
    """Out of sample result."""
    in_sample_metrics: BacktestMetrics
    out_of_sample_metrics: BacktestMetrics
    overfitting_report: OverfittingReport
    recommendation: str
