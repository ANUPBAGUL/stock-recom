from fastapi import APIRouter, HTTPException
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from datetime import datetime
from typing import Dict, Any
from services.system_metrics_collector import get_metrics_collector

router = APIRouter(prefix="/metrics", tags=["metrics"])

# Global reference to pipeline (set by main.py)
_pipeline = None

def set_pipeline(pipeline):
    """Set the pipeline reference for metrics collection."""
    global _pipeline
    _pipeline = pipeline

@router.get("/prometheus")
async def prometheus_metrics():
    """Prometheus scrape endpoint - returns metrics in Prometheus format."""
    try:
        return generate_latest(CONTENT_TYPE_LATEST)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """System health check endpoint."""
    collector = get_metrics_collector()
    return collector.get_system_status()

@router.get("/services")
async def service_metrics() -> Dict[str, Any]:
    """Get metrics from all services."""
    collector = get_metrics_collector()
    return collector.get_service_metrics()

@router.get("/service/{service_name}")
async def service_specific_metrics(service_name: str) -> Dict[str, Any]:
    """Get metrics for a specific service."""
    collector = get_metrics_collector()
    services = collector.get_service_metrics()["services"]
    if service_name not in services:
        raise HTTPException(status_code=404, detail="Service not found")
    return {"service": service_name, **services[service_name], "timestamp": datetime.now().isoformat()}

@router.get("/predictions")
async def prediction_metrics() -> Dict[str, Any]:
    """Get prediction quality metrics."""
    collector = get_metrics_collector()
    return collector.get_prediction_metrics()

@router.get("/signals")
async def signals_metrics() -> Dict[str, Any]:
    """Get signal analysis metrics."""
    collector = get_metrics_collector()
    return collector.get_signals_metrics()

@router.get("/risk")
async def risk_metrics() -> Dict[str, Any]:
    """Get risk management metrics."""
    collector = get_metrics_collector()
    return collector.get_risk_metrics()

@router.get("/performance")
async def performance_metrics() -> Dict[str, Any]:
    """Get performance tracking metrics."""
    collector = get_metrics_collector()
    return collector.get_performance_metrics()

@router.get("/data-pipeline")
async def data_pipeline_metrics() -> Dict[str, Any]:
    """Get data pipeline metrics."""
    collector = get_metrics_collector()
    return collector.get_data_pipeline_metrics()

@router.get("/learning")
async def learning_metrics() -> Dict[str, Any]:
    """Get learning engine metrics."""
    collector = get_metrics_collector()
    return collector.get_learning_metrics()

@router.post("/test/simulate-activity")
async def simulate_activity() -> Dict[str, Any]:
    """Simulate system activity for testing (development only)."""
    collector = get_metrics_collector()
    
    # Simulate various activities
    collector.record_prediction(0.72)
    collector.record_signal(1, "breakout", "buy")
    collector.record_signal(1, "momentum", "sell")
    collector.record_signal(1, "volume", "hold")
    collector.record_data(5, "ingestion")
    collector.record_latency(125, "prediction")
    collector.record_approval(True)
    collector.record_learning_adjustment("optimize_success")
    collector.record_trade("win")
    collector.record_trade("win")
    collector.record_trade("loss")
    
    return {"status": "Activity simulated", "timestamp": datetime.now().isoformat()}

@router.get("/test/verify-metrics")
async def verify_metrics() -> Dict[str, Any]:
    """Verify metrics are being collected correctly."""
    collector = get_metrics_collector()
    return {
        "predictions_total": collector.predictions_total,
        "signals_total": collector.signals_total,
        "signals_breakout": collector.signals_breakout,
        "signals_momentum": collector.signals_momentum,
        "signals_volume": collector.signals_volume,
        "errors_total": collector.errors_total,
        "data_items_processed": collector.data_items_processed,
        "trades_executed": collector.trades_executed,
        "trades_winning": collector.trades_winning,
        "trades_losing": collector.trades_losing,
        "timestamp": datetime.now().isoformat()
    }
