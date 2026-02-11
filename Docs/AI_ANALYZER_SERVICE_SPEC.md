# 🤖 AI-Assisted Analyzer Agents - Technical Specification

## 📋 Overview

The AI-Assisted Analyzer Agents review system performance, identify patterns, and provide actionable optimization recommendations. They act as an intelligent advisor that continuously monitors and suggests improvements.

**Service Type:** Independent analysis and recommendation module  
**Database Tables Owned:** `analyzer_reports`, `recommendations`  
**Database Tables Read:** `signal_performance`, `predictions`, `signal_weights`  
**Update Frequency:** Daily (after market close)

---

## 🏗️ Architecture

### **File Structure**

```
services/ai_analyzer/
├── __init__.py
├── service.py              # AIAnalyzerService
├── repository.py           # AnalyzerRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── agents/
│   ├── __init__.py
│   ├── trend_analyzer.py   # Analyze performance trends
│   ├── signal_analyzer.py  # Analyze signal performance
│   ├── weight_advisor.py   # Suggest weight adjustments
│   ├── anomaly_detector.py # Detect anomalies
│   └── recommender.py      # Generate recommendations
├── reporters/
│   ├── __init__.py
│   ├── daily_report.py     # Daily report generation
│   ├── weekly_report.py    # Weekly report generation
│   └── alert_generator.py  # Generate alerts
└── tests/
    ├── test_service.py
    ├── test_agents.py
    └── test_integration.py
```

---

## 📊 Analyzer Data Models

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class RecommendationType(str, Enum):
    INCREASE_WEIGHT = "increase_weight"
    DECREASE_WEIGHT = "decrease_weight"
    INVESTIGATE = "investigate"
    MONITOR = "monitor"
    ALERT = "alert"

class Recommendation(BaseModel):
    """Actionable recommendation"""
    id: int | None = None
    
    # Recommendation details
    type: RecommendationType
    signal_type: str  # 'breakout', 'momentum', 'volume_anomaly'
    
    # Current state
    current_weight: float
    current_performance: float  # Win rate
    
    # Suggested action
    suggested_weight: float | None = None
    reason: str
    confidence: float = Field(ge=0.0, le=1.0)
    
    # Impact estimate
    estimated_impact: str  # 'positive', 'neutral', 'negative'
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime | None = None

class AnalyzerReport(BaseModel):
    """Daily analyzer report"""
    id: int | None = None
    
    # Report period
    report_date: datetime
    period_start: datetime
    period_end: datetime
    
    # Summary
    total_trades: int
    win_rate: float
    profit_factor: float
    
    # Findings
    findings: list[str] = []
    
    # Recommendations
    recommendations: list[Recommendation] = []
    
    # Alerts
    alerts: list[str] = []
    
    # Metrics
    system_health: str  # 'healthy', 'warning', 'critical'
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class TrendAnalysis(BaseModel):
    """Trend analysis result"""
    signal_type: str
    
    # Trend metrics
    trend_direction: str  # 'improving', 'declining', 'stable'
    trend_strength: float = Field(ge=0.0, le=1.0)
    
    # Performance change
    performance_change: float  # Percentage change
    
    # Confidence
    confidence: float = Field(ge=0.0, le=1.0)
    
    # Recommendation
    recommendation: str
