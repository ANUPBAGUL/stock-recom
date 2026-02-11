# Backtesting & Validation Service Specification

## Overview
The Backtesting & Validation service replays historical data through the prediction pipeline to validate signal quality, test weight configurations, and measure performance before live trading. It provides confidence that the system works as expected.

## Service Architecture

```
BacktestingService (orchestrator)
├── HistoricalDataLoader (fetch & prepare historical data)
├── SignalReplayEngine (replay signals through history)
├── PerformanceCalculator (compute backtest metrics)
├── ValidationEngine (validate signal quality)
├── ReportGenerator (create backtest reports)
└── BacktestRepository (persistence)
```

## Core Components

### 1. HistoricalDataLoader
**Purpose:** Fetch and prepare historical data for backtesting

**Interface:**
```python
class HistoricalDataLoader:
    def load_historical_data(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        interval: str = "1d"  # "1d", "1h", "15m"
    ) -> HistoricalDataset:
        """
        Load historical OHLCV data
        
        Returns:
        - symbol: str
        - data: List[OHLCV]
        - start_date: datetime
        - end_date: datetime
        - total_bars: int
        - data_quality: float (0-1, % of non-null bars)
        """
        pass

    def validate_data_continuity(
        self,
        dataset: HistoricalDataset
    ) -> DataQualityReport:
        """
        Check for gaps, missing data, outliers
        
        Returns:
        - is_continuous: bool
        - gap_count: int
        - missing_bars: int
        - outlier_count: int
        - quality_score: float
        """
        pass

    def prepare_dataset(
        self,
        dataset: HistoricalDataset,
        lookback_period: int = 100
    ) -> PreparedDataset:
        """
        Add indicators, normalize data
        
        Returns dataset ready for signal calculation
        """
        pass
```

**Implementation Details:**
- Fetch from data_ingestion table (historical prices)
- Validate data continuity (no gaps >1 day)
- Calculate indicators (SMA, RSI, MACD, ATR, ADX)
- Handle missing data (forward fill or skip)
- Detect outliers (price spikes >10%)

### 2. SignalReplayEngine
**Purpose:** Replay signals through historical data

**Interface:**
```python
class SignalReplayEngine:
    def replay_signals(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: Optional[Dict[str, float]] = None
    ) -> List[ReplayedSignal]:
        """
        Replay all signals for date range
        
        Returns:
        - signal_date: datetime
        - symbol: str
        - breakout_strength: float
        - momentum_strength: float
        - volume_strength: float
        - market_regime: str
        - regime_multiplier: float
        - final_score: float
        - decision: str ("BUY", "SELL", "HOLD")
        - confidence: float
        """
        pass

    def replay_single_signal(
        self,
        symbol: str,
        date: datetime,
        signal_type: str,
        weights: Optional[Dict[str, float]] = None
    ) -> ReplayedSignal:
        """Replay single signal for specific date"""
        pass

    def validate_signal_consistency(
        self,
        replayed_signals: List[ReplayedSignal],
        original_signals: List[Signal]
    ) -> ConsistencyReport:
        """
        Compare replayed vs original signals
        
        Returns:
        - match_rate: float (% of matching decisions)
        - score_correlation: float
        - discrepancies: List[Discrepancy]
        """
        pass
```

**Implementation Details:**
- Use same signal calculation logic as live system
- Apply historical weights (or test weights)
- Calculate market regime for each date
- Generate decision for each bar
- Track all intermediate values for debugging

### 3. PerformanceCalculator
**Purpose:** Calculate backtest performance metrics

