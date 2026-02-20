"""Health check endpoints for ingestion service."""

from datetime import datetime, timezone
from typing import Dict, Any


class HealthCheckEndpoint:
    """Health check endpoints for monitoring."""
    
    def __init__(self, service):
        """Initialize health check endpoint.
        
        Args:
            service: IngestionService instance
        """
        self.service = service
    
    def get_service_health(self) -> Dict[str, Any]:
        """Get overall service health.
        
        Returns:
            Dictionary with service health status
        """
        source_health = self.service.get_source_health()
        
        return {
            'status': 'healthy' if self.service.health_check() else 'unhealthy',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'sources': source_health,
            'metrics': self.service.metrics_handler.get_health_metrics()
        }
    
    def get_source_status(self) -> Dict[str, Any]:
        """Get detailed source status.
        
        Returns:
            Dictionary with per-source status
        """
        health = self.service.get_source_health()
        
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'sources': {
                source: {
                    'healthy': status['healthy'],
                    'circuit_breaker': status['circuit_breaker'],
                    'rate_limit': {
                        'calls': self.service.rate_limiters[source].calls,
                        'period': self.service.rate_limiters[source].period,
                        'tokens': self.service.rate_limiters[source].tokens
                    }
                }
                for source, status in health.items()
            }
        }
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary.
        
        Returns:
            Dictionary with metrics summary
        """
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'metrics': self.service.metrics_handler.get_health_metrics()
        }
    
    def get_circuit_breaker_status(self) -> Dict[str, Any]:
        """Get circuit breaker status for all sources.
        
        Returns:
            Dictionary with circuit breaker status
        """
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'circuit_breakers': {
                source: {
                    'state': 'open' if cb.is_open() else 'closed',
                    'failure_count': cb.failure_count,
                    'failure_threshold': cb.failure_threshold,
                    'timeout': cb.timeout
                }
                for source, cb in self.service.circuit_breakers.items()
            }
        }
    
    def get_rate_limit_status(self) -> Dict[str, Any]:
        """Get rate limit status for all sources.
        
        Returns:
            Dictionary with rate limit status
        """
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'rate_limiters': {
                source: {
                    'calls_allowed': limiter.calls,
                    'period_seconds': limiter.period,
                    'tokens_available': limiter.tokens,
                    'wait_time': limiter.wait_time()
                }
                for source, limiter in self.service.rate_limiters.items()
            }
        }