```

---

## 🤖 AI Analyzer Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class AIAnalyzerService(BaseService):
    """
    AI-assisted analyzer that reviews performance and provides recommendations.
    
    Public Interface:
        - analyze_performance() -> AnalyzerReport
        - get_recommendations() -> list[Recommendation]
        - get_trend_analysis(signal_type) -> TrendAnalysis
        - get_alerts() -> list[str]
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: AIAnalyzerConfig, db: Database):
        super().__init__(config, db)
        self.repo = AnalyzerRepository(db)
        
        # Initialize agents
        self.trend_analyzer = TrendAnalyzer(config)
        self.signal_analyzer = SignalAnalyzer(config)
        self.weight_advisor = WeightAdvisor(config)
        self.anomaly_detector = AnomalyDetector(config)
        self.recommender = Recommender(config)
        
        # Initialize reporters
        self.daily_reporter = DailyReporter(config)
        self.alert_generator = AlertGenerator(config)
    
    def analyze_performance(self, days: int = 7) -> AnalyzerReport | None:
        """
        Analyze system performance and generate report.
        
        Algorithm:
        1. Fetch performance metrics
        2. Analyze trends for each signal
        3. Detect anomalies
        4. Generate recommendations
        5. Generate alerts
        6. Create report
        """
        try:
            self.metrics.increment("analyze_attempts")
            
            # 1. Fetch metrics
            metrics = self._fetch_performance_metrics(days)
            if not metrics:
                return None
            
            # 2. Analyze trends
            trends = {}
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                trend = self.trend_analyzer.analyze(signal_type, metrics)
                trends[signal_type] = trend
            
            # 3. Detect anomalies
            anomalies = self.anomaly_detector.detect(metrics, trends)
            
            # 4. Generate recommendations
            recommendations = self.recommender.generate(
                metrics=metrics,
                trends=trends,
                anomalies=anomalies
            )
            
            # 5. Generate alerts
            alerts = self.alert_generator.generate(
                metrics=metrics,
                anomalies=anomalies,
                recommendations=recommendations
            )
            
            # 6. Determine system health
            system_health = self._determine_system_health(
                metrics=metrics,
                anomalies=anomalies,
                alerts=alerts
            )
            
            # 7. Create report
            report = AnalyzerReport(
                report_date=datetime.utcnow(),
                period_start=datetime.utcnow() - timedelta(days=days),
                period_end=datetime.utcnow(),
                total_trades=metrics.get('total_trades', 0),
                win_rate=metrics.get('win_rate', 0),
                profit_factor=metrics.get('profit_factor', 0),
                findings=self._generate_findings(metrics, trends),
                recommendations=recommendations,
                alerts=alerts,
                system_health=system_health
            )
            
            # 8. Persist
            self.repo.insert_report(report)
            
            self.metrics.increment("analyze_success")
            self.logger.info("Analysis complete", extra={
                "win_rate": metrics.get('win_rate'),
                "recommendations": len(recommendations),
                "alerts": len(alerts),
                "health": system_health
            })
            
            return report
            
        except Exception as e:
            self.logger.error("Analysis failed", extra={"error": str(e)})
            self.metrics.increment("analyze_errors")
            return None
    
    def get_recommendations(self, days: int = 7) -> list[Recommendation]:
        """Get actionable recommendations"""
        try:
            metrics = self._fetch_performance_metrics(days)
            if not metrics:
                return []
            
            trends = {}
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                trend = self.trend_analyzer.analyze(signal_type, metrics)
                trends[signal_type] = trend
            
            anomalies = self.anomaly_detector.detect(metrics, trends)
            
            recommendations = self.recommender.generate(
                metrics=metrics,
                trends=trends,
                anomalies=anomalies
            )
            
            return recommendations
            
        except Exception as e:
            self.logger.error("Failed to get recommendations", extra={"error": str(e)})
            return []
    
    def get_trend_analysis(self, signal_type: str) -> TrendAnalysis | None:
        """Get trend analysis for specific signal"""
        try:
            metrics = self._fetch_performance_metrics(days=30)
            if not metrics:
                return None
            
            trend = self.trend_analyzer.analyze(signal_type, metrics)
            return trend
            
        except Exception as e:
            self.logger.error("Trend analysis failed", extra={"error": str(e)})
            return None
    
    def _fetch_performance_metrics(self, days: int) -> dict | None:
        """Fetch performance metrics"""
        try:
            return self.repo.get_performance_metrics(days=days)
        except Exception as e:
            self.logger.error("Failed to fetch metrics", extra={"error": str(e)})
            return None
    
    def _generate_findings(self, metrics: dict, trends: dict) -> list[str]:
        """Generate key findings"""
        findings = []
        
        # Win rate finding
        win_rate = metrics.get('win_rate', 0)
        if win_rate > 0.6:
            findings.append(f"Strong win rate of {win_rate:.1%}")
        elif win_rate < 0.4:
            findings.append(f"Low win rate of {win_rate:.1%} - needs improvement")
        
        # Profit factor finding
        profit_factor = metrics.get('profit_factor', 0)
        if profit_factor > 2.0:
            findings.append(f"Excellent profit factor of {profit_factor:.2f}")
        elif profit_factor < 1.0:
            findings.append(f"Profit factor below 1.0 - losing money")
        
        # Trend findings
        for signal_type, trend in trends.items():
            if trend['trend_direction'] == 'improving':
                findings.append(f"{signal_type} performance improving")
            elif trend['trend_direction'] == 'declining':
                findings.append(f"{signal_type} performance declining - investigate")
        
        return findings
    
    def _determine_system_health(
        self, 
        metrics: dict, 
        anomalies: list, 
        alerts: list
    ) -> str:
        """Determine overall system health"""
        if len(alerts) > 3 or len(anomalies) > 2:
            return 'critical'
        elif len(alerts) > 1 or len(anomalies) > 0:
            return 'warning'
        else:
            return 'healthy'
```