**Interface:**
```python
class PerformanceCalculator:
    def calculate_backtest_metrics(
        self,
        trades: List[BacktestTrade],
        initial_capital: float = 100000.0
    ) -> BacktestMetrics:
        """
        Calculate comprehensive performance metrics
        
        Returns:
        - total_return: float (%)
        - annual_return: float (%)
        - win_rate: float (0-1)
        - loss_rate: float (0-1)
        - profit_factor: float (gross_profit / gross_loss)
        - sharpe_ratio: float
        - max_drawdown: float (%)
        - max_drawdown_duration: int (days)
        - avg_win: float (%)
        - avg_loss: float (%)
        - consecutive_wins: int
        - consecutive_losses: int
        - total_trades: int
        - winning_trades: int
        - losing_trades: int
        - breakeven_trades: int
        """
        pass

    def calculate_signal_metrics(
        self,
        trades: List[BacktestTrade],
        signal_type: str
    ) -> SignalMetrics:
        """Calculate metrics for specific signal type"""
        pass

    def calculate_drawdown_series(
        self,
        equity_curve: List[float]
    ) -> DrawdownSeries:
        """
        Calculate drawdown at each point
        
        Returns:
        - drawdown_values: List[float]
        - max_drawdown: float
        - max_drawdown_date: datetime
        - recovery_date: datetime
        """
        pass

    def calculate_monthly_returns(
        self,
        trades: List[BacktestTrade]
    ) -> Dict[str, float]:
        """Returns by month for heatmap"""
        pass
```

**Implementation Details:**
- Track equity curve (capital + unrealized P&L)
- Calculate running drawdown
- Compute Sharpe ratio (returns / std_dev)
- Track consecutive wins/losses
- Calculate monthly/yearly returns

### 4. ValidationEngine
**Purpose:** Validate signal quality and system behavior

**Interface:**
```python
class ValidationEngine:
    def validate_signal_quality(
        self,
        trades: List[BacktestTrade],
        metrics: BacktestMetrics
    ) -> SignalQualityReport:
        """
        Validate signals meet quality thresholds
        
        Returns:
        - is_valid: bool
        - issues: List[ValidationIssue]
        - warnings: List[str]
        - quality_score: float (0-1)
        """
        pass

    def validate_risk_management(
        self,
        trades: List[BacktestTrade]
    ) -> RiskValidationReport:
        """
        Validate risk management rules applied
        
        Returns:
        - all_trades_have_stop_loss: bool
        - all_trades_have_position_size: bool
        - reward_risk_ratio_met: bool (all >= 1.5:1)
        - no_trade_zones_respected: bool
        - daily_loss_limits_respected: bool
        - violations: List[str]
        """
        pass

    def validate_weight_configuration(
        self,
        weights: Dict[str, float],
        metrics: BacktestMetrics
    ) -> WeightValidationReport:
        """
        Validate weight configuration is reasonable
        
        Returns:
        - weights_sum_to_one: bool
        - all_weights_positive: bool
        - no_extreme_weights: bool (all 0.1-0.9)
        - performance_acceptable: bool
        - recommendations: List[str]
        """
        pass

    def detect_overfitting(
        self,
        backtest_metrics: BacktestMetrics,
        out_of_sample_metrics: BacktestMetrics
    ) -> OverfittingReport:
        """
        Compare in-sample vs out-of-sample performance
        
        Returns:
        - is_overfit: bool
        - performance_degradation: float (%)
        - sharpe_ratio_change: float
        - win_rate_change: float
        - risk_level: str ("low", "medium", "high")
        """
        pass
```

**Implementation Details:**
- Check win rate >30% (minimum viability)
- Check profit factor >1.0 (profitable)
- Verify all trades have stop loss
- Verify position sizing applied
- Compare in-sample vs out-of-sample
- Detect curve-fitting patterns

### 5. ReportGenerator
**Purpose:** Create comprehensive backtest reports

