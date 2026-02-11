# Explainability Layer Service Specification

## Overview
The Explainability Layer provides transparent reasoning for every prediction, showing how signals combine to produce trading decisions. This enables debugging, validation, and user trust in the autonomous system.

## Service Architecture

```
ExplainabilityService (orchestrator)
├── SignalExplainer (signal contribution breakdown)
├── WeightExplainer (weight values & history)
├── DecisionExplainer (decision reasoning)
├── AuditTrailLogger (decision audit trail)
└── ExplanationRepository (persistence)
```

## Core Components

### 1. SignalExplainer
**Purpose:** Break down how each signal contributed to the final decision

**Interface:**
```python
class SignalExplainer:
    def explain_signal_contribution(
        self, 
        prediction_id: str,
        signal_type: str  # "breakout", "momentum", "volume"
    ) -> SignalContribution:
        """
        Returns:
        - signal_type: str
        - raw_strength: float (0-1)
        - weight: float (current weight)
        - weighted_contribution: float (strength * weight)
        - reasoning: str (why this strength)
        - indicators_used: List[IndicatorBreakdown]
        """
        pass

    def explain_all_signals(
        self,
        prediction_id: str
    ) -> List[SignalContribution]:
        """Get all signal contributions for a prediction"""
        pass

    def get_signal_combination_logic(
        self,
        prediction_id: str
    ) -> CombinationLogic:
        """
        Returns:
        - ensemble_method: str ("weighted_average")
        - weights: Dict[str, float]
        - regime_multiplier: float
        - final_score: float
        - decision: str ("BUY", "SELL", "HOLD")
        """
        pass
```

**Implementation Details:**
- Retrieve signal strengths from signals table
- Get current weights from signal_weights table
- Calculate weighted contributions
- Generate human-readable reasoning for each indicator
- Show regime multiplier application

**Example Output:**
```json
{
  "signal_type": "breakout",
  "raw_strength": 0.78,
  "weight": 0.40,
  "weighted_contribution": 0.312,
  "reasoning": "Price broke above 20-day high with 15% volume increase",
  "indicators_used": [
    {
      "name": "20-day high breakout",
      "value": 0.85,
      "threshold": 0.70,
      "status": "strong"
    },
    {
      "name": "volume confirmation",
      "value": 0.71,
      "threshold": 0.60,
      "status": "confirmed"
    }
  ]
}
```

### 2. WeightExplainer
**Purpose:** Show current weights and their evolution

**Interface:**
```python
class WeightExplainer:
    def get_current_weights(self) -> CurrentWeights:
        """
        Returns:
        - breakout_weight: float
        - momentum_weight: float
        - volume_weight: float
        - timestamp: datetime
        - version: int
        """
        pass

    def get_weight_history(
        self,
        days: int = 30,
        signal_type: Optional[str] = None
    ) -> List[WeightSnapshot]:
        """
        Returns historical weight values for trend analysis
        """
        pass

    def explain_weight_change(
        self,
        signal_type: str,
        from_date: datetime,
        to_date: datetime
    ) -> WeightChangeExplanation:
        """
        Returns:
        - signal_type: str
        - old_weight: float
        - new_weight: float
        - change_reason: str
        - performance_trigger: str (e.g., "win_rate_improved")
        - learning_engine_version: int
        """
        pass

    def get_weight_confidence(
        self,
        signal_type: str
    ) -> WeightConfidence:
        """
        Returns:
        - signal_type: str
        - weight: float
        - confidence_score: float (0-1, based on sample size)
        - samples_used: int
        - last_update: datetime
        """
        pass
```

**Implementation Details:**
- Query signal_weights table for current values
- Track weight history in explainability_weight_history table
- Link weight changes to learning engine updates
- Calculate confidence based on sample size

### 3. DecisionExplainer
**Purpose:** Generate human-readable decision reasoning

