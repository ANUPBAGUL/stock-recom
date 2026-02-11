# 🛡️ Risk Management Service - Technical Specification

## 📋 Overview

The Risk Management Service is the final filter before executing trades. It validates predictions against risk criteria and prevents trades that violate risk rules.

**Service Type:** Independent filter/validation module  
**Database Tables Owned:** `risk_metrics`, `trade_log`  
**Database Tables Read:** `predictions`, `market_regime`  
**Critical Role:** Protects capital from catastrophic losses

---

## 🏗️ Architecture

### **File Structure**

```
services/risk_management/
├── __init__.py
├── service.py              # RiskManagementService
├── repository.py           # RiskRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── validators/
│   ├── __init__.py
│   ├── no_trade_zone.py   # Time/volatility zones
│   ├── stop_loss.py       # Stop loss calculation
│   ├── reward_risk.py     # Reward-to-risk ratio
│   └── position_sizing.py # Position size calculation
└── tests/
    ├── test_service.py
    ├── test_validators.py
    └── test_integration.py
```

---

## 📊 Risk Data Models

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskValidation(BaseModel):
    """Risk validation result"""
    is_valid: bool
    risk_level: RiskLevel
    reasons: list[str] = []
    
    # Risk metrics
    position_size: float = 0.0
    stop_loss_price: float | None = None
    take_profit_price: float | None = None
    reward_to_risk_ratio: float | None = None
    
    # Context
    daily_loss_so_far: float = 0.0
    max_daily_loss: float = 0.0
    daily_loss_remaining: float = 0.0

