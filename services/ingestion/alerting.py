"""Alerting rules for ingestion service."""

from typing import Dict, List, Any
from datetime import datetime, timezone


class AlertingRules:
    """Alerting rules for ingestion service."""
    
    def __init__(self, service):
        """Initialize alerting rules.
        
        Args:
            service: IngestionService instance
        """
        self.service = service
        self.alerts = []
    
    def check_all_alerts(self) -> List[Dict[str, Any]]:
        """Check all alerting rules.
        
        Returns:
            List of active alerts
        """
        self.alerts = []
        
        self._check_source_health()
        self._check_circuit_breakers()
        self._check_rate_limits()
        self._check_error_rates()
        self._check_data_quality()
        
        return self.alerts
    
    def _check_source_health(self):
        """Check if any source is unhealthy."""
        health = self.service.get_source_health()
        
        for source, status in health.items():
            if not status['healthy']:
                self.alerts.append({
                    'severity': 'HIGH',
                    'type': 'SOURCE_UNHEALTHY',
                    'source': source,
                    'message': f'Source {source} is unhealthy',
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })
    
    def _check_circuit_breakers(self):
        """Check if any circuit breaker is open."""
        for source, cb in self.service.circuit_breakers.items():
            if cb.is_open():
                self.alerts.append({
                    'severity': 'MEDIUM',
                    'type': 'CIRCUIT_BREAKER_OPEN',
                    'source': source,
                    'message': f'Circuit breaker open for {source}',
                    'failure_count': cb.failure_count,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })
    
    def _check_rate_limits(self):
        """Check if rate limits are being hit frequently."""
        # This would require tracking rate limit hits over time
        # For now, just check if tokens are low
        for source, limiter in self.service.rate_limiters.items():
            if limiter.tokens < 1:
                self.alerts.append({
                    'severity': 'LOW',
                    'type': 'RATE_LIMIT_APPROACHING',
                    'source': source,
                    'message': f'Rate limit approaching for {source}',
                    'tokens_available': limiter.tokens,
                    'timestamp': datetime.now(timezone.utc).isoformat()
                })
    
    def _check_error_rates(self):
        """Check if error rates are too high."""
        # This would require tracking error rates over time
        # For now, just check if service is healthy
        if not self.service.health_check():
            self.alerts.append({
                'severity': 'HIGH',
                'type': 'SERVICE_UNHEALTHY',
                'message': 'Service health check failed',
                'timestamp': datetime.now(timezone.utc).isoformat()
            })
    
    def _check_data_quality(self):
        """Check data quality metrics."""
        # This would require tracking data quality metrics
        # For now, just a placeholder
        pass
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get currently active alerts.
        
        Returns:
            List of active alerts
        """
        return self.alerts
    
    def get_alerts_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """Get alerts by severity level.
        
        Args:
            severity: Severity level (CRITICAL, HIGH, MEDIUM, LOW)
            
        Returns:
            List of alerts with specified severity
        """
        return [a for a in self.alerts if a['severity'] == severity]
