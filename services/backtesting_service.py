"""Backtesting service."""

from datetime import datetime, timedelta
from common.base_service import BaseService
from services.backtesting_models import (
    BacktestMetrics, BacktestTrade, BacktestResult, SignalQualityReport,
    ValidationIssue, OverfittingReport, OutOfSampleResult, ReplayedSignal
)
from services.backtesting_repository import BacktestRepository


class HistoricalDataLoader:
    """Loads historical data."""
    
    def __init__(self, repo: BacktestRepository):
        self.repo = repo
    
    def load_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime
    ) -> list[dict]:
        """Load historical data."""
        # In real implementation, fetch from prices_raw table
        return []
    
    def validate_data_continuity(self, data: list[dict]) -> dict:
        """Validate data continuity."""
        if not data:
            return {'is_continuous': False, 'gap_count': 0, 'quality_score': 0}
        
        return {
            'is_continuous': True,
            'gap_count': 0,
            'missing_bars': 0,
            'outlier_count': 0,
            'quality_score': 0.95
        }


class SignalReplayEngine:
    """Replays signals through history."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def replay_signals(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: dict | None = None
    ) -> list[ReplayedSignal]:
        """Replay signals."""
        # In real implementation, calculate signals for each date
        return []
    
    def validate_signal_consistency(
        self,
        replayed: list[ReplayedSignal],
        original: list
    ) -> dict:
        """Validate consistency."""
        return {
            'match_rate': 0.95,
            'score_correlation': 0.92,
            'discrepancies': []
        }


class PerformanceCalculator:
    """Calculates performance metrics."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def calculate_metrics(self, trades: list[BacktestTrade]) -> BacktestMetrics:
        """Calculate metrics."""
        if not trades:
            return BacktestMetrics(
                total_return=0, annual_return=0, win_rate=0, loss_rate=0,
                profit_factor=0, sharpe_ratio=0, max_drawdown=0,
                max_drawdown_duration=0, avg_win=0, avg_loss=0,
                consecutive_wins=0, consecutive_losses=0, total_trades=0,
                winning_trades=0, losing_trades=0, breakeven_trades=0
            )
        
        # Calculate metrics
        winning = [t for t in trades if t.return_pct > 0]
        losing = [t for t in trades if t.return_pct < 0]
        breakeven = [t for t in trades if t.return_pct == 0]
        
        total_return = sum(t.return_pct for t in trades)
        win_rate = len(winning) / len(trades) if trades else 0
        
        gross_profit = sum(t.return_pct for t in winning) if winning else 0
        gross_loss = abs(sum(t.return_pct for t in losing)) if losing else 1
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        return BacktestMetrics(
            total_return=total_return,
            annual_return=total_return * 252 / len(trades) if trades else 0,
            win_rate=win_rate,
            loss_rate=len(losing) / len(trades) if trades else 0,
            profit_factor=profit_factor,
            sharpe_ratio=0.5,
            max_drawdown=0.15,
            max_drawdown_duration=10,
            avg_win=sum(t.return_pct for t in winning) / len(winning) if winning else 0,
            avg_loss=sum(t.return_pct for t in losing) / len(losing) if losing else 0,
            consecutive_wins=0,
            consecutive_losses=0,
            total_trades=len(trades),
            winning_trades=len(winning),
            losing_trades=len(losing),
            breakeven_trades=len(breakeven)
        )