class TradeLog(BaseModel):
    """Log of executed/rejected trades"""
    id: int | None = None
    symbol: str
    prediction_id: int
    action: str  # BUY, SELL, HOLD
    confidence: float
    
    # Risk metrics
    position_size: float
    stop_loss: float | None
    take_profit: float | None
    reward_to_risk: float | None
    
    # Validation
    is_approved: bool
    rejection_reason: str | None
    
    # Execution
    executed_at: datetime | None = None
    entry_price: float | None = None
    exit_price: float | None = None
    pnl: float | None = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## 🎯 Risk Management Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class RiskManagementService(BaseService):
    """
    Validates predictions against risk criteria.
    
    Public Interface:
        - validate_prediction(prediction) -> RiskValidation
        - calculate_position_size(prediction, portfolio) -> float
        - should_trade(prediction, context) -> bool
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: RiskConfig, db: Database):
        super().__init__(config, db)
        self.repo = RiskRepository(db)
        
        # Initialize validators
        self.no_trade_zone = NoTradeZoneValidator(config)
        self.stop_loss_validator = StopLossValidator(config)
        self.reward_risk_validator = RewardRiskValidator(config)
        self.position_sizer = PositionSizer(config)
    
    def validate_prediction(self, prediction: dict) -> RiskValidation:
        """
        Validate prediction against all risk criteria.
        
        Algorithm:
        1. Check no-trade zones
        2. Calculate stop loss
        3. Calculate take profit
        4. Validate reward-to-risk ratio
        5. Calculate position size
        6. Check daily loss limit
        7. Return validation result
        """
        try:
            self.metrics.increment("validations")
            
            reasons = []
            is_valid = True
            risk_level = RiskLevel.LOW
            
            # 1. Check no-trade zones
            if self.no_trade_zone.is_in_no_trade_zone(prediction):
                reasons.append("In no-trade zone")
                is_valid = False
                risk_level = RiskLevel.CRITICAL
            
            # 2. Calculate stop loss
            stop_loss = self.stop_loss_validator.calculate(prediction)
            if stop_loss is None:
                reasons.append("Cannot calculate stop loss")
                is_valid = False
            
            # 3. Calculate take profit
            take_profit = self._calculate_take_profit(prediction, stop_loss)
            
            # 4. Validate reward-to-risk ratio
            if stop_loss and take_profit:
                reward_to_risk = self.reward_risk_validator.calculate(
                    entry=prediction['current_price'],
                    stop_loss=stop_loss,
                    take_profit=take_profit
                )
                
                if reward_to_risk < self.config.min_reward_to_risk:
                    reasons.append(
                        f"Reward-to-risk {reward_to_risk:.2f} < "
                        f"minimum {self.config.min_reward_to_risk}"
                    )
                    is_valid = False
                    risk_level = RiskLevel.HIGH
            else:
                reward_to_risk = None
            
            # 5. Calculate position size
            position_size = self.position_sizer.calculate(
                prediction=prediction,
                stop_loss=stop_loss
            )
            
            # 6. Check daily loss limit
            daily_loss = self.repo.get_daily_loss()
            daily_loss_remaining = self.config.max_daily_loss - daily_loss
            
            if daily_loss_remaining <= 0:
                reasons.append("Daily loss limit reached")
                is_valid = False
                risk_level = RiskLevel.CRITICAL
            
            # 7. Check if position size exceeds remaining daily loss
            potential_loss = position_size * abs(
                prediction['current_price'] - stop_loss
            )
            
            if potential_loss > daily_loss_remaining:
                reasons.append(
                    f"Potential loss ${potential_loss:.2f} > "
                    f"remaining daily loss ${daily_loss_remaining:.2f}"
                )
                is_valid = False
                risk_level = RiskLevel.HIGH
            
            # Create validation result
            validation = RiskValidation(
                is_valid=is_valid,
                risk_level=risk_level,
                reasons=reasons,
                position_size=position_size,
                stop_loss_price=stop_loss,
                take_profit_price=take_profit,
                reward_to_risk_ratio=reward_to_risk,
                daily_loss_so_far=daily_loss,
                max_daily_loss=self.config.max_daily_loss,
                daily_loss_remaining=daily_loss_remaining
            )
            
            # Log validation
            self._log_validation(prediction, validation)
            
            if is_valid:
                self.metrics.increment("validations_passed")
            else:
                self.metrics.increment("validations_rejected")
            
            self.logger.info("Prediction validated", extra={
                "symbol": prediction['symbol'],
                "is_valid": is_valid,
                "risk_level": risk_level,
                "position_size": position_size
            })
            
            return validation
            
        except Exception as e:
            self.logger.error("Validation failed", extra={
                "error": str(e)
            })
            self.metrics.increment("validation_errors")
            raise
    
    def should_trade(self, prediction: dict, context: dict = None) -> bool:
        """
        Quick check if trade should be executed.
        
        Returns:
            True if trade passes all risk checks
        """
        validation = self.validate_prediction(prediction)
        return validation.is_valid
    
    def calculate_position_size(
        self, 
        prediction: dict, 
        portfolio_value: float
    ) -> float:
        """
        Calculate position size based on risk.
        
        Uses Kelly Criterion or fixed % risk approach.
        """
        return self.position_sizer.calculate(
            prediction=prediction,
            portfolio_value=portfolio_value
        )
    
    def _calculate_take_profit(
        self, 
        prediction: dict, 
        stop_loss: float
    ) -> float | None:
        """Calculate take profit based on reward-to-risk ratio"""
        if stop_loss is None:
            return None
        
        current_price = prediction['current_price']
        stop_loss_distance = abs(current_price - stop_loss)
        
        # Use configured reward-to-risk ratio
        target_ratio = self.config.target_reward_to_risk
        
        if prediction['action'] == 'BUY':
            take_profit = current_price + (stop_loss_distance * target_ratio)
        else:  # SELL
            take_profit = current_price - (stop_loss_distance * target_ratio)
        
        return take_profit
    
    def _log_validation(self, prediction: dict, validation: RiskValidation):
        """Log validation to database"""
        self.repo.insert_trade_log(TradeLog(
            symbol=prediction['symbol'],
            prediction_id=prediction.get('id'),
            action=prediction['action'],
            confidence=prediction['confidence'],
            position_size=validation.position_size,
            stop_loss=validation.stop_loss_price,
            take_profit=validation.take_profit_price,
            reward_to_risk=validation.reward_to_risk_ratio,
            is_approved=validation.is_valid,
            rejection_reason='; '.join(validation.reasons) if validation.reasons else None
        ))
```

---

## 🚫 No-Trade Zone Validator

```python
class NoTradeZoneValidator:
    """Validates no-trade zones"""
    
    def __init__(self, config: dict):
        self.config = config
        self.market_open_hour = config.get('market_open_hour', 9)
        self.market_close_hour = config.get('market_close_hour', 16)
        self.opening_minutes = config.get('opening_minutes', 30)
        self.closing_minutes = config.get('closing_minutes', 30)
    
    def is_in_no_trade_zone(self, prediction: dict) -> bool:
        """
        Check if current time is in no-trade zone.
        
        No-trade zones:
        1. Before market open
        2. First 30 minutes (opening volatility)
        3. Last 30 minutes (closing volatility)
        4. After market close
        5. Weekends/holidays
        6. High volatility periods
        """
        from datetime import datetime
        
        now = datetime.now()
        
        # Check if market is open
        if not self._is_market_open(now):
            return True
        
        # Check opening zone
        market_open = now.replace(hour=self.market_open_hour, minute=0, second=0)
        opening_end = market_open + timedelta(minutes=self.opening_minutes)
        if now < opening_end:
            return True
        
        # Check closing zone
        market_close = now.replace(hour=self.market_close_hour, minute=0, second=0)
        closing_start = market_close - timedelta(minutes=self.closing_minutes)
        if now > closing_start:
            return True
        
        # Check high volatility
        if self._is_high_volatility():
            return True
        
        return False
    
    def _is_market_open(self, dt: datetime) -> bool:
        """Check if market is open"""
        # US market: Mon-Fri, 9:30 AM - 4:00 PM EST
        if dt.weekday() >= 5:  # Weekend
            return False
        
        hour = dt.hour
        return self.market_open_hour <= hour < self.market_close_hour
    
    def _is_high_volatility(self) -> bool:
        """Check if volatility is too high"""
        # Get current market volatility (VIX or similar)
        # For now, simple threshold
        vix = self._get_vix()
        return vix > self.config.get('max_vix', 30)
    
    def _get_vix(self) -> float:
        """Get current VIX value"""
        # In real implementation, fetch from data source
        return 20.0  # Placeholder
```

---

## 🛑 Stop Loss Validator

```python
class StopLossValidator:
    """Calculates stop loss levels"""
    
    def __init__(self, config: dict):
        self.config = config
        self.atr_multiplier = config.get('atr_multiplier', 2.0)
        self.min_stop_loss_pct = config.get('min_stop_loss_pct', 0.5)
        self.max_stop_loss_pct = config.get('max_stop_loss_pct', 5.0)
    
    def calculate(self, prediction: dict) -> float | None:
        """
        Calculate stop loss level.
        
        Methods:
        1. ATR-based (2x ATR from entry)
        2. Percentage-based (2% from entry)
        3. Support/resistance-based
        """
        current_price = prediction['current_price']
        
        # Method 1: ATR-based
        atr = prediction.get('atr')
        if atr:
            stop_loss_distance = atr * self.atr_multiplier
        else:
            # Method 2: Percentage-based
            stop_loss_pct = self.config.get('default_stop_loss_pct', 2.0)
            stop_loss_distance = current_price * (stop_loss_pct / 100)
        
        # Calculate stop loss based on direction
        if prediction['action'] == 'BUY':
            stop_loss = current_price - stop_loss_distance
        else:  # SELL
            stop_loss = current_price + stop_loss_distance
        
        # Validate stop loss distance
        stop_loss_pct = abs(stop_loss - current_price) / current_price * 100
        
        if stop_loss_pct < self.min_stop_loss_pct:
            # Stop loss too tight
            return None
        
        if stop_loss_pct > self.max_stop_loss_pct:
            # Stop loss too wide
            return None
        
        return stop_loss
```

---

## 📊 Reward-to-Risk Validator

```python
class RewardRiskValidator:
    """Validates reward-to-risk ratio"""
    
    def __init__(self, config: dict):
        self.config = config
        self.min_ratio = config.get('min_reward_to_risk', 1.5)
    
    def calculate(
        self, 
        entry: float, 
        stop_loss: float, 
        take_profit: float
    ) -> float:
        """
        Calculate reward-to-risk ratio.
        
        Formula:
        R:R = (Take Profit - Entry) / (Entry - Stop Loss)
        
        Example:
        Entry: $100
        Stop Loss: $95 (risk = $5)
        Take Profit: $110 (reward = $10)
        R:R = 10 / 5 = 2.0
        """
        risk = abs(entry - stop_loss)
        reward = abs(take_profit - entry)
        
        if risk == 0:
            return 0
        
        return reward / risk
```

---

## 📏 Position Sizer

```python
class PositionSizer:
    """Calculates position size"""
    
    def __init__(self, config: dict):
        self.config = config
        self.risk_per_trade = config.get('risk_per_trade_pct', 1.0)  # 1% of portfolio
    
    def calculate(
        self, 
        prediction: dict, 
        stop_loss: float | None = None,
        portfolio_value: float = 10000
    ) -> float:
        """
        Calculate position size using fixed % risk method.
        
        Algorithm:
        1. Calculate risk per trade (1% of portfolio)
        2. Calculate distance to stop loss
        3. Position size = Risk / Distance
        
        Example:
        Portfolio: $10,000
        Risk per trade: 1% = $100
        Entry: $100
        Stop Loss: $95 (distance = $5)
        Position size = $100 / $5 = 20 shares
        """
        if stop_loss is None:
            # Use default stop loss
            stop_loss_pct = self.config.get('default_stop_loss_pct', 2.0)
            stop_loss = prediction['current_price'] * (1 - stop_loss_pct / 100)
        
        # Calculate risk amount
        risk_amount = portfolio_value * (self.risk_per_trade / 100)
        
        # Calculate distance to stop loss
        distance = abs(prediction['current_price'] - stop_loss)
        
        if distance == 0:
            return 0
        
        # Calculate position size
        position_size = risk_amount / distance
        
        # Apply max position size limit
        max_position_pct = self.config.get('max_position_pct', 5.0)
        max_position_value = portfolio_value * (max_position_pct / 100)
        max_position_size = max_position_value / prediction['current_price']
        
        position_size = min(position_size, max_position_size)
        
        return position_size
```

---

## ⚙️ Configuration

```yaml
# config/risk_management.yaml

# Stop loss configuration
stop_loss:
  atr_multiplier: 2.0        # 2x ATR
  default_stop_loss_pct: 2.0 # 2% from entry
  min_stop_loss_pct: 0.5     # Minimum 0.5%
  max_stop_loss_pct: 5.0     # Maximum 5%

# Reward-to-risk configuration
reward_risk:
  min_reward_to_risk: 1.5    # Minimum 1.5:1
  target_reward_to_risk: 2.0 # Target 2:1

# Position sizing
position_sizing:
  risk_per_trade_pct: 1.0    # Risk 1% per trade
  max_position_pct: 5.0      # Max 5% of portfolio per trade
  kelly_criterion: false     # Use Kelly or fixed %

# Daily loss limits
daily_limits:
  max_daily_loss_pct: 2.0    # Stop trading after 2% loss
  max_daily_loss_usd: 200    # Or $200 loss

# No-trade zones
no_trade_zones:
  market_open_hour: 9        # 9:30 AM EST
  market_close_hour: 16      # 4:00 PM EST
  opening_minutes: 30        # First 30 minutes
  closing_minutes: 30        # Last 30 minutes
  max_vix: 30                # Don't trade if VIX > 30

# Trade restrictions
restrictions:
  min_confidence: 0.60       # Minimum confidence to trade
  max_trades_per_day: 10     # Maximum trades per day
  min_time_between_trades: 5 # Minutes between trades
```

---

## 🧪 Testing

```python
def test_no_trade_zone():
    """Test no-trade zone detection"""
    validator = NoTradeZoneValidator(config)
    
    # Before market open
    prediction = {'current_price': 100}
    assert validator.is_in_no_trade_zone(prediction) == True
    
    # During market hours
    # (would need to mock time)

def test_stop_loss_calculation():
    """Test stop loss calculation"""
    validator = StopLossValidator(config)
    
    prediction = {
        'action': 'BUY',
        'current_price': 100,
        'atr': 2.0
    }
    
    stop_loss = validator.calculate(prediction)
    
    # Should be 100 - (2.0 * 2.0) = 96
    assert stop_loss == 96.0

def test_reward_risk_ratio():
    """Test reward-to-risk calculation"""
    validator = RewardRiskValidator(config)
    
    ratio = validator.calculate(
        entry=100,
        stop_loss=95,
        take_profit=110
    )
    
    # (110 - 100) / (100 - 95) = 10 / 5 = 2.0
    assert ratio == 2.0

def test_position_sizing():
    """Test position size calculation"""
    sizer = PositionSizer(config)
    
    prediction = {
        'action': 'BUY',
        'current_price': 100
    }
    
    position_size = sizer.calculate(
        prediction=prediction,
        stop_loss=95,
        portfolio_value=10000
    )
    
    # Risk: $100 (1% of $10k)
    # Distance: $5
    # Position: 100 / 5 = 20 shares
    assert position_size == 20

def test_prediction_validation():
    """Test full prediction validation"""
    service = RiskManagementService(config, mock_db)
    
    prediction = {
        'symbol': 'AAPL',
        'action': 'BUY',
        'confidence': 0.75,
        'current_price': 150
    }
    
    validation = service.validate_prediction(prediction)
    
    assert validation.is_valid == True
    assert validation.position_size > 0
    assert validation.stop_loss_price is not None
    assert validation.take_profit_price is not None
```

---

## ✅ Success Criteria

- [ ] No-trade zones respected
- [ ] Stop loss calculated correctly
- [ ] Reward-to-risk ratio enforced
- [ ] High volatility trades filtered
- [ ] Position sizing accurate
- [ ] Daily loss limit enforced
- [ ] All validations working
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Stop loss validator
- [ ] Reward-risk validator
- [ ] Position sizer
- [ ] Repository implementation

**Phase 2: Advanced (Days 3-4)**
- [ ] No-trade zone validator
- [ ] Daily loss tracking
- [ ] Trade logging
- [ ] Metrics collection

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Design Decisions

1. **Defense First** - Reject trades that violate rules
2. **Multiple Validators** - Each rule is independent
3. **Clear Reasons** - Every rejection has a reason
4. **Configurable** - All thresholds configurable
5. **Logged** - Every decision logged for analysis

---

This specification provides a production-ready risk management service that protects your capital.
