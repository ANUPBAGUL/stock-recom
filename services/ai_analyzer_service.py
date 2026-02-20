"""AI Analyzer service."""

from datetime import datetime, timedelta
from common.base_service import BaseService
from services.ai_analyzer_models import (
    AnalyzerReport, Recommendation, RecommendationType, TrendAnalysis
)
from services.ai_analyzer_repository import AnalyzerRepository


class TrendAnalyzer:
    """Analyzes performance trends."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def analyze(self, signal_type: str, metrics: dict) -> TrendAnalysis:
        """Analyze trend for signal type."""
        signal_metrics = metrics.get(signal_type, {})
        
        current_win_rate = signal_metrics.get('win_rate', 0.5)
        historical_avg = signal_metrics.get('historical_avg_win_rate', 0.5)
        
        performance_change = current_win_rate - historical_avg
        
        if performance_change > 0.05:
            trend_direction = 'improving'
        elif performance_change < -0.05:
            trend_direction = 'declining'
        else:
            trend_direction = 'stable'
        
        trend_strength = min(abs(performance_change) * 10, 1.0)
        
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


class AnomalyDetector:
    """Detects performance anomalies."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def detect(self, metrics: dict, trends: dict) -> list[str]:
        """Detect anomalies in performance."""
        anomalies = []
        
        win_rate = metrics.get('win_rate', 0)
        if win_rate < 0.3:
            anomalies.append("CRITICAL: Win rate below 30%")
        elif win_rate > 0.8:
            anomalies.append("UNUSUAL: Win rate above 80% - possible overfitting")
        
        profit_factor = metrics.get('profit_factor', 0)
        if profit_factor < 0.5:
            anomalies.append("CRITICAL: Profit factor below 0.5 - losing significantly")
        elif profit_factor > 5.0:
            anomalies.append("UNUSUAL: Profit factor above 5.0 - possible data issue")
        
        for signal_type, trend in trends.items():
            if trend.trend_strength > 0.8 and trend.trend_direction == 'declining':
                anomalies.append(f"ALERT: {signal_type} performance declining rapidly")
        
        max_drawdown = metrics.get('max_drawdown', 0)
        if max_drawdown > 0.3:
            anomalies.append(f"WARNING: Max drawdown {max_drawdown:.1%} - high risk")
        
        return anomalies