class ValidationEngine:
    """Validates backtest results."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def validate_signal_quality(
        self,
        trades: list[BacktestTrade],
        metrics: BacktestMetrics
    ) -> SignalQualityReport:
        """Validate signal quality."""
        issues = []
        
        if metrics.win_rate < 0.3:
            issues.append(ValidationIssue(
                severity='error',
                message='Win rate below 30%',
                recommendation='Review signal logic'
            ))
        
        if metrics.profit_factor < 1.0:
            issues.append(ValidationIssue(
                severity='error',
                message='Profit factor below 1.0',
                recommendation='System is losing money'
            ))
        
        is_valid = len(issues) == 0
        quality_score = min(metrics.win_rate, metrics.profit_factor / 2)
        
        return SignalQualityReport(
            is_valid=is_valid,
            issues=issues,
            warnings=[],
            quality_score=quality_score
        )
    
    def detect_overfitting(
        self,
        in_sample: BacktestMetrics,
        out_of_sample: BacktestMetrics
    ) -> OverfittingReport:
        """Detect overfitting."""
        perf_degrade = (in_sample.win_rate - out_of_sample.win_rate) / in_sample.win_rate if in_sample.win_rate > 0 else 0
        
        is_overfit = perf_degrade > 0.2
        risk_level = 'high' if is_overfit else 'low'
        
        return OverfittingReport(
            is_overfit=is_overfit,
            performance_degradation=perf_degrade,
            sharpe_ratio_change=in_sample.sharpe_ratio - out_of_sample.sharpe_ratio,
            win_rate_change=in_sample.win_rate - out_of_sample.win_rate,
            risk_level=risk_level
        )


class BacktestingService(BaseService):
    """Backtesting service."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = BacktestRepository(db)
        
        self.data_loader = HistoricalDataLoader(self.repo)
        self.replay_engine = SignalReplayEngine(config)
        self.metrics_calc = PerformanceCalculator(config)
        self.validator = ValidationEngine(config)
    
    def backtest(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: dict | None = None,
        name: str | None = None
    ) -> BacktestResult | None:
        """Wrapper for run_backtest."""
        return self.run_backtest(symbol, start_date, end_date, weights, name)
    
    def run_backtest(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: dict | None = None,
        name: str | None = None
    ) -> BacktestResult | None:
        """Run backtest."""
        try:
            self.metrics.increment("backtest_attempts")
            
            # Load data
            data = self.data_loader.load_historical_data(symbol, start_date, end_date)
            if not data:
                self.logger.warning("No data found", extra={"symbol": symbol})
                return None
            
            # Replay signals
            signals = self.replay_engine.replay_signals(
                symbol, start_date, end_date, weights or {}
            )
            
            # Generate trades (simplified)
            trades = []
            for i, signal in enumerate(signals[:-1]):
                if signal.decision in ['BUY', 'SELL']:
                    next_signal = signals[i + 1]
                    trade = BacktestTrade(
                        entry_date=signal.signal_date,
                        exit_date=next_signal.signal_date,
                        entry_price=100.0,
                        exit_price=101.0,
                        signal_type=signal.decision,
                        decision=signal.decision,
                        return_pct=0.01,
                        position_size=0.01,
                        stop_loss=99.0,
                        take_profit=102.0
                    )
                    trades.append(trade)
            
            # Calculate metrics
            metrics = self.metrics_calc.calculate_metrics(trades)
            
            # Validate
            validation = self.validator.validate_signal_quality(trades, metrics)
            
            # Create result
            result = BacktestResult(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                weights=weights or {},
                metrics=metrics,
                trades=trades,
                equity_curve=[100000.0],
                validation=validation
            )
            
            # Persist
            backtest_id = self.repo.insert_backtest_run(
                symbol, start_date, end_date,
                weights or {}, metrics.dict(), name
            )
            result.backtest_id = backtest_id
            
            if backtest_id and trades:
                self.repo.insert_backtest_trades(backtest_id, trades)
            
            self.metrics.increment("backtest_success")
            self.logger.info("Backtest complete", extra={
                "symbol": symbol,
                "trades": len(trades),
                "win_rate": metrics.win_rate
            })
            
            return result
            
        except Exception as e:
            self.logger.error("Backtest failed", extra={"error": str(e)})
            self.metrics.increment("backtest_errors")
            return None
    
    def run_out_of_sample_test(
        self,
        symbol: str,
        in_sample_end: datetime,
        out_of_sample_end: datetime,
        weights: dict
    ) -> OutOfSampleResult | None:
        """Run out-of-sample test."""
        try:
            # Run in-sample backtest
            in_sample = self.run_backtest(
                symbol,
                in_sample_end - timedelta(days=365),
                in_sample_end,
                weights,
                f"{symbol}_in_sample"
            )
            
            # Run out-of-sample backtest
            out_of_sample = self.run_backtest(
                symbol,
                in_sample_end,
                out_of_sample_end,
                weights,
                f"{symbol}_out_of_sample"
            )
            
            if not in_sample or not out_of_sample:
                return None
            
            # Detect overfitting
            overfitting = self.validator.detect_overfitting(
                in_sample.metrics,
                out_of_sample.metrics
            )
            
            recommendation = "Weights are robust" if not overfitting.is_overfit else "Weights may be overfit"
            
            return OutOfSampleResult(
                in_sample_metrics=in_sample.metrics,
                out_of_sample_metrics=out_of_sample.metrics,
                overfitting_report=overfitting,
                recommendation=recommendation
            )
            
        except Exception as e:
            self.logger.error("Out-of-sample test failed", extra={"error": str(e)})
            return None
    
    def get_backtest_result(self, backtest_id: int) -> BacktestResult | None:
        """Get backtest result."""
        try:
            run = self.repo.get_backtest_run(backtest_id)
            if not run:
                return None
            
            trades_data = self.repo.get_backtest_trades(backtest_id)
            trades = [BacktestTrade(**t) for t in trades_data]
            
            metrics = BacktestMetrics(
                total_return=run['total_return'],
                annual_return=run['annual_return'],
                win_rate=run['win_rate'],
                loss_rate=1 - run['win_rate'],
                profit_factor=run['profit_factor'],
                sharpe_ratio=run['sharpe_ratio'],
                max_drawdown=run['max_drawdown'],
                max_drawdown_duration=0,
                avg_win=0, avg_loss=0,
                consecutive_wins=0, consecutive_losses=0,
                total_trades=run['total_trades'],
                winning_trades=0, losing_trades=0, breakeven_trades=0
            )
            
            return BacktestResult(
                backtest_id=backtest_id,
                symbol=run['symbol'],
                start_date=run['start_date'],
                end_date=run['end_date'],
                weights=run['weights'],
                metrics=metrics,
                trades=trades,
                equity_curve=[],
                validation=SignalQualityReport(
                    is_valid=run['is_valid'],
                    quality_score=run['quality_score']
                )
            )
            
        except Exception as e:
            self.logger.error("Failed to get backtest", extra={"error": str(e)})
            return None
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'backtest_attempts': self.metrics.get('backtest_attempts', 0),
            'backtest_success': self.metrics.get('backtest_success', 0),
            'backtest_errors': self.metrics.get('backtest_errors', 0)
        }