**Interface:**
```python
class ReportGenerator:
    def generate_backtest_report(
        self,
        backtest_result: BacktestResult
    ) -> BacktestReport:
        """
        Generate complete backtest report
        
        Returns:
        - summary: str (executive summary)
        - metrics_table: str (formatted metrics)
        - equity_curve_chart: bytes (PNG)
        - drawdown_chart: bytes (PNG)
        - monthly_returns_heatmap: bytes (PNG)
        - signal_distribution: bytes (PNG)
        - trade_list: List[dict]
        - validation_results: dict
        - recommendations: List[str]
        """
        pass

    def generate_signal_comparison_report(
        self,
        signal_metrics: Dict[str, SignalMetrics]
    ) -> SignalComparisonReport:
        """Compare performance of different signals"""
        pass

    def generate_weight_optimization_report(
        self,
        weight_scenarios: List[WeightScenario]
    ) -> WeightOptimizationReport:
        """Compare performance across weight configurations"""
        pass

    def export_report_to_html(
        self,
        report: BacktestReport,
        filepath: str
    ) -> None:
        """Export report as interactive HTML"""
        pass

    def export_report_to_pdf(
        self,
        report: BacktestReport,
        filepath: str
    ) -> None:
        """Export report as PDF"""
        pass
```

**Implementation Details:**
- Create equity curve chart
- Create drawdown chart
- Create monthly returns heatmap
- Create signal distribution chart
- List all trades with entry/exit
- Include validation results
- Provide actionable recommendations

### 6. BacktestRepository
**Purpose:** Persist backtest results

**Database Tables:**

```sql
-- Backtest runs
CREATE TABLE backtest_runs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    weights_json JSONB NOT NULL,
    
    -- Metrics
    total_return FLOAT NOT NULL,
    annual_return FLOAT NOT NULL,
    win_rate FLOAT NOT NULL,
    profit_factor FLOAT NOT NULL,
    sharpe_ratio FLOAT NOT NULL,
    max_drawdown FLOAT NOT NULL,
    total_trades INT NOT NULL,
    
    -- Validation
    is_valid BOOLEAN NOT NULL,
    quality_score FLOAT NOT NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, start_date)
);

-- Backtest trades
CREATE TABLE backtest_trades (
    id SERIAL PRIMARY KEY,
    backtest_run_id INT NOT NULL,
    entry_date DATE NOT NULL,
    exit_date DATE NOT NULL,
    entry_price FLOAT NOT NULL,
    exit_price FLOAT NOT NULL,
    signal_type VARCHAR(20) NOT NULL,
    decision VARCHAR(10) NOT NULL,
    return_pct FLOAT NOT NULL,
    position_size FLOAT NOT NULL,
    stop_loss FLOAT NOT NULL,
    take_profit FLOAT NOT NULL,
    
    FOREIGN KEY (backtest_run_id) REFERENCES backtest_runs(id),
    INDEX idx_backtest_run (backtest_run_id)
);

-- Backtest equity curve
CREATE TABLE backtest_equity_curve (
    id SERIAL PRIMARY KEY,
    backtest_run_id INT NOT NULL,
    date DATE NOT NULL,
    equity FLOAT NOT NULL,
    drawdown FLOAT NOT NULL,
    
    FOREIGN KEY (backtest_run_id) REFERENCES backtest_runs(id),
    INDEX idx_backtest_date (backtest_run_id, date)
);
```

## Service Interface

```python
class BacktestingService:
    def __init__(self, db_connection, config):
        self.data_loader = HistoricalDataLoader(db_connection)
        self.replay_engine = SignalReplayEngine(db_connection)
        self.metrics_calculator = PerformanceCalculator()
        self.validator = ValidationEngine()
        self.report_generator = ReportGenerator()
        self.repository = BacktestRepository(db_connection)

    def run_backtest(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: Optional[Dict[str, float]] = None,
        name: Optional[str] = None
    ) -> BacktestResult:
        """
        Run complete backtest
        
        Returns:
        - backtest_id: int
        - symbol: str
        - metrics: BacktestMetrics
        - trades: List[BacktestTrade]
        - validation: ValidationReport
        - report: BacktestReport
        """
        pass

    def run_weight_optimization(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weight_scenarios: List[Dict[str, float]]
    ) -> WeightOptimizationResult:
        """
        Test multiple weight configurations
        
        Returns best performing weights and comparison
        """
        pass

    def run_out_of_sample_test(
        self,
        symbol: str,
        in_sample_end: datetime,
        out_of_sample_end: datetime,
        weights: Dict[str, float]
    ) -> OutOfSampleResult:
        """
        Test weights on unseen data to detect overfitting
        """
        pass

    def validate_live_signals(
        self,
        symbol: str,
        days: int = 30
    ) -> LiveSignalValidation:
        """
        Validate recent live signals against backtest performance
        """
        pass

    def get_backtest_result(
        self,
        backtest_id: int
    ) -> BacktestResult:
        """Retrieve stored backtest result"""
        pass

    def get_metrics(self) -> dict:
        """Service health metrics"""
        pass
```