class WeightAdvisor:
    """Suggests weight adjustments."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def suggest_adjustment(
        self,
        signal_type: str,
        current_weight: float,
        performance: float
    ) -> dict:
        """Suggest weight adjustment."""
        historical_avg = self.config.get('historical_avg_performance', 0.5)
        
        delta = performance - historical_avg
        
        if delta > 0.1:
            adjustment = 0.05
            confidence = 0.9
        elif delta > 0.05:
            adjustment = 0.02
            confidence = 0.7
        elif delta < -0.1:
            adjustment = -0.05
            confidence = 0.9
        elif delta < -0.05:
            adjustment = -0.02
            confidence = 0.7
        else:
            adjustment = 0
            confidence = 0.5
        
        new_weight = max(0.05, min(0.95, current_weight + adjustment))
        
        return {
            'suggested_weight': new_weight,
            'adjustment': adjustment,
            'confidence': confidence,
            'reason': f"Performance {performance:.1%} vs historical {historical_avg:.1%}"
        }


class Recommender:
    """Generates recommendations."""
    
    def __init__(self, config: dict):
        self.config = config
        self.weight_advisor = WeightAdvisor(config)
    
    def generate(
        self,
        metrics: dict,
        trends: dict,
        anomalies: list
    ) -> list[Recommendation]:
        """Generate actionable recommendations."""
        recommendations = []
        
        for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
            signal_metrics = metrics.get(signal_type, {})
            trend = trends.get(signal_type, {})
            
            current_weight = signal_metrics.get('weight', 0.33)
            current_performance = signal_metrics.get('win_rate', 0.5)
            
            if trend.trend_direction == 'improving':
                rec = Recommendation(
                    type=RecommendationType.INCREASE_WEIGHT,
                    signal_type=signal_type,
                    current_weight=current_weight,
                    current_performance=current_performance,
                    suggested_weight=min(current_weight + 0.05, 0.95),
                    reason=f"{signal_type} performance improving",
                    confidence=trend.confidence,
                    estimated_impact='positive'
                )
                recommendations.append(rec)
            
            elif trend.trend_direction == 'declining':
                rec = Recommendation(
                    type=RecommendationType.INVESTIGATE,
                    signal_type=signal_type,
                    current_weight=current_weight,
                    current_performance=current_performance,
                    reason=f"{signal_type} performance declining",
                    confidence=trend.confidence,
                    estimated_impact='negative'
                )
                recommendations.append(rec)
        
        return recommendations


class AIAnalyzerService(BaseService):
    """AI-assisted analyzer for performance review and recommendations."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = AnalyzerRepository(db)
        
        self.trend_analyzer = TrendAnalyzer(config)
        self.anomaly_detector = AnomalyDetector(config)
        self.recommender = Recommender(config)
    
    def analyze(self, days: int = 7) -> AnalyzerReport | None:
        """Wrapper for analyze_performance."""
        return self.analyze_performance(days)
    
    def analyze_performance(self, days: int = 7) -> AnalyzerReport | None:
        """Analyze system performance and generate report."""
        try:
            self.metrics.increment("analyze_attempts")
            
            # Fetch metrics
            metrics = self._fetch_performance_metrics(days)
            if not metrics:
                self.logger.warning("No performance metrics found")
                return None
            
            # Analyze trends
            trends = {}
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                trend = self.trend_analyzer.analyze(signal_type, metrics)
                trends[signal_type] = trend
            
            # Detect anomalies
            anomalies = self.anomaly_detector.detect(metrics, trends)
            
            # Generate recommendations
            recommendations = self.recommender.generate(metrics, trends, anomalies)
            
            # Generate alerts
            alerts = self._generate_alerts(metrics, anomalies, recommendations)
            
            # Determine system health
            system_health = self._determine_system_health(metrics, anomalies, alerts)
            
            # Create report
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
            
            # Persist
            self.repo.insert_report(report)
            for rec in recommendations:
                self.repo.insert_recommendation(rec)
            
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
        """Get actionable recommendations."""
        try:
            metrics = self._fetch_performance_metrics(days)
            if not metrics:
                return []
            
            trends = {}
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                trend = self.trend_analyzer.analyze(signal_type, metrics)
                trends[signal_type] = trend
            
            anomalies = self.anomaly_detector.detect(metrics, trends)
            recommendations = self.recommender.generate(metrics, trends, anomalies)
            
            return recommendations
            
        except Exception as e:
            self.logger.error("Failed to get recommendations", extra={"error": str(e)})
            return []
    
    def get_trend_analysis(self, signal_type: str) -> TrendAnalysis | None:
        """Get trend analysis for specific signal."""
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
        """Fetch performance metrics."""
        try:
            metrics = self.repo.get_performance_metrics(days=days)
            if not metrics:
                return None
            
            # Add per-signal metrics
            for signal_type in ['breakout', 'momentum', 'volume_anomaly']:
                signal_perf = self.repo.get_signal_performance(signal_type, days=days)
                if signal_perf:
                    metrics[signal_type] = signal_perf
                else:
                    metrics[signal_type] = {'win_rate': 0.5, 'total_signals': 0}
            
            # Add current weights
            weights = self.repo.get_current_weights()
            if weights:
                for signal_type, weight in weights.items():
                    if signal_type in metrics:
                        metrics[signal_type]['weight'] = weight
            
            return metrics
            
        except Exception as e:
            self.logger.error("Failed to fetch metrics", extra={"error": str(e)})
            return None
    
    def _generate_findings(self, metrics: dict, trends: dict) -> list[str]:
        """Generate key findings."""
        findings = []
        
        win_rate = metrics.get('win_rate', 0)
        if win_rate > 0.6:
            findings.append(f"Strong win rate of {win_rate:.1%}")
        elif win_rate < 0.4:
            findings.append(f"Low win rate of {win_rate:.1%} - needs improvement")
        
        profit_factor = metrics.get('profit_factor', 0)
        if profit_factor > 2.0:
            findings.append(f"Excellent profit factor of {profit_factor:.2f}")
        elif profit_factor < 1.0:
            findings.append(f"Profit factor below 1.0 - losing money")
        
        for signal_type, trend in trends.items():
            if trend.trend_direction == 'improving':
                findings.append(f"{signal_type} performance improving")
            elif trend.trend_direction == 'declining':
                findings.append(f"{signal_type} performance declining - investigate")
        
        return findings
    
    def _generate_alerts(
        self,
        metrics: dict,
        anomalies: list,
        recommendations: list
    ) -> list[str]:
        """Generate alerts."""
        alerts = []
        
        if len(anomalies) > 0:
            alerts.extend(anomalies)
        
        if len(recommendations) > 2:
            alerts.append(f"Multiple recommendations ({len(recommendations)}) - review needed")
        
        return alerts
    
    def _determine_system_health(
        self,
        metrics: dict,
        anomalies: list,
        alerts: list
    ) -> str:
        """Determine overall system health."""
        if len(alerts) > 3 or len(anomalies) > 2:
            return 'critical'
        elif len(alerts) > 1 or len(anomalies) > 0:
            return 'warning'
        else:
            return 'healthy'
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'analyze_attempts': self.metrics.get('analyze_attempts', 0),
            'analyze_success': self.metrics.get('analyze_success', 0),
            'analyze_errors': self.metrics.get('analyze_errors', 0)
        }
