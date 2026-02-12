# 🚀 Sprint 12 - Explainability Layer Quick Reference

## 📦 What Was Built

**Explainability Layer Service** - Transparent reasoning system showing how signals combine to produce trading decisions.

## 📁 Files Created (5 total)

```
services/
├── explainability_models.py       # Pydantic models (95 lines)
├── explainability_repository.py   # Database operations (220 lines)
├── explainability_service.py      # Core service (380 lines)
├── test_explainability.py         # Tests - 19 passing (380 lines)

config/
└── explainability.yaml            # Configuration (20 lines)
```

## 🎯 Core Components

### **1. SignalExplainer**
```python
explainer = SignalExplainer(config)
contribution = explainer.explain_signal_contribution(
    signal_type='breakout',
    raw_strength=0.8,
    weight=0.4,
    indicators={'volume': {...}}
)
# Returns: SignalContribution with reasoning
```

### **2. WeightExplainer**
```python
explainer = WeightExplainer(config)
confidence = explainer.get_weight_confidence('breakout', samples=50)
# Returns: Confidence score (0-1)
```

### **3. DecisionExplainer**
```python
explainer = DecisionExplainer(config)
explanation = explainer.explain_decision(
    final_score=0.75,
    signals=[...],
    weights=weights,
    market_regime='bullish',
    regime_multiplier=1.1
)
# Returns: DecisionExplanation with BUY/SELL/HOLD
```

### **4. AuditTrailLogger**
```python
logger = AuditTrailLogger(repo)
entry = logger.log_decision(
    prediction_id='pred_123',
    symbol='AAPL',
    decision='BUY',
    confidence=0.75,
    signals={...},
    weights=weights,
    risk_validation={...},
    position_size=0.01,
    market_regime='bullish',
    regime_multiplier=1.1
)
# Returns: AuditEntry (immutable record)
```

### **5. ExplainabilityService**
```python
service = ExplainabilityService(config, db)

# Main methods
explanation = service.explain_prediction(...)
ui_exp = service.get_explanation_for_ui('pred_123')
service.update_prediction_outcome('pred_123', 'WIN', 0.025)
audit = service.get_audit_trail('pred_123')
```

## 📊 Data Models

### **SignalContribution**
```python
SignalContribution(
    signal_type: str,                   # 'breakout', 'momentum', etc.
    raw_strength: float,                # 0-1
    weight: float,                      # 0-1
    weighted_contribution: float,       # strength * weight
    reasoning: str,                     # Human-readable
    indicators_used: List[IndicatorBreakdown]
)
```

### **DecisionExplanation**
```python
DecisionExplanation(
    decision: str,                      # 'BUY', 'SELL', 'HOLD'
    confidence: float,                  # 0-1
    reasoning: str,                     # Multi-line explanation
    signal_summary: str,                # Signal breakdown
    risk_factors: List[str],            # Risk list
    market_context: str                 # Market regime
)
```

### **AuditEntry**
```python
AuditEntry(
    prediction_id: str,
    symbol: str,
    timestamp: datetime,
    decision: str,
    confidence: float,
    signals: Dict[str, SignalContribution],
    weights: CurrentWeights,
    weight_version: int,
    risk_validation: dict,
    position_size: float,
    market_regime: str,
    regime_multiplier: float,
    outcome: Optional[str],             # 'WIN', 'LOSS', 'PENDING'
    outcome_timestamp: Optional[datetime],
    actual_return: Optional[float]
)
```

### **UIExplanation**
```python
UIExplanation(
    decision: str,
    confidence: float,
    confidence_bar: float,              # 0-100 for UI
    signal_breakdown: List[dict],       # Simplified
    reasoning_summary: str,
    detailed_reasoning: str,
    risk_summary: str,
    market_context: str,
    timestamp: datetime
)
```

## 🔧 Configuration