**Interface:**
```python
class DecisionExplainer:
    def explain_decision(
        self,
        prediction_id: str
    ) -> DecisionExplanation:
        """
        Returns:
        - decision: str ("BUY", "SELL", "HOLD")
        - confidence: float (0-1)
        - reasoning: str (multi-line explanation)
        - signal_summary: str (which signals voted for/against)
        - risk_factors: List[str]
        - market_context: str
        """
        pass

    def explain_decision_threshold(
        self,
        prediction_id: str
    ) -> ThresholdExplanation:
        """
        Returns:
        - final_score: float
        - buy_threshold: float
        - sell_threshold: float
        - hold_zone: Tuple[float, float]
        - decision_margin: float (how close to threshold)
        """
        pass

    def generate_plain_english_explanation(
        self,
        prediction_id: str
    ) -> str:
        """
        Returns multi-line plain English explanation suitable for logs/UI
        """
        pass
```

**Implementation Details:**
- Combine signal contributions into narrative
- Show which signals agreed/disagreed
- Explain market regime impact
- Highlight risk factors from risk management service
- Generate decision margin (distance from threshold)

**Example Output:**
```
DECISION: BUY (confidence: 0.82)

SIGNAL ANALYSIS:
- Breakout Signal (40% weight): STRONG (0.78)
  Price broke above 20-day high with volume confirmation
  
- Momentum Signal (35% weight): MODERATE (0.62)
  RSI at 58 (neutral), MACD positive but weak
  
- Volume Signal (25% weight): STRONG (0.71)
  Volume 15% above average, sustained for 3 bars

ENSEMBLE SCORE: 0.71 (above BUY threshold of 0.65)

MARKET CONTEXT:
- Regime: Bullish (ADX: 28, SMA: uptrend)
- Regime Multiplier: 1.1x (boosts bullish signals)

RISK ASSESSMENT:
- Stop Loss: $98.50 (2 ATR below entry)
- Reward/Risk: 2.1:1 (acceptable)
- Position Size: 1% of portfolio
- No trade zone violations: None

CONFIDENCE FACTORS:
- All signals aligned: Yes
- Regime supports decision: Yes
- Risk parameters met: Yes
- Recent performance: Good (win rate 62%)
```

### 4. AuditTrailLogger
**Purpose:** Maintain immutable record of all decisions

**Interface:**
```python
class AuditTrailLogger:
    def log_decision(
        self,
        prediction_id: str,
        decision: str,
        explanation: DecisionExplanation,
        signals: List[SignalContribution],
        weights: CurrentWeights,
        risk_validation: RiskValidation
    ) -> AuditEntry:
        """
        Logs complete decision context for audit trail
        """
        pass

    def get_audit_trail(
        self,
        prediction_id: str
    ) -> AuditEntry:
        """Retrieve complete audit trail for a prediction"""
        pass

    def get_audit_trail_by_symbol(
        self,
        symbol: str,
        days: int = 7
    ) -> List[AuditEntry]:
        """Get all decisions for a symbol in time period"""
        pass

    def get_audit_trail_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> List[AuditEntry]:
        """Get all decisions in date range"""
        pass
```

**Implementation Details:**
- Store in explainability_audit_trail table
- Include timestamp, user/system info, all inputs/outputs
- Immutable records (no updates, only inserts)
- Index by prediction_id, symbol, timestamp

**Audit Entry Schema:**
```python
class AuditEntry:
    prediction_id: str
    symbol: str
    timestamp: datetime
    decision: str
    confidence: float
    
    # Signal data
    signals: Dict[str, SignalContribution]
    
    # Weight data
    weights: CurrentWeights
    weight_version: int
    
    # Risk data
    risk_validation: RiskValidation
    position_size: float
    
    # Market context
    market_regime: str
    regime_multiplier: float
    
    # Outcome (filled later)
    outcome: Optional[str]  # "WIN", "LOSS", "PENDING"
    outcome_timestamp: Optional[datetime]
    actual_return: Optional[float]
```

### 5. ExplanationRepository
**Purpose:** Persist and retrieve explanations

**Database Tables:**

