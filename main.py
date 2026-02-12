from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from common.logging import get_logger
from common.config import config
from common_retry import retry_with_backoff
from prediction_pipeline import PredictionPipeline
from metrics_routes import router as metrics_router, set_pipeline
import os
from fastapi.responses import JSONResponse

logger = get_logger(__name__)

app = FastAPI(
    title="Stock Prediction System",
    description="Autonomous 24/7 stock prediction system for Indian stock market",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize pipeline
pipeline = PredictionPipeline(None, config)
set_pipeline(pipeline)

# Include metrics routes
app.include_router(metrics_router)

# Dashboards directory
dashboards_dir = os.path.join(os.path.dirname(__file__), "dashboards")

@app.get("/dashboards/{filename}")
async def get_dashboard(filename: str):
    """Serve dashboard files."""
    if not filename.endswith('.html'):
        raise HTTPException(status_code=400, detail="Only HTML files allowed")
    
    file_path = os.path.join(dashboards_dir, filename)
    file_path = os.path.abspath(file_path)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File not found: {filename}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
async def health_check():
    """System health check."""
    return {
        "status": "healthy",
        "environment": config.ENVIRONMENT,
        "version": "0.1.0"
    }

@app.get("/")
async def root():
    """Root endpoint with available endpoints."""
    return {
        "name": "Stock Prediction System",
        "status": "running",
        "dashboards": {
            "sprint14_monitoring": "/dashboards/dashboard_sprint14.html",
            "sprint15_analysis": "/dashboards/dashboard_sprint15.html"
        },
        "endpoints": {
            "health": "/health",
            "metrics": {
                "prometheus": "/metrics/prometheus",
                "health": "/metrics/health",
                "services": "/metrics/services",
                "predictions": "/metrics/predictions",
                "risk": "/metrics/risk",
                "performance": "/metrics/performance",
                "analysis_dashboard": "/metrics/analysis/dashboard"
            },
            "predictions": "/api/predictions/{symbol}",
            "batch_predictions": "/api/predictions/batch",
            "dashboard": "/api/analysis/dashboard"
        }
    }

@app.get("/dashboards")
async def dashboards():
    """List available dashboards."""
    return {
        "dashboards": [
            {
                "name": "Sprint 14 - Monitoring Dashboard",
                "url": "/dashboards/dashboard_sprint14.html",
                "description": "Real-time system monitoring with service health, performance metrics, and alerts"
            },
            {
                "name": "Sprint 15 - Analysis Dashboard",
                "url": "/dashboards/dashboard_sprint15.html",
                "description": "Executive-level analysis dashboard with insights, recommendations, and performance metrics"
            }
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
    """Global exception handler."""
    logger.error("Unhandled exception", extra={"error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