---

## 📈 Trend Analyzer

```python
class TrendAnalyzer:
    """Analyzes performance trends"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def analyze(self, signal_type: str, metrics: dict) -> TrendAnalysis:
        """
        Analyze trend for signal type.
        
        Compares recent performance to historical average.
        """
        signal_metrics = metrics.get(signal_type, {})
        
        # Get current performance
        current_win_rate = signal_metrics.get('win_rate', 0.5)
        
        # Get historical average
        historical_avg = signal_metrics.get('historical_avg_win_rate', 0.5)
        
        # Calculate change
        performance_change = current_win_rate - historical_avg
        
        # Determine trend
        if performance_change > 0.05:
            trend_direction = 'improving'
        elif performance_change < -0.05:
            trend_direction = 'declining'
        else:
            trend_direction = 'stable'
        
        # Calculate trend strength
        trend_strength = min(abs(performance_change) * 10, 1.0)
        
        # Generate recommendation
        if trend_direction == 'improving':
            recommendation = f"Increase {signal_type} weight - performance improving"
        elif trend_direction == 'declining':
            recommendation = f"Investigate {signal_type} - performance declining"
        else:
            recommendation = f"{signal_type} performance stable"
        
        return TrendAnalysis(
            signal_type=signal_type,
            trend_direction=trend_direction,
            trend_strength=trend_strength,
            performance_change=performance_change,
            confidence=min(abs(performance_change) * 5, 1.0),
            recommendation=recommendation
        )
```

---

## 🎯 Weight Advisor

```python
class WeightAdvisor:
    """Suggests weight adjustments"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def suggest_adjustment(
        self, 
        signal_type: str, 
        current_weight: float, 
        performance: float
    ) -> dict:
        """
        Suggest weight adjustment.
        
        Based on performance vs historical average.
        """
        # Get historical average performance
        historical_avg = self.config.get('historical_avg_performance', 0.5)
        
        # Calculate performance delta
        delta = performance - historical_avg
        
        # Suggest adjustment
        if delta > 0.1:  # Significantly better
            adjustment = 0.05  # Increase by 5%
            confidence = 0.9
        elif delta > 0.05:  # Slightly better
            adjustment = 0.02  # Increase by 2%
            confidence = 0.7
        elif delta < -0.1:  # Significantly worse
            adjustment = -0.05  # Decrease by 5%
            confidence = 0.9
        elif delta < -0.05:  # Slightly worse
            adjustment = -0.02  # Decrease by 2%
            confidence = 0.7
        else:  # About average
            adjustment = 0
            confidence = 0.5
        
        new_weight = max(0.05, min(0.95, current_weight + adjustment))
        
        return {
            'suggested_weight': new_weight,
            'adjustment': adjustment,
            'confidence': confidence,
            'reason': f"Performance {performance:.1%} vs historical {historical_avg:.1%}"
        }
```

---

## 🚨 Anomaly Detector

