# 📊 Performance Tracking Service - Technical Specification

## 📋 Overview

The Performance Tracking Service measures how well predictions perform against actual market outcomes. It calculates metrics that feed into the Learning Engine for continuous improvement.

**Service Type:** Independent analytics module  
**Database Tables Owned:** `signal_performance`, `prediction_outcomes`  
**Database Tables Read:** `predictions`, `prices_raw`  
**Update Frequency:** Daily (after market close)

---

## 🏗️ Architecture

### **File Structure**

```
services/performance_tracking/
├── __init__.py
├── service.py              # PerformanceTrackingService
├── repository.py           # PerformanceRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── calculators/
│   ├── __init__.py
│   ├── outcome_matcher.py  # Match predictions to outcomes
│   ├── metrics.py          # Calculate metrics
│   ├── signal_metrics.py   # Per-signal metrics
│   └── drawdown.py         # Drawdown calculation
└── tests/
    ├── test_service.py
    ├── test_calculators.py
    └── test_integration.py
```

---

## 📊 Performance Data Models

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class OutcomeType(str, Enum):
    WIN = "win"
    LOSS = "loss"
    BREAKEVEN = "breakeven"

class PredictionOutcome(BaseModel):
    """Outcome of a prediction"""
    id: int | None = None
    prediction_id: int
    symbol: str
    action: str  # BUY, SELL, HOLD
    confidence: float
    
    # Entry/Exit
    entry_price: float
    entry_time: datetime
    exit_price: float | None = None
    exit_time: datetime | None = None
    
    # Outcome
    outcome: OutcomeType
    pnl: float  # Profit/Loss in dollars
    pnl_pct: float  # Profit/Loss in percentage
    
    # Holding period
    holding_minutes: int | None = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class SignalMetrics(BaseModel):
    """Performance metrics for a signal type"""
    signal_type: str  # 'breakout', 'momentum', 'volume_anomaly'
    
    # Count metrics
    total_signals: int
    winning_signals: int
    losing_signals: int
    breakeven_signals: int
    
    # Percentage metrics
    win_rate: float = Field(ge=0.0, le=1.0)  # % of winning trades
    loss_rate: float = Field(ge=0.0, le=1.0)
    
    # Profit metrics
    total_pnl: float
    avg_win: float
    avg_loss: float
    profit_factor: float  # Total wins / Total losses
    
    # Risk metrics
    max_drawdown: float
    sharpe_ratio: float | None = None
    
    # Confidence metrics
    avg_confidence_winners: float
    avg_confidence_losers: float
    
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class OverallPerformance(BaseModel):
    """Overall system performance"""
    total_predictions: int
    total_outcomes: int
    
    # Win/Loss metrics
    total_wins: int
    total_losses: int
    total_breakeven: int
    
    win_rate: float = Field(ge=0.0, le=1.0)
    loss_rate: float = Field(ge=0.0, le=1.0)
    
    # Profit metrics
    total_pnl: float
    avg_pnl_per_trade: float
    profit_factor: float
    
    # Risk metrics
    max_drawdown: float
    max_consecutive_losses: int
    
    # Signal breakdown
    signal_metrics: dict[str, SignalMetrics] = {}
    
    # Time period
    period_start: datetime
    period_end: datetime
    
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## 🎯 Performance Tracking Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class PerformanceTrackingService(BaseService):
    """
    Tracks prediction performance and calculates metrics.
    
    Public Interface:
        - track_prediction_outcome(prediction_id) -> PredictionOutcome
        - calculate_signal_performance(signal_type) -> SignalMetrics
        - get_overall_metrics(period_days=30) -> OverallPerformance
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: PerformanceConfig, db: Database):
        super().__init__(config, db)
        self.repo = PerformanceRepository(db)
        
        # Initialize calculators
        self.outcome_matcher = OutcomeMatcher(config)
        self.metrics_calculator = MetricsCalculator(config)
        self.signal_metrics_calc = SignalMetricsCalculator(config)
        self.drawdown_calc = DrawdownCalculator(config)
    
    def track_prediction_outcome(self, prediction_id: int) -> PredictionOutcome | None:
        """
        Track outcome of a prediction.
        
        Algorithm:
        1. Fetch prediction
        2. Fetch actual price movement
        3. Calculate entry/exit prices
        4. Determine outcome (win/loss/breakeven)
        5. Calculate P&L
        6. Persist outcome
        """
        try:
            self.metrics.increment("track_attempts")
            
            # 1. Fetch prediction
            prediction = self.repo.get_prediction(prediction_id)
            if not prediction:
                self.logger.warning("Prediction not found", extra={
                    "prediction_id": prediction_id
                })
                return None
            
            # 2. Fetch actual price movement
            actual_price = self.repo.get_price_at_time(
                prediction['symbol'],
                prediction['predicted_at'] + timedelta(hours=24)  # Next day close
            )
            
            if actual_price is None:
                self.logger.warning("Actual price not found", extra={
                    "symbol": prediction['symbol'],
                    "prediction_id": prediction_id
                })
                return None
            
            # 3. Calculate entry/exit
            entry_price = prediction['current_price']
            exit_price = actual_price
            
            # 4. Determine outcome
            outcome = self._determine_outcome(
                action=prediction['action'],
                entry=entry_price,
                exit=exit_price
            )
            
            # 5. Calculate P&L
            pnl, pnl_pct = self._calculate_pnl(
                action=prediction['action'],
                entry=entry_price,
                exit=exit_price
            )
            
            # 6. Create outcome
            prediction_outcome = PredictionOutcome(
                prediction_id=prediction_id,
                symbol=prediction['symbol'],
                action=prediction['action'],
                confidence=prediction['confidence'],
                entry_price=entry_price,
                entry_time=prediction['predicted_at'],
                exit_price=exit_price,
                exit_time=datetime.utcnow(),
                outcome=outcome,
                pnl=pnl,
                pnl_pct=pnl_pct,
                holding_minutes=24 * 60  # 1 day
            )
            
            # 7. Persist
            self.repo.insert_outcome(prediction_outcome)
            
            self.metrics.increment("track_success")
            self.logger.info("Outcome tracked", extra={
                "symbol": prediction['symbol'],
                "outcome": outcome,
                "pnl": pnl,
                "pnl_pct": pnl_pct
            })
            
            return prediction_outcome
            
        except Exception as e:
            self.logger.error("Outcome tracking failed", extra={
                "prediction_id": prediction_id,
                "error": str(e)
            })
            self.metrics.increment("track_errors")
            return None
    
    def calculate_signal_performance(
        self, 
        signal_type: str,
        period_days: int = 30
    ) -> SignalMetrics | None:
        """
        Calculate performance metrics for a signal type.
        
        Algorithm:
        1. Fetch all outcomes for signal type
        2. Calculate win/loss counts
        3. Calculate profit metrics
        4. Calculate risk metrics
        5. Return metrics
        """
        try:
            self.metrics.increment("signal_metrics_attempts")
            
            # 1. Fetch outcomes
            outcomes = self.repo.get_outcomes_by_signal(
                signal_type,
                days=period_days
            )
            
            if not outcomes:
                self.logger.warning("No outcomes found", extra={
                    "signal_type": signal_type
                })
                return None
            
            # 2. Calculate counts
            total = len(outcomes)
            wins = sum(1 for o in outcomes if o['outcome'] == 'win')
            losses = sum(1 for o in outcomes if o['outcome'] == 'loss')
            breakeven = sum(1 for o in outcomes if o['outcome'] == 'breakeven')
            
            # 3. Calculate profit metrics
            total_pnl = sum(o['pnl'] for o in outcomes)
            avg_win = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win') / wins if wins > 0 else 0
            avg_loss = sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss') / losses if losses > 0 else 0
            profit_factor = abs(avg_win * wins / (avg_loss * losses)) if losses > 0 and avg_loss != 0 else 0
            
            # 4. Calculate risk metrics
            max_drawdown = self.drawdown_calc.calculate(outcomes)
            
            # 5. Calculate confidence metrics
            winner_confidences = [o['confidence'] for o in outcomes if o['outcome'] == 'win']
            loser_confidences = [o['confidence'] for o in outcomes if o['outcome'] == 'loss']
            
            avg_confidence_winners = sum(winner_confidences) / len(winner_confidences) if winner_confidences else 0
            avg_confidence_losers = sum(loser_confidences) / len(loser_confidences) if loser_confidences else 0
            
            # Create metrics
            metrics = SignalMetrics(
                signal_type=signal_type,
                total_signals=total,
                winning_signals=wins,
                losing_signals=losses,
                breakeven_signals=breakeven,
                win_rate=wins / total if total > 0 else 0,
                loss_rate=losses / total if total > 0 else 0,
                total_pnl=total_pnl,
                avg_win=avg_win,
                avg_loss=avg_loss,
                profit_factor=profit_factor,
                max_drawdown=max_drawdown,
                avg_confidence_winners=avg_confidence_winners,
                avg_confidence_losers=avg_confidence_losers
            )
            
            # Persist
            self.repo.insert_signal_metrics(metrics)
            
            self.metrics.increment("signal_metrics_success")
            self.logger.info("Signal metrics calculated", extra={
                "signal_type": signal_type,
                "win_rate": metrics.win_rate,
                "profit_factor": metrics.profit_factor
            })
            
            return metrics
            
        except Exception as e:
            self.logger.error("Signal metrics calculation failed", extra={
                "signal_type": signal_type,
                "error": str(e)
            })
            self.metrics.increment("signal_metrics_errors")
            return None
    
    def get_overall_metrics(self, period_days: int = 30) -> OverallPerformance | None:
        """
        Get overall system performance metrics.
        
        Combines all signal types into single performance view.
        """
        try:
            self.metrics.increment("overall_metrics_attempts")
            
            # Fetch all outcomes
            outcomes = self.repo.get_all_outcomes(days=period_days)
            
            if not outcomes:
                return None
            
            # Calculate overall metrics
            total = len(outcomes)
            wins = sum(1 for o in outcomes if o['outcome'] == 'win')
            losses = sum(1 for o in outcomes if o['outcome'] == 'loss')
            breakeven = sum(1 for o in outcomes if o['outcome'] == 'breakeven')
            
            total_pnl = sum(o['pnl'] for o in outcomes)
            avg_pnl = total_pnl / total if total > 0 else 0
            
            # Calculate profit factor
            total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
            total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
            profit_factor = total_wins / total_losses if total_losses > 0 else 0
            
            # Calculate drawdown
            max_drawdown = self.drawdown_calc.calculate(outcomes)
            
            # Calculate consecutive losses
            max_consecutive = self._calculate_max_consecutive_losses(outcomes)
            
            # Get per-signal metrics
            signal_types = set(o['signal_type'] for o in outcomes)
            signal_metrics = {}
            for signal_type in signal_types:
                metrics = self.calculate_signal_performance(signal_type, period_days)
                if metrics:
                    signal_metrics[signal_type] = metrics
            
            # Create overall performance
            overall = OverallPerformance(
                total_predictions=total,
                total_outcomes=total,
                total_wins=wins,
                total_losses=losses,
                total_breakeven=breakeven,
                win_rate=wins / total if total > 0 else 0,
                loss_rate=losses / total if total > 0 else 0,
                total_pnl=total_pnl,
                avg_pnl_per_trade=avg_pnl,
                profit_factor=profit_factor,
                max_drawdown=max_drawdown,
                max_consecutive_losses=max_consecutive,
                signal_metrics=signal_metrics,
                period_start=datetime.utcnow() - timedelta(days=period_days),
                period_end=datetime.utcnow()
            )
            
            self.metrics.increment("overall_metrics_success")
            return overall
            
        except Exception as e:
            self.logger.error("Overall metrics calculation failed", extra={
                "error": str(e)
            })
            self.metrics.increment("overall_metrics_errors")
            return None
    
    def _determine_outcome(
        self, 
        action: str, 
        entry: float, 
        exit: float
    ) -> OutcomeType:
        """Determine if trade was win/loss/breakeven"""
        pnl = exit - entry if action == 'BUY' else entry - exit
        
        if pnl > 0:
            return OutcomeType.WIN
        elif pnl < 0:
            return OutcomeType.LOSS
        else:
            return OutcomeType.BREAKEVEN
    
    def _calculate_pnl(
        self, 
        action: str, 
        entry: float, 
        exit: float
    ) -> tuple[float, float]:
        """Calculate P&L in dollars and percentage"""
        if action == 'BUY':
            pnl = exit - entry
        else:  # SELL
            pnl = entry - exit
        
        pnl_pct = (pnl / entry) * 100 if entry != 0 else 0
        
        return pnl, pnl_pct
    
    def _calculate_max_consecutive_losses(self, outcomes: list) -> int:
        """Calculate maximum consecutive losses"""
        max_consecutive = 0
        current_consecutive = 0
        
        for outcome in outcomes:
            if outcome['outcome'] == 'loss':
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        return max_consecutive
```

---

## 🔄 Outcome Matcher

```python
class OutcomeMatcher:
    """Matches predictions to actual outcomes"""
    
    def __init__(self, config: dict):
        self.config = config
        self.holding_period_hours = config.get('holding_period_hours', 24)
    
    def match_outcome(
        self, 
        prediction: dict, 
        actual_price: float
    ) -> dict:
        """
        Match prediction to actual outcome.
        
        Returns:
            Dict with outcome, P&L, etc.
        """
        entry_price = prediction['current_price']
        exit_price = actual_price
        
        # Determine outcome
        if prediction['action'] == 'BUY':
            pnl = exit_price - entry_price
        else:  # SELL
            pnl = entry_price - exit_price
        
        pnl_pct = (pnl / entry_price) * 100
        
        # Classify outcome
        if pnl > 0:
            outcome = 'win'
        elif pnl < 0:
            outcome = 'loss'
        else:
            outcome = 'breakeven'
        
        return {
            'outcome': outcome,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'entry_price': entry_price,
            'exit_price': exit_price
        }
```

---

## 📈 Metrics Calculator

```python
class MetricsCalculator:
    """Calculates performance metrics"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def calculate_win_rate(self, outcomes: list) -> float:
        """Calculate win rate (0-1)"""
        if not outcomes:
            return 0
        
        wins = sum(1 for o in outcomes if o['outcome'] == 'win')
        return wins / len(outcomes)
    
    def calculate_profit_factor(self, outcomes: list) -> float:
        """
        Calculate profit factor.
        
        Formula: Total Wins / Total Losses
        
        Example:
        Total wins: $1000
        Total losses: $500
        Profit factor: 1000 / 500 = 2.0
        """
        if not outcomes:
            return 0
        
        total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
        total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
        
        if total_losses == 0:
            return 0
        
        return total_wins / total_losses
    
    def calculate_sharpe_ratio(self, outcomes: list) -> float | None:
        """
        Calculate Sharpe ratio.
        
        Measures risk-adjusted returns.
        """
        if len(outcomes) < 2:
            return None
        
        pnls = [o['pnl'] for o in outcomes]
        
        # Calculate mean and std dev
        mean_pnl = sum(pnls) / len(pnls)
        variance = sum((p - mean_pnl) ** 2 for p in pnls) / len(pnls)
        std_dev = variance ** 0.5
        
        if std_dev == 0:
            return None
        
        # Sharpe ratio (assuming 0% risk-free rate)
        sharpe = mean_pnl / std_dev
        
        return sharpe