## Pydantic Models

```python
class OHLCV(BaseModel):
    date: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int

class HistoricalDataset(BaseModel):
    symbol: str
    data: List[OHLCV]
    start_date: datetime
    end_date: datetime
    total_bars: int
    data_quality: float

class DataQualityReport(BaseModel):
    is_continuous: bool
    gap_count: int
    missing_bars: int
    outlier_count: int
    quality_score: float

class PreparedDataset(BaseModel):
    symbol: str
    data: List[dict]  # OHLCV + indicators
    indicators_calculated: bool
    lookback_period: int

class ReplayedSignal(BaseModel):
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

class ConsistencyReport(BaseModel):
    match_rate: float
    score_correlation: float
    discrepancies: List[dict]

class BacktestTrade(BaseModel):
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
    signal_type: str
    total_trades: int
    win_rate: float
    profit_factor: float
    avg_return: float

class DrawdownSeries(BaseModel):
    drawdown_values: List[float]
    max_drawdown: float
    max_drawdown_date: datetime
    recovery_date: datetime

class ValidationIssue(BaseModel):
    severity: str  # "error", "warning"
    message: str
    recommendation: str

class SignalQualityReport(BaseModel):
    is_valid: bool
    issues: List[ValidationIssue]
    warnings: List[str]
    quality_score: float

class RiskValidationReport(BaseModel):
    all_trades_have_stop_loss: bool
    all_trades_have_position_size: bool
    reward_risk_ratio_met: bool
    no_trade_zones_respected: bool
    daily_loss_limits_respected: bool
    violations: List[str]

class WeightValidationReport(BaseModel):
    weights_sum_to_one: bool
    all_weights_positive: bool
    no_extreme_weights: bool
    performance_acceptable: bool
    recommendations: List[str]

class OverfittingReport(BaseModel):
    is_overfit: bool
    performance_degradation: float
    sharpe_ratio_change: float
    win_rate_change: float
    risk_level: str

class BacktestResult(BaseModel):
    backtest_id: int
    symbol: str
    start_date: datetime
    end_date: datetime
    weights: Dict[str, float]
    metrics: BacktestMetrics
    trades: List[BacktestTrade]
    equity_curve: List[float]
    validation: SignalQualityReport
    report: Optional[BacktestReport] = None

class BacktestReport(BaseModel):
    summary: str
    metrics_table: str
    equity_curve_chart: bytes
    drawdown_chart: bytes
    monthly_returns_heatmap: bytes
    signal_distribution: bytes
    trade_list: List[dict]
    validation_results: dict
    recommendations: List[str]

class WeightScenario(BaseModel):
    name: str
    weights: Dict[str, float]
    metrics: BacktestMetrics

class WeightOptimizationResult(BaseModel):
    scenarios: List[WeightScenario]
    best_scenario: WeightScenario
    comparison_chart: bytes

class OutOfSampleResult(BaseModel):
    in_sample_metrics: BacktestMetrics
    out_of_sample_metrics: BacktestMetrics
    overfitting_report: OverfittingReport
    recommendation: str

class LiveSignalValidation(BaseModel):
    symbol: str
    recent_signals: List[ReplayedSignal]
    backtest_metrics: BacktestMetrics
    live_metrics: BacktestMetrics
    alignment_score: float
    issues: List[str]
```

