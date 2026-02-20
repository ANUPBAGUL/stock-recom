"""API routes for ingestion service monitoring."""

from fastapi import APIRouter, HTTPException
from typing import Dict, Any

router = APIRouter(prefix="/api/ingestion", tags=["ingestion"])


@router.get("/health")
async def get_health(service) -> Dict[str, Any]:
    """Get overall service health.
    
    Returns:
        Service health status
    """
    try:
        from .health_check import HealthCheckEndpoint
        health_check = HealthCheckEndpoint(service)
        return health_check.get_service_health()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/sources")
async def get_sources_health(service) -> Dict[str, Any]:
    """Get detailed source status.
    
    Returns:
        Per-source health status
    """
    try:
        from .health_check import HealthCheckEndpoint
        health_check = HealthCheckEndpoint(service)
        return health_check.get_source_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/metrics")
async def get_metrics(service) -> Dict[str, Any]:
    """Get metrics summary.
    
    Returns:
        Metrics summary
    """
    try:
        from .health_check import HealthCheckEndpoint
        health_check = HealthCheckEndpoint(service)
        return health_check.get_metrics_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/circuit-breakers")
async def get_circuit_breakers(service) -> Dict[str, Any]:
    """Get circuit breaker status.
    
    Returns:
        Circuit breaker status for all sources
    """
    try:
        from .health_check import HealthCheckEndpoint
        health_check = HealthCheckEndpoint(service)
        return health_check.get_circuit_breaker_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health/rate-limits")
async def get_rate_limits(service) -> Dict[str, Any]:
    """Get rate limit status.
    
    Returns:
        Rate limit status for all sources
    """
    try:
        from .health_check import HealthCheckEndpoint
        health_check = HealthCheckEndpoint(service)
        return health_check.get_rate_limit_status()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/alerts")
async def get_alerts(service) -> Dict[str, Any]:
    """Get active alerts.
    
    Returns:
        List of active alerts
    """
    try:
        from .alerting import AlertingRules
        alerting = AlertingRules(service)
        alerts = alerting.check_all_alerts()
        
        return {
            'total_alerts': len(alerts),
            'alerts': alerts,
            'by_severity': {
                'CRITICAL': len(alerting.get_alerts_by_severity('CRITICAL')),
                'HIGH': len(alerting.get_alerts_by_severity('HIGH')),
                'MEDIUM': len(alerting.get_alerts_by_severity('MEDIUM')),
                'LOW': len(alerting.get_alerts_by_severity('LOW')),
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard")
async def get_dashboard() -> Dict[str, str]:
    """Get monitoring dashboard HTML.
    
    Returns:
        Dashboard HTML
    """
    try:
        with open('services/ingestion/dashboard.html', 'r') as f:
            return {'html': f.read()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