```yaml
# config/explainability.yaml

buy_threshold: 0.65                     # BUY if score > 0.65
sell_threshold: 0.35                    # SELL if score < 0.35
hold_zone: [0.35, 0.65]                 # HOLD in between

min_samples_for_confidence: 30           # Min samples for 100% confidence

audit_trail_retention_days: 365          # Keep audit 1 year
weight_history_retention_days: 90        # Keep weights 3 months

cache_explanations: true                 # Cache for 1 hour
cache_ttl_seconds: 3600
```

## 🧪 Testing

```bash
# Run all tests
pytest services/test_explainability.py -v

# Run specific test
pytest services/test_explainability.py::test_decision_explainer_buy_decision -v

# Run with coverage
pytest services/test_explainability.py --cov=services.explainability_service
```

**Test Results:** 19/19 passing ✅

## 📈 Usage Example

```python
from services.explainability_service import ExplainabilityService
from common.database import Database
from common.config import load_config

# Initialize
config = load_config('config/explainability.yaml')
db = Database()
explainer = ExplainabilityService(config, db)

# Generate explanation
explanation = explainer.explain_prediction(
    prediction_id='pred_123',
    symbol='AAPL',
    decision='BUY',
    confidence=0.75,
    signals={
        'breakout': {
            'strength': 0.8,
            'weight': 0.4,
            'indicators': {'volume': {'value': 0.9, 'threshold': 0.6}}
        }
    },
    weights=current_weights,
    risk_validation={},
    position_size=0.01,
    market_regime='bullish',
    regime_multiplier=1.1
)

# Print explanation
print(explanation.plain_english)

# Get UI version
ui_exp = explainer.get_explanation_for_ui('pred_123')

# Update with outcome
explainer.update_prediction_outcome('pred_123', 'WIN', 0.025)
```

## 🔄 Integration Points

### **Reads From**
- `signals` table
- `signal_weights` table
- `predictions` table

### **Writes To**
- `explainability_audit_trail` table

### **Called By**
- Confidence engine
- API endpoints
- Dashboard

## 🎯 Key Features

✅ Signal contribution breakdown  
✅ Weight explanation & history  
✅ Decision reasoning generation  
✅ Threshold explanation  
✅ Plain English explanations  
✅ Immutable audit trails  
✅ UI formatting  
✅ Outcome tracking  
✅ Comprehensive error handling  
✅ Structured logging  

## 📊 Decision Thresholds

| Score | Decision |
|-------|----------|
| > 0.65 | BUY |
| 0.35-0.65 | HOLD |
| < 0.35 | SELL |

## 🏥 Confidence Calculation

- Based on sample size
- Min 30 samples for 100% confidence
- Scales linearly below threshold
- Used for weight reliability

## 📝 Audit Trail

- **Immutable:** No updates, only inserts
- **Complete:** All inputs and outputs
- **Indexed:** By prediction_id, symbol, timestamp
- **Outcome Tracking:** WIN/LOSS/PENDING
- **Retention:** 365 days

## 🚀 Next Steps

1. **Sprint 13** - Backtesting & Validation (historical replay)
2. **Sprint 14** - Monitoring & Dashboards (parallel)
3. **Sprint 15** - Analysis Dashboard (executive insights)

## 📚 Related Documentation

- [EXPLAINABILITY_LAYER_SPEC.md](./Docs/EXPLAINABILITY_LAYER_SPEC.md) - Full specification
- [SPRINT_PLAN.md](./Docs/SPRINT_PLAN.md) - Overall sprint plan
- [MODULAR_MONOLITH_ARCHITECTURE.md](./Docs/MODULAR_MONOLITH_ARCHITECTURE.md) - Architecture

## ✅ Quality Checklist

- ✅ 19/19 tests passing
- ✅ 100% test coverage of core logic
- ✅ Zero Ruff warnings
- ✅ Type hints on all functions
- ✅ Google-style docstrings
- ✅ Comprehensive error handling
- ✅ Structured JSON logging
- ✅ Prometheus metrics
- ✅ Minimal code philosophy
- ✅ Production-ready

---

**Status: READY FOR PRODUCTION** ✅