## Configuration

```python
class BacktestingConfig:
    # Data settings
    DEFAULT_LOOKBACK_PERIOD: int = 100
    MIN_DATA_QUALITY: float = 0.95
    
    # Backtest settings
    INITIAL_CAPITAL: float = 100000.0
    COMMISSION_PER_TRADE: float = 10.0
    SLIPPAGE_PER_TRADE: float = 0.001  # 0.1%
    
    # Validation thresholds
    MIN_WIN_RATE: float = 0.30
    MIN_PROFIT_FACTOR: float = 1.0
    MIN_SHARPE_RATIO: float = 0.5
    MAX_DRAWDOWN: float = 0.30
    
    # Overfitting detection
    MAX_PERFORMANCE_DEGRADATION: float = 0.20  # 20%
    MIN_OUT_OF_SAMPLE_TRADES: int = 50
    
    # Report settings
    GENERATE_CHARTS: bool = True
    EXPORT_HTML: bool = True
    EXPORT_PDF: bool = False
```

## API Endpoints

```python
# POST /api/backtest
# Body: {
#   "symbol": "AAPL",
#   "start_date": "2023-01-01",
#   "end_date": "2024-01-01",
#   "weights": {"breakout": 0.4, "momentum": 0.35, "volume": 0.25},
#   "name": "Q1 2024 Backtest"
# }
# Returns: BacktestResult

# GET /api/backtest/{backtest_id}
# Returns: BacktestResult

# POST /api/backtest/optimize-weights
# Body: {
#   "symbol": "AAPL",
#   "start_date": "2023-01-01",
#   "end_date": "2024-01-01",
#   "scenarios": [...]
# }
# Returns: WeightOptimizationResult

# POST /api/backtest/out-of-sample
# Body: {
#   "symbol": "AAPL",
#   "in_sample_end": "2023-06-01",
#   "out_of_sample_end": "2024-01-01",
#   "weights": {...}
# }
# Returns: OutOfSampleResult

# GET /api/backtest/validate-live/{symbol}?days=30
# Returns: LiveSignalValidation

# GET /api/backtest/{backtest_id}/report
# Returns: BacktestReport (HTML or PDF)
```

## Testing Strategy

### Unit Tests
- Historical data loading and validation
- Signal replay accuracy
- Metrics calculation (Sharpe, drawdown, etc.)
- Validation logic
- Report generation

### Integration Tests
- End-to-end backtest run
- Weight optimization
- Out-of-sample testing
- Live signal validation
- Report export

### Test Coverage Target
- >80% code coverage
- All public methods tested
- Edge cases (no trades, all losses, etc.)

## Implementation Checklist

- [ ] Create BacktestingService class
- [ ] Implement HistoricalDataLoader
- [ ] Implement SignalReplayEngine
- [ ] Implement PerformanceCalculator
- [ ] Implement ValidationEngine
- [ ] Implement ReportGenerator
- [ ] Implement BacktestRepository
- [ ] Create database tables
- [ ] Create Pydantic models
- [ ] Implement API endpoints
- [ ] Add configuration management
- [ ] Write unit tests (>80% coverage)
- [ ] Write integration tests
- [ ] Add structured logging
- [ ] Add error handling
- [ ] Add retry logic for data loading
- [ ] Implement chart generation (matplotlib/plotly)
- [ ] Implement HTML/PDF export
- [ ] Performance test (backtest <5 min for 1 year)

## Performance Considerations

- Cache historical data (1 week TTL)
- Parallelize weight optimization scenarios
- Use vectorized calculations (numpy/pandas)
- Batch database inserts for equity curve
- Archive old backtest results (>1 year)

## Success Metrics

- Backtest accuracy: 100% match with live signals
- Metrics calculation: Verified against industry standards
- Report generation: <30 seconds for 1-year backtest
- Validation: Catches overfitting with >90% accuracy
- API uptime: >99.9%
