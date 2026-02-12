# 🚀 Sprint 11 - AI Analyzer Service Quick Reference

## 📦 What Was Built

**AI-Assisted Analyzer Service** - Reviews signal performance, detects anomalies, suggests weight adjustments.

## 📁 Files Created (5 total)

```
services/
├── ai_analyzer_models.py          # Pydantic models (40 lines)
├── ai_analyzer_repository.py      # Database operations (171 lines)
├── ai_analyzer_service.py         # Core service (380 lines)
├── test_ai_analyzer.py            # Tests - 22 passing (493 lines)

config/
└── ai_analyzer.yaml               # Configuration (30 lines)
```

## 🎯 Core Components

### **1. TrendAnalyzer**
```python
analyzer = TrendAnalyzer(config)
trend = analyzer.analyze('breakout', metrics)
# Returns: TrendAnalysis with direction, strength, confidence
```

### **2. AnomalyDetector**
```python
detector = AnomalyDetector(config)
anomalies = detector.detect(metrics, trends)
# Returns: List of anomaly descriptions
```

### **3. WeightAdvisor**
```python
advisor = WeightAdvisor(config)
adjustment = advisor.suggest_adjustment('breakout', 0.4, 0.65)
# Returns: Dict with suggested_weight, adjustment, confidence
```

### **4. Recommender**
```python
recommender = Recommender(config)
recommendations = recommender.generate(metrics, trends, anomalies)
# Returns: List of Recommendation objects
```

### **5. AIAnalyzerService**
```python
service = AIAnalyzerService(config, db)

# Main methods
report = service.analyze_performance(days=7)
recommendations = service.get_recommendations(days=7)
trend = service.get_trend_analysis('breakout')
health = service.health_check()
metrics = service.get_metrics()
```

## 📊 Data Models

### **Recommendation**
```python
Recommendation(
    type: RecommendationType,           # INCREASE_WEIGHT, DECREASE_WEIGHT, etc.
    signal_type: str,                   # 'breakout', 'momentum', 'volume_anomaly'
    current_weight: float,              # Current weight (0-1)
    current_performance: float,         # Win rate (0-1)
    suggested_weight: float | None,     # Suggested weight
    reason: str,                        # Human-readable reason
    confidence: float,                  # Confidence (0-1)
    estimated_impact: str               # 'positive', 'neutral', 'negative'
)
```

### **TrendAnalysis**
```python
TrendAnalysis(
    signal_type: str,                   # Signal type
    trend_direction: str,               # 'improving', 'declining', 'stable'
    trend_strength: float,              # Strength (0-1)
    performance_change: float,          # Change percentage
    confidence: float,                  # Confidence (0-1)
    recommendation: str                 # Recommendation text
)
```

### **AnalyzerReport**
```python
AnalyzerReport(
    report_date: datetime,              # Report date
    period_start: datetime,             # Analysis period start
    period_end: datetime,               # Analysis period end
    total_trades: int,                  # Total trades in period
    win_rate: float,                    # Win rate (0-1)
    profit_factor: float,               # Profit factor
    findings: list[str],                # Key findings
    recommendations: list[Recommendation],  # Recommendations
    alerts: list[str],                  # Alerts
    system_health: str                  # 'healthy', 'warning', 'critical'
)
```

## 🔧 Configuration

```yaml
# config/ai_analyzer.yaml

trend_analysis:
  improvement_threshold: 0.05          # 5% improvement
  decline_threshold: -0.05             # 5% decline

weight_adjustment:
  max_increase: 0.05                   # Max 5% increase
  max_decrease: 0.05                   # Max 5% decrease
  min_weight: 0.05                     # Minimum weight
  max_weight: 0.95                     # Maximum weight

anomaly_detection:
  min_win_rate: 0.30                   # Alert if below 30%
  max_win_rate: 0.80                   # Alert if above 80%
  min_profit_factor: 0.50              # Alert if below 0.5
  max_profit_factor: 5.0               # Alert if above 5.0
  max_drawdown: 0.30                   # Alert if above 30%
```

## 🧪 Testing

```bash
# Run all tests
pytest services/test_ai_analyzer.py -v

# Run specific test
pytest services/test_ai_analyzer.py::test_trend_analyzer_improving -v

# Run with coverage
pytest services/test_ai_analyzer.py --cov=services.ai_analyzer_service
```

**Test Results:** 22/22 passing ✅

## 📈 Usage Example

```python
from services.ai_analyzer_service import AIAnalyzerService
from common.database import Database
from common.config import load_config

# Initialize
config = load_config('config/ai_analyzer.yaml')
db = Database()
analyzer = AIAnalyzerService(config, db)

# Run daily analysis
report = analyzer.analyze_performance(days=7)

if report:
    print(f"Win Rate: {report.win_rate:.1%}")
    print(f"Profit Factor: {report.profit_factor:.2f}")
    print(f"System Health: {report.system_health}")
    
    for rec in report.recommendations:
        print(f"- {rec.type}: {rec.reason}")
    
    for alert in report.alerts:
        print(f"⚠️  {alert}")
```

## 🔄 Integration Points

### **Reads From**
- `signal_performance` table
- `predictions` table
- `signal_weights` table

### **Writes To**
- `analyzer_reports` table
- `recommendations` table

### **Called By**
- Scheduler (daily after market close)
- API endpoints
- Dashboard

## 🎯 Key Features

✅ Trend analysis (improving/declining/stable)  
✅ Anomaly detection (6 types)  
✅ Weight adjustment suggestions  
✅ Actionable recommendations  
✅ System health assessment  
✅ Daily report generation  
✅ Audit trail persistence  
✅ Comprehensive error handling  
✅ Structured logging  
✅ Prometheus metrics  

## 📊 Anomalies Detected

1. **Low Win Rate** - Below 30%
2. **High Win Rate** - Above 80% (overfitting)
3. **Low Profit Factor** - Below 0.5
4. **High Profit Factor** - Above 5.0 (data issue)
5. **Rapid Decline** - Signal performance declining rapidly
6. **High Drawdown** - Above 30%

## 🏥 System Health Levels

| Level | Condition |
|-------|-----------|
| **Healthy** | No anomalies, ≤1 alert |
| **Warning** | 1-2 anomalies or 2-3 alerts |
| **Critical** | >2 anomalies or >3 alerts |

## 📝 Recommendation Types

| Type | When | Action |
|------|------|--------|
| **INCREASE_WEIGHT** | Performance improving | Increase weight by 2-5% |
| **DECREASE_WEIGHT** | Performance declining | Decrease weight by 2-5% |
| **INVESTIGATE** | Rapid decline | Review signal logic |
| **MONITOR** | Stable performance | Continue monitoring |
| **ALERT** | Anomaly detected | Immediate attention |

## 🚀 Next Steps

1. **Sprint 12** - Explainability Layer (show reasoning behind predictions)
2. **Sprint 13** - Backtesting & Validation
3. **Sprint 14** - Monitoring & Dashboards (parallel)
4. **Sprint 15** - Analysis Dashboard

## 📚 Related Documentation

- [AI_ANALYZER_SERVICE_SPEC.md](./Docs/AI_ANALYZER_SERVICE_SPEC.md) - Full specification
- [SPRINT_PLAN.md](./Docs/SPRINT_PLAN.md) - Overall sprint plan
- [MODULAR_MONOLITH_ARCHITECTURE.md](./Docs/MODULAR_MONOLITH_ARCHITECTURE.md) - Architecture

## ✅ Quality Checklist

- ✅ 22/22 tests passing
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