```

---

## 📉 Drawdown Calculator

```python
class DrawdownCalculator:
    """Calculates drawdown metrics"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def calculate(self, outcomes: list) -> float:
        """
        Calculate maximum drawdown.
        
        Drawdown = Peak to Trough decline
        
        Example:
        Peak: $10,000
        Trough: $8,000
        Drawdown: 20%
        """
        if not outcomes:
            return 0
        
        # Calculate cumulative P&L
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for outcome in outcomes:
            cumulative_pnl += outcome['pnl']
            
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            
            drawdown = peak - cumulative_pnl
            max_drawdown = max(max_drawdown, drawdown)
        
        return max_drawdown
```

---

## ⚙️ Configuration

```yaml
# config/performance_tracking.yaml

tracking:
  holding_period_hours: 24    # Track 24-hour outcomes
  min_outcomes_for_metrics: 10  # Need 10+ trades for metrics

metrics:
  min_profit_factor: 1.5      # Minimum acceptable profit factor
  min_win_rate: 0.40          # Minimum 40% win rate
  max_drawdown_pct: 20        # Maximum 20% drawdown

reporting:
  daily_report: true
  weekly_report: true
  monthly_report: true
  
  report_metrics:
    - win_rate
    - profit_factor
    - max_drawdown
    - sharpe_ratio
    - avg_pnl_per_trade

signal_tracking:
  track_per_signal: true      # Track each signal type separately
  min_signal_trades: 5        # Need 5+ trades per signal

persistence:
  batch_size: 100             # Batch insert outcomes
  retention_days: 365         # Keep 1 year of data
```

---

## 🧪 Testing

```python
def test_outcome_tracking():
    """Test outcome tracking"""
    service = PerformanceTrackingService(config, mock_db)
    
    # Mock prediction
    prediction = {
        'id': 1,
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150,
        'predicted_at': datetime.utcnow()
    }
    
    # Mock actual price (next day)
    mock_db.insert_price(symbol='AAPL', price=155, timestamp=datetime.utcnow() + timedelta(hours=24))
    
    outcome = service.track_prediction_outcome(1)
    
    assert outcome is not None
    assert outcome.outcome == 'win'
    assert outcome.pnl == 5  # 155 - 150

def test_signal_performance():
    """Test signal performance calculation"""
    service = PerformanceTrackingService(config, mock_db)
    
    # Insert test outcomes
    outcomes = [
        {'outcome': 'win', 'pnl': 100, 'signal_type': 'breakout'},
        {'outcome': 'win', 'pnl': 150, 'signal_type': 'breakout'},
        {'outcome': 'loss', 'pnl': -50, 'signal_type': 'breakout'},
    ]
    
    metrics = service.calculate_signal_performance('breakout')
    
    assert metrics.total_signals == 3
    assert metrics.winning_signals == 2
    assert metrics.losing_signals == 1
    assert metrics.win_rate == 2/3

def test_profit_factor():
    """Test profit factor calculation"""
    calculator = MetricsCalculator(config)
    
    outcomes = [
        {'outcome': 'win', 'pnl': 100},
        {'outcome': 'win', 'pnl': 150},
        {'outcome': 'loss', 'pnl': -50},
    ]
    
    profit_factor = calculator.calculate_profit_factor(outcomes)
    
    # (100 + 150) / 50 = 5.0
    assert profit_factor == 5.0

def test_drawdown():
    """Test drawdown calculation"""
    calculator = DrawdownCalculator(config)
    
    outcomes = [
        {'pnl': 100},   # Cumulative: 100
        {'pnl': 50},    # Cumulative: 150 (peak)
        {'pnl': -100},  # Cumulative: 50 (drawdown: 100)
        {'pnl': -50},   # Cumulative: 0 (drawdown: 150)
    ]
    
    max_drawdown = calculator.calculate(outcomes)
    
    assert max_drawdown == 150
```

---

## ✅ Success Criteria

- [ ] Predictions matched to outcomes correctly
- [ ] Metrics calculated accurately
- [ ] Win rate in valid range (0-1)
- [ ] Profit factor calculated correctly
- [ ] Drawdown calculated correctly
- [ ] Per-signal metrics tracked
- [ ] Overall metrics aggregated
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Outcome matcher
- [ ] Metrics calculator
- [ ] Repository implementation

**Phase 2: Advanced (Days 3-4)**
- [ ] Signal metrics calculation
- [ ] Drawdown calculator
- [ ] Overall metrics aggregation
- [ ] Batch processing

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics collection
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Metrics Explained

**Win Rate:** % of trades that made money
- Formula: Wins / Total Trades
- Target: > 40%

**Profit Factor:** Total wins vs total losses
- Formula: Total Wins / Total Losses
- Target: > 1.5

**Max Drawdown:** Largest peak-to-trough decline
- Formula: (Peak - Trough) / Peak
- Target: < 20%

**Sharpe Ratio:** Risk-adjusted returns
- Formula: Mean Return / Std Dev
- Target: > 1.0

---

This specification provides a production-ready performance tracking service that measures system effectiveness.