```sql
-- Audit trail (immutable)
CREATE TABLE explainability_audit_trail (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(50) UNIQUE NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    decision VARCHAR(10) NOT NULL,
    confidence FLOAT NOT NULL,
    
    -- JSON columns for complex data
    signals_json JSONB NOT NULL,
    weights_json JSONB NOT NULL,
    risk_validation_json JSONB NOT NULL,
    market_context_json JSONB NOT NULL,
    
    -- Outcome (updated later)
    outcome VARCHAR(10),
    outcome_timestamp TIMESTAMP,
    actual_return FLOAT,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_timestamp (symbol, timestamp),
    INDEX idx_prediction_id (prediction_id)
);

-- Weight history (for trend analysis)
CREATE TABLE explainability_weight_history (
    id SERIAL PRIMARY KEY,
    signal_type VARCHAR(20) NOT NULL,
    weight FLOAT NOT NULL,
    version INT NOT NULL,
    change_reason VARCHAR(100),
    performance_trigger VARCHAR(50),
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_signal_timestamp (signal_type, timestamp)
);

-- Signal explanations cache (for quick retrieval)
CREATE TABLE explainability_signal_cache (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(50) UNIQUE NOT NULL,
    signal_type VARCHAR(20) NOT NULL,
    raw_strength FLOAT NOT NULL,
    weight FLOAT NOT NULL,
    weighted_contribution FLOAT NOT NULL,
    reasoning TEXT NOT NULL,
    indicators_json JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_prediction_id (prediction_id)
);
```

## Service Interface

```python
class ExplainabilityService:
    def __init__(self, db_connection, config):
        self.signal_explainer = SignalExplainer(db_connection)
        self.weight_explainer = WeightExplainer(db_connection)
        self.decision_explainer = DecisionExplainer(db_connection)
        self.audit_logger = AuditTrailLogger(db_connection)
        self.repository = ExplanationRepository(db_connection)

    def explain_prediction(
        self,
        prediction_id: str
    ) -> FullExplanation:
        """
        Generate complete explanation for a prediction
        
        Returns:
        - decision: str
        - confidence: float
        - signal_contributions: List[SignalContribution]
        - weights_used: CurrentWeights
        - decision_reasoning: str
        - plain_english: str
        - audit_entry: AuditEntry
        """
        pass

    def log_prediction_decision(
        self,
        prediction_id: str,
        decision: str,
        signals: List[SignalContribution],
        weights: CurrentWeights,
        risk_validation: RiskValidation,
        market_context: dict
    ) -> AuditEntry:
        """Log decision to audit trail"""
        pass

    def update_prediction_outcome(
        self,
        prediction_id: str,
        outcome: str,  # "WIN", "LOSS"
        actual_return: float
    ) -> None:
        """Update audit trail with actual outcome"""
        pass

    def get_explanation_for_ui(
        self,
        prediction_id: str
    ) -> UIExplanation:
        """
        Format explanation for UI display
        
        Returns structured data suitable for frontend rendering
        """
        pass

    def get_metrics(self) -> dict:
        """Service health metrics"""
        pass
```

## Pydantic Models

```python
class IndicatorBreakdown(BaseModel):
    name: str
    value: float
    threshold: float
    status: str  # "strong", "moderate", "weak", "confirmed"

class SignalContribution(BaseModel):
    signal_type: str
    raw_strength: float
    weight: float
    weighted_contribution: float
    reasoning: str
    indicators_used: List[IndicatorBreakdown]

class CurrentWeights(BaseModel):
    breakout_weight: float
    momentum_weight: float
    volume_weight: float
    timestamp: datetime
    version: int

class WeightSnapshot(BaseModel):
    timestamp: datetime
    breakout_weight: float
    momentum_weight: float
    volume_weight: float
    version: int

class WeightChangeExplanation(BaseModel):
    signal_type: str
    old_weight: float
    new_weight: float
    change_reason: str
    performance_trigger: str
    learning_engine_version: int

class WeightConfidence(BaseModel):
    signal_type: str
    weight: float
    confidence_score: float
    samples_used: int
    last_update: datetime

class ThresholdExplanation(BaseModel):
    final_score: float
    buy_threshold: float
    sell_threshold: float
    hold_zone: Tuple[float, float]
    decision_margin: float

class DecisionExplanation(BaseModel):
    decision: str
    confidence: float
    reasoning: str
    signal_summary: str
    risk_factors: List[str]
    market_context: str

class AuditEntry(BaseModel):
    prediction_id: str
    symbol: str
    timestamp: datetime
    decision: str
    confidence: float
    signals: Dict[str, SignalContribution]
    weights: CurrentWeights
    weight_version: int
    risk_validation: dict
    position_size: float
    market_regime: str
    regime_multiplier: float
    outcome: Optional[str] = None
    outcome_timestamp: Optional[datetime] = None
    actual_return: Optional[float] = None

class FullExplanation(BaseModel):
    decision: str
    confidence: float
    signal_contributions: List[SignalContribution]
    weights_used: CurrentWeights
    decision_reasoning: str
    plain_english: str
    audit_entry: AuditEntry

class UIExplanation(BaseModel):
    decision: str
    confidence: float
    confidence_bar: float  # 0-100 for UI
    signal_breakdown: List[dict]  # Simplified for UI
    reasoning_summary: str
    detailed_reasoning: str
    risk_summary: str
    market_context: str
    timestamp: datetime
```

