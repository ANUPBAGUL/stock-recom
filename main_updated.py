from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from prometheus_client import generate_latest
from common.logging import get_logger
from common.config import config
from common.database import SessionLocal
from common_retry import retry_with_backoff
from prediction_pipeline import PredictionPipeline
from scheduler_config import scheduler_manager

logger = get_logger(__name__)

# Initialize services
db = SessionLocal()
pipeline = PredictionPipeline(db, config)

# Initialize scheduler
SYMBOLS = config.get('symbols', ['AAPL', 'GOOGL', 'MSFT'])
services = {
    'ingestion': pipeline.noise_filter,
    'noise_filter': pipeline.noise_filter,
    'pipeline': pipeline,
    'market_regime': pipeline.market_regime,
    'performance_tracking': None,
    'learning_engine': None
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    try:
        scheduler_manager.initialize(services, SYMBOLS)
        scheduler_manager.start()
        logger.info("Application started with scheduler")
    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}")
    
    yield
    
    # Shutdown
    try:
        scheduler_manager.stop()
        logger.info("Application stopped")
    except Exception as e:
        logger.error(f"Failed to stop scheduler: {e}")

app = FastAPI(
    title="Stock Prediction System",
    description="Autonomous 24/7 stock prediction system",
    version="0.1.0",
    lifespan=lifespan
)

@app.get("/health")
async def health_check():
    jobs = scheduler_manager.get_jobs()
    return {
        "status": "healthy",
        "environment": config.ENVIRONMENT,
        "version": "0.1.0",
        "scheduler": {
            "running": scheduler_manager.scheduler is not None and scheduler_manager.scheduler.running,
            "jobs_count": len(jobs)
        }
    }

@app.get("/metrics")
async def metrics():
    return generate_latest()

@app.get("/")
async def root():
    jobs = scheduler_manager.get_jobs()
    return {
        "name": "Stock Prediction System",
        "status": "running",
        "scheduler": {
            "running": scheduler_manager.scheduler is not None and scheduler_manager.scheduler.running,
            "jobs": [{'id': j.id, 'name': j.name} for j in jobs]
        },
        "endpoints": {
            "health": "/health",
            "metrics": "/metrics",
            "predictions": "/api/predictions/{symbol}",
            "batch_predictions": "/api/predictions/batch",
            "dashboard": "/api/analysis/dashboard",
            "scheduler_jobs": "/api/scheduler/jobs"
        }
    }

@app.get("/api/scheduler/jobs")
async def get_scheduler_jobs():
    """Get all scheduled jobs."""
    jobs = scheduler_manager.get_jobs()
    return {
        "total_jobs": len(jobs),
        "jobs": [
            {
                "id": j.id,
                "name": j.name,
                "next_run_time": j.next_run_time.isoformat() if j.next_run_time else None
            }
            for j in jobs
        ]
    }

@app.get("/api/predictions/{symbol}")
@retry_with_backoff(max_retries=3, base_delay=1.0)
async def get_prediction(symbol: str):
    """Get prediction for a stock."""
    try:
        prediction = pipeline.generate_prediction(symbol)
        return prediction
    except Exception as e:
        logger.error(f"Prediction failed for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/predictions/batch")
@retry_with_backoff(max_retries=3, base_delay=1.0)
async def get_predictions_batch(symbols: list[str]):
    """Get predictions for multiple stocks."""
    try:
        predictions = pipeline.generate_predictions_batch(symbols)
        return predictions
    except Exception as e:
        logger.error(f"Batch prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analysis/dashboard")
@retry_with_backoff(max_retries=3, base_delay=1.0)
async def get_analysis_dashboard():
    """Get system analysis dashboard."""
    try:
        return {
            "system_status": "running",
            "predictions_today": 0,
            "win_rate": 0.0,
            "performance": {},
            "timestamp": None
        }
    except Exception as e:
        logger.error(f"Dashboard failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.exception_handler(Exception)
async def exception_handler(request, exc):
    logger.error("Unhandled exception", extra={"error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