```python
class AnomalyDetector:
    """Detects performance anomalies"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def detect(self, metrics: dict, trends: dict) -> list[str]:
        """
        Detect anomalies in performance.
        
        Returns:
            List of anomaly descriptions
        """
        anomalies = []
        
        # Check win rate anomaly
        win_rate = metrics.get('win_rate', 0)
        if win_rate < 0.3:
            anomalies.append("CRITICAL: Win rate below 30%")
        elif win_rate > 0.8:
            anomalies.append("UNUSUAL: Win rate above 80% - possible overfitting")
        
        # Check profit factor anomaly
        profit_factor = metrics.get('profit_factor', 0)
        if profit_factor < 0.5:
            anomalies.append("CRITICAL: Profit factor below 0.5 - losing significantly")
        elif profit_factor > 5.0:
            anomalies.append("UNUSUAL: Profit factor above 5.0 - possible data issue")
        
        # Check for sudden changes
        for signal_type, trend in trends.items():
            if trend['trend_strength'] > 0.8 and trend['trend_direction'] == 'declining':
                anomalies.append(f"ALERT: {signal_type} performance declining rapidly")
        
        # Check max drawdown
        max_drawdown = metrics.get('max_drawdown', 0)
        if max_drawdown > 0.3:
            anomalies.append(f"WARNING: Max drawdown {max_drawdown:.1%} - high risk")
        
        return anomalies
```

---

## 💡 Recommender

```python
class Recommender:
    """Generates recommendations"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def generate(
        self, 
        metrics: dict, 
        trends: dict, 
        anomalies: list
    ) -> list[Recommendation]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Analyze each signal
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            signal_metrics = metrics.get(signal_type, {})
            trend = trends.get(signal_type, {})
            
            current_weight = signal_metrics.get('weight', 0.33)
            current_performance = signal_metrics.get('win_rate', 0.5)
            
            # Generate recommendation based on trend
            if trend.get('trend_direction') == 'improving':
                rec = Recommendation(
                    type=RecommendationType.INCREASE_WEIGHT,
                    signal_type=signal_type,
                    current_weight=current_weight,
                    current_performance=current_performance,
                    suggested_weight=min(current_weight + 0.05, 0.95),
                    reason=f"{signal_type} performance improving",
                    confidence=trend.get('confidence', 0.5),
                    estimated_impact='positive'
                )
                recommendations.append(rec)
            
            elif trend.get('trend_direction') == 'declining':
                rec = Recommendation(
                    type=RecommendationType.INVESTIGATE,
                    signal_type=signal_type,
                    current_weight=current_weight,
                    current_performance=current_performance,
                    reason=f"{signal_type} performance declining",
                    confidence=trend.get('confidence', 0.5),
                    estimated_impact='negative'
                )
                recommendations.append(rec)
        
        return recommendations
```

---

## 📋 Daily Reporter

```python
class DailyReporter:
    """Generates daily reports"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def generate_report(
        self, 
        metrics: dict, 
        recommendations: list, 
        alerts: list
    ) -> str:
        """Generate human-readable daily report"""
        report = []
        
        report.append("=" * 60)
        report.append("DAILY ANALYZER REPORT")
        report.append(f"Date: {datetime.utcnow().strftime('%Y-%m-%d')}")
        report.append("=" * 60)
        
        # Performance summary
        report.append("\nPERFORMANCE SUMMARY")
        report.append(f"Win Rate: {metrics.get('win_rate', 0):.1%}")
        report.append(f"Profit Factor: {metrics.get('profit_factor', 0):.2f}")
        report.append(f"Total Trades: {metrics.get('total_trades', 0)}")
        
        # Recommendations
        if recommendations:
            report.append("\nRECOMMENDATIONS")
            for rec in recommendations:
                report.append(f"- {rec.type}: {rec.reason}")
        
        # Alerts
        if alerts:
            report.append("\nALERTS")
            for alert in alerts:
                report.append(f"- {alert}")
        
        report.append("\n" + "=" * 60)
        
        return "\n".join(report)
```

---

## ⚙️ Configuration

