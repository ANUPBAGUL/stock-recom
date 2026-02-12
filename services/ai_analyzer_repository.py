"""AI Analyzer repository."""

from datetime import datetime, timedelta
from common.repository import BaseRepository
from services.ai_analyzer_models import AnalyzerReport, Recommendation


class AnalyzerRepository(BaseRepository):
    """Repository for analyzer reports and recommendations."""
    
    def insert_report(self, report: AnalyzerReport) -> int:
        """Insert analyzer report."""
        query = """
            INSERT INTO analyzer_reports 
            (report_date, period_start, period_end, total_trades, win_rate, 
             profit_factor, findings, recommendations, alerts, system_health, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        findings_str = '|'.join(report.findings) if report.findings else ''
        alerts_str = '|'.join(report.alerts) if report.alerts else ''
        
        result = self.db.execute(query, (
            report.report_date,
            report.period_start,
            report.period_end,
            report.total_trades,
            report.win_rate,
            report.profit_factor,
            findings_str,
            len(report.recommendations),
            alerts_str,
            report.system_health,
            report.created_at
        ))
        
        return result[0][0] if result else None
    
    def insert_recommendation(self, recommendation: Recommendation) -> int:
        """Insert recommendation."""
        query = """
            INSERT INTO recommendations
            (type, signal_type, current_weight, current_performance, suggested_weight,
             reason, confidence, estimated_impact, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        result = self.db.execute(query, (
            recommendation.type.value,
            recommendation.signal_type,
            recommendation.current_weight,
            recommendation.current_performance,
            recommendation.suggested_weight,
            recommendation.reason,
            recommendation.confidence,
            recommendation.estimated_impact,
            recommendation.created_at
        ))
        
        return result[0][0] if result else None
    
    def get_performance_metrics(self, days: int = 7) -> dict | None:
        """Get performance metrics for period."""
        query = """
            SELECT 
                total_trades, win_rate, profit_factor, max_drawdown
            FROM signal_performance
            WHERE created_at >= %s
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        result = self.db.execute(query, (
            datetime.utcnow() - timedelta(days=days),
        ))
        
        if result:
            return {
                'total_trades': result[0][0],
                'win_rate': result[0][1],
                'profit_factor': result[0][2],
                'max_drawdown': result[0][3]
            }
        
        return None
    
    def get_signal_performance(self, signal_type: str, days: int = 30) -> dict | None:
        """Get performance for specific signal."""
        query = """
            SELECT 
                signal_type, total_signals, winning_signals, losing_signals,
                win_rate, profit_factor
            FROM signal_performance
            WHERE signal_type = %s AND created_at >= %s
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        result = self.db.execute(query, (
            signal_type,
            datetime.utcnow() - timedelta(days=days)
        ))
        
        if result:
            return {
                'signal_type': result[0][0],
                'total_signals': result[0][1],
                'winning_signals': result[0][2],
                'losing_signals': result[0][3],
                'win_rate': result[0][4],
                'profit_factor': result[0][5]
            }
        
        return None
    
    def get_current_weights(self) -> dict | None:
        """Get current signal weights."""
        query = """
            SELECT 
                breakout_weight, momentum_weight, volume_weight
            FROM signal_weights
            WHERE is_active = true
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        result = self.db.execute(query)
        
        if result:
            return {
                'breakout': result[0][0],
                'momentum': result[0][1],
                'volume_anomaly': result[0][2]
            }
        
        return None
    
    def get_previous_performance(self, days: int = 30) -> dict | None:
        """Get previous period performance."""
        query = """
            SELECT 
                total_trades, win_rate, profit_factor
            FROM signal_performance
            WHERE created_at >= %s
            ORDER BY created_at DESC
            LIMIT 1 OFFSET 1
        """
        
        result = self.db.execute(query, (
            datetime.utcnow() - timedelta(days=days),
        ))
        
        if result:
            return {
                'total_trades': result[0][0],
                'win_rate': result[0][1],
                'profit_factor': result[0][2]
            }
        
        return None
    
    def health_check(self) -> bool:
        """Check repository health."""
        try:
            query = "SELECT 1"
            result = self.db.execute(query)
            return result is not None
        except:
            return False