## Configuration

```python
class ExplainabilityConfig:
    # Thresholds for decision explanation
    BUY_THRESHOLD: float = 0.65
    SELL_THRESHOLD: float = 0.35
    HOLD_ZONE: Tuple[float, float] = (0.35, 0.65)
    
    # Confidence calculation
    MIN_SAMPLES_FOR_CONFIDENCE: int = 30
    
    # Audit trail retention
    AUDIT_TRAIL_RETENTION_DAYS: int = 365
    
    # Weight history retention
    WEIGHT_HISTORY_RETENTION_DAYS: int = 90
    
    # Cache settings
    CACHE_EXPLANATIONS: bool = True
    CACHE_TTL_SECONDS: int = 3600
```

## API Endpoints

```python
# GET /api/explanations/{prediction_id}
# Returns: FullExplanation

# GET /api/explanations/{prediction_id}/ui
# Returns: UIExplanation (formatted for frontend)

# GET /api/explanations/{prediction_id}/plain-text
# Returns: str (plain English explanation)

# GET /api/audit-trail/{prediction_id}
# Returns: AuditEntry

# GET /api/audit-trail/symbol/{symbol}?days=7
# Returns: List[AuditEntry]

# GET /api/weights/current
# Returns: CurrentWeights

# GET /api/weights/history?days=30&signal_type=breakout
# Returns: List[WeightSnapshot]

# POST /api/explanations/{prediction_id}/outcome
# Body: {"outcome": "WIN", "actual_return": 0.025}
# Returns: AuditEntry (updated)
```

## Testing Strategy

### Unit Tests
- Signal contribution calculation accuracy
- Weight explanation correctness
- Decision reasoning generation
- Threshold logic
- Plain English generation

### Integration Tests
- End-to-end explanation generation
- Audit trail logging and retrieval
- Weight history tracking
- Outcome updates
- API endpoints

### Test Coverage Target
- >80% code coverage
- All public methods tested
- Edge cases covered (edge signals, extreme weights, etc.)

## Implementation Checklist

- [ ] Create ExplainabilityService class
- [ ] Implement SignalExplainer
- [ ] Implement WeightExplainer
- [ ] Implement DecisionExplainer
- [ ] Implement AuditTrailLogger
- [ ] Implement ExplanationRepository
- [ ] Create database tables
- [ ] Create Pydantic models
- [ ] Implement API endpoints
- [ ] Add configuration management
- [ ] Write unit tests (>80% coverage)
- [ ] Write integration tests
- [ ] Add structured logging
- [ ] Add error handling
- [ ] Add retry logic for DB operations
- [ ] Document API endpoints
- [ ] Performance test (query latency <100ms)

## Performance Considerations

- Cache explanations for 1 hour (most don't change)
- Index audit trail by symbol and timestamp
- Use JSONB for complex data (efficient querying)
- Batch audit trail inserts when possible
- Archive old audit trails (>1 year) to separate table

## Security Considerations

- Audit trail is immutable (no updates/deletes)
- All explanations logged with timestamp
- No sensitive data in plain text explanations
- API endpoints require authentication
- Rate limit explanation requests

## Success Metrics

- Explanation generation latency <100ms
- Audit trail completeness: 100% of predictions logged
- Explanation accuracy: Matches actual signal/weight values
- User satisfaction: Explanations are clear and actionable
- API uptime: >99.9%