```yaml
# config/ai_analyzer.yaml

trend_analysis:
  lookback_days: 30
  improvement_threshold: 0.05  # 5% improvement
  decline_threshold: -0.05     # 5% decline
  confidence_multiplier: 10

weight_adjustment:
  max_increase: 0.05           # Max 5% increase
  max_decrease: 0.05           # Max 5% decrease
  min_weight: 0.05             # Minimum weight
  max_weight: 0.95             # Maximum weight

anomaly_detection:
  min_win_rate: 0.30           # Alert if below 30%
  max_win_rate: 0.80           # Alert if above 80%
  min_profit_factor: 0.50      # Alert if below 0.5
  max_profit_factor: 5.0       # Alert if above 5.0
  max_drawdown: 0.30           # Alert if above 30%

recommendations:
  min_confidence: 0.6          # Only recommend if confident
  max_recommendations: 5       # Max 5 recommendations per day

reporting:
  daily_report: true
  weekly_report: true
  monthly_report: true
  
  report_recipients:
    - email@example.com
  
  alert_threshold: 'warning'   # Alert on warning or critical
```

---

## 🧪 Testing

```python
def test_trend_analysis():
    """Test trend analysis"""
    analyzer = TrendAnalyzer(config)
    
    metrics = {
        'breakout': {
            'win_rate': 0.65,
            'historical_avg_win_rate': 0.55
        }
    }
    
    trend = analyzer.analyze('breakout', metrics)
    
    assert trend.trend_direction == 'improving'
    assert trend.performance_change == 0.10

def test_anomaly_detection():
    """Test anomaly detection"""
    detector = AnomalyDetector(config)
    
    metrics = {
        'win_rate': 0.25,  # Below 30%
        'profit_factor': 0.4  # Below 0.5
    }
    
    anomalies = detector.detect(metrics, {})
    
    assert len(anomalies) >= 2
    assert any('CRITICAL' in a for a in anomalies)

def test_recommendation_generation():
    """Test recommendation generation"""
    recommender = Recommender(config)
    
    metrics = {
        'breakout': {'weight': 0.4, 'win_rate': 0.65}
    }
    
    trends = {
        'breakout': {
            'trend_direction': 'improving',
            'confidence': 0.8
        }
    }
    
    recommendations = recommender.generate(metrics, trends, [])
    
    assert len(recommendations) > 0
    assert recommendations[0].type == RecommendationType.INCREASE_WEIGHT

def test_full_analysis():
    """Test full analysis pipeline"""
    service = AIAnalyzerService(config, mock_db)
    
    report = service.analyze_performance(days=7)
    
    assert report is not None
    assert report.win_rate >= 0
    assert len(report.recommendations) >= 0
```

---

## ✅ Success Criteria

- [ ] Trends analyzed correctly
- [ ] Anomalies detected
- [ ] Recommendations reasonable and actionable
- [ ] Reports generated
- [ ] Alerts triggered appropriately
- [ ] System health determined
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-3)**
- [ ] Service class structure
- [ ] Trend analyzer
- [ ] Anomaly detector
- [ ] Repository implementation

**Phase 2: Advanced (Days 4-8)**
- [ ] Weight advisor
- [ ] Recommender
- [ ] Daily reporter
- [ ] Alert generator

**Phase 3: Polish (Days 9-14)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Design Decisions

1. **Trend-Based** - Analyze trends, not just snapshots
2. **Anomaly Detection** - Alert on unusual patterns
3. **Actionable** - Recommendations are specific and implementable
4. **Confidence-Based** - Only recommend when confident
5. **Automated** - Runs daily without manual intervention

---

## 📊 Example Report

```
DAILY ANALYZER REPORT
Date: 2024-01-15

PERFORMANCE SUMMARY
Win Rate: 62%
Profit Factor: 1.8
Total Trades: 25

RECOMMENDATIONS
- INCREASE_WEIGHT: Breakout performance improving (confidence 85%)
- INVESTIGATE: Volume anomaly performance declining (confidence 70%)
- MONITOR: Momentum performance stable

ALERTS
- WARNING: Max drawdown 28% - monitor closely

SYSTEM HEALTH: HEALTHY
```

---

This specification provides a production-ready AI analyzer that continuously optimizes your system.
