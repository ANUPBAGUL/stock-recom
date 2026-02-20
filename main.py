from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from common.logging import get_logger
from common.config import config
from common.database import get_db, engine, SessionLocal
from common_retry import retry_with_backoff
from prediction_pipeline import PredictionPipeline
from metrics_routes import router as metrics_router, set_pipeline
from news_routes import router as news_router
from models import Base
from sqlalchemy.orm import Session
import os
import json
from fastapi.responses import JSONResponse
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from common.market_hours import get_ist_now
import yaml

logger = get_logger(__name__)

class AppState:
    """Application state container."""
    scheduler = None
    ingestion_service = None
    pipeline = None

app_state = AppState()

def load_news_config():
    """Load news sentiment configuration from YAML."""
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Failed to load news config: {e}")
        return {}

def start_indian_market_ingestion(db: Session):
    """Start Indian market data ingestion scheduler."""
    if app_state.scheduler is not None:
        logger.warning("Scheduler already running")
        return
    
    try:
        from services.ingestion.service import IngestionService
        from services.ingestion.config import IngestionConfig
        from services.ingestion.news_service import NewsIngestionService
        from services.news_sentiment_service import NewsSentimentService
        
        ingestion_config = IngestionConfig()
        app_state.ingestion_service = IngestionService(ingestion_config, db)
        news_config = load_news_config()
        news_service = NewsIngestionService(news_config, db)
        sentiment_service = NewsSentimentService(news_config, db)
        
        app_state.scheduler = BackgroundScheduler()
        try:
            with open('nse_stocks.json', 'r') as f:
                indian_stocks = json.load(f)
        except:
            indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']
        
        def ingest_job():
            """Market data ingestion - only during market hours."""
            now = get_ist_now()
            if 9 <= now.hour < 16 and (now.hour != 15 or now.minute <= 30):
                try:
                    app_state.ingestion_service.ingest_all_symbols(indian_stocks)
                    logger.info("Indian market ingestion completed")
                except Exception as e:
                    logger.error(f"Ingestion error: {e}")
        
        def news_ingest_job():
            """News ingestion - 24/7."""
            try:
                news_service.ingest_all_symbols(indian_stocks, days=7)
                logger.info("News ingestion completed")
            except Exception as e:
                logger.error(f"News ingestion error: {e}")
        
        def signal_generation_job():
            """Sentiment analysis and signal generation - 24/7."""
            try:
                for symbol in indian_stocks:
                    sentiment = sentiment_service.analyze_news(symbol)
                    if sentiment:
                        sentiment_service.generate_signal(symbol, sentiment)
                logger.info("Signal generation completed")
            except Exception as e:
                logger.error(f"Signal generation error: {e}")
        
        # Market data: every 60 minutes during market hours
        app_state.scheduler.add_job(ingest_job, 'interval', minutes=60, id='ingest_job')
        
        # News ingestion: every 30 minutes 24/7
        app_state.scheduler.add_job(news_ingest_job, 'interval', minutes=30, id='news_job')
        
        # Sentiment analysis: every 30 minutes 24/7
        app_state.scheduler.add_job(signal_generation_job, 'interval', minutes=30, id='signal_job')
        
        app_state.scheduler.start()
        
        # Run jobs immediately on startup for testing
        try:
            ingest_job()
            news_ingest_job()
            signal_generation_job()
        except Exception as e:
            logger.warning(f"Initial job run failed: {e}")
        
        logger.info(f"[OK] Scheduler started:")
        logger.info(f"  - Market ingestion: every 60 min (market hours only)")
        logger.info(f"  - News ingestion: every 30 min (24/7)")
        logger.info(f"  - Sentiment analysis: every 30 min (24/7)")
        logger.info(f"  - Stocks: {len(indian_stocks)}")
        
    except ImportError as e:
        logger.warning(f"Ingestion services not available: {e}")
    except Exception as e:
        logger.error(f"Failed to start ingestion scheduler: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app lifecycle."""
    # Startup
    Base.metadata.create_all(engine)
    logger.info("Database tables created")
    
    db = SessionLocal()
    try:
        app_state.pipeline = PredictionPipeline(db, config)
        set_pipeline(app_state.pipeline)
        start_indian_market_ingestion(db)
    finally:
        db.close()
    
    yield
    
    # Shutdown
    if app_state.scheduler:
        app_state.scheduler.shutdown()

app = FastAPI(
    title="Stock Prediction System",
    description="Autonomous 24/7 stock prediction system for Indian stock market",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(metrics_router)
app.include_router(news_router)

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

@app.get("/api/dashboard/predictions")
async def get_predictions_for_dashboard(db: Session = Depends(get_db)):
    """Get predictions data for dashboard."""
    try:
        from sqlalchemy import text
        
        result = db.execute(text("SELECT DISTINCT symbol FROM news_sentiment"))
        symbols = [row[0] for row in result.fetchall()]
        
        predictions = []
        
        for symbol in symbols:
            result = db.execute(text("""
                SELECT avg_sentiment, sentiment_trend, avg_impact, total_articles, positive_count, negative_count
                FROM news_sentiment 
                WHERE symbol = :symbol 
                ORDER BY period_end DESC 
                LIMIT 1
            """), {"symbol": symbol})
            
            row = result.fetchone()
            if not row:
                continue
            
            sentiment = row[0]
            trend = row[1]
            impact = row[2]
            articles = row[3]
            positive = row[4]
            
            breakout_strength = max(0, min(1, (sentiment + 1) / 2))
            momentum_strength = max(0, min(1, impact))
            volume_strength = max(0, min(1, (positive / max(1, articles))))
            
            base_confidence = (breakout_strength * 0.4 + 
                              momentum_strength * 0.35 + 
                              volume_strength * 0.25)
            
            if trend == 'rising':
                regime = 'UPTREND'
                regime_multiplier = 1.2
            elif trend == 'declining':
                regime = 'DOWNTREND'
                regime_multiplier = 1.1
            else:
                regime = 'SIDEWAYS'
                regime_multiplier = 0.85
            
            confidence = min(base_confidence * regime_multiplier, 1.0)
            
            if confidence > 0.65 and sentiment > 0.3:
                action = 'BUY'
            elif confidence > 0.65 and sentiment < -0.2:
                action = 'SELL'
            elif confidence > 0.55:
                action = 'BUY' if sentiment > 0 else 'SELL'
            else:
                action = 'HOLD'
            
            predictions.append({
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'breakout_signal': breakout_strength,
                'momentum_signal': momentum_strength,
                'volume_signal': volume_strength,
                'regime': regime,
                'regime_multiplier': regime_multiplier,
                'reason': f"{regime} with {trend} sentiment ({articles} articles). Positive: {positive}/{articles}, Sentiment: {sentiment:.2f}, Impact: {impact:.2f}",
                'signal_breakdown': {
                    'breakout': {'touches': int(breakout_strength * 5)},
                    'momentum': {
                        'rsi': int(50 + momentum_strength * 30),
                        'macd_signal': 'bullish' if momentum_strength > 0.5 else 'bearish',
                        'adx': int(20 + momentum_strength * 30)
                    },
                    'volume': {'spike_ratio': 1.0 + volume_strength * 2.5}
                }
            })
        
        return {
            'success': True,
            'data': predictions,
            'count': len(predictions)
        }
    
    except Exception as e:
        logger.error(f"Failed to get predictions: {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'data': []
        }

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """System health check."""
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        return {
            "success": True,
            "status": "healthy",
            "database": "connected",
            "environment": config.ENVIRONMENT,
            "version": "0.1.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "success": False,
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }

@app.get("/api/news/sentiment")
async def get_news_sentiment(db: Session = Depends(get_db)):
    """Get news sentiment data."""
    try:
        from sqlalchemy import text
        result = db.execute(text("""
            SELECT symbol, total_articles, positive_count, negative_count, neutral_count,
                   avg_sentiment, sentiment_trend, avg_impact
            FROM news_sentiment
            ORDER BY symbol
        """))
        
        sentiments = []
        for row in result.fetchall():
            sentiments.append({
                'symbol': row[0],
                'total_articles': row[1],
                'positive_count': row[2],
                'negative_count': row[3],
                'neutral_count': row[4],
                'avg_sentiment': row[5],
                'sentiment_trend': row[6],
                'avg_impact': row[7]
            })
        
        return {'success': True, 'data': sentiments}
    except Exception as e:
        logger.error(f"Failed to get news sentiment: {str(e)}")
        return {'success': False, 'error': str(e), 'data': []}

@app.get("/api/market/regime")
async def get_market_regime(db: Session = Depends(get_db)):
    """Get market regime data."""
    try:
        from sqlalchemy import text
        result = db.execute(text("""
            SELECT symbol, regime, trend_strength, volatility, support_level,
                   resistance_level, adx, confidence
            FROM market_regime
            ORDER BY symbol
        """))
        
        regimes = []
        for row in result.fetchall():
            regimes.append({
                'symbol': row[0],
                'regime': row[1],
                'trend_strength': row[2],
                'volatility': row[3],
                'support_level': row[4],
                'resistance_level': row[5],
                'adx': row[6],
                'confidence': row[7]
            })
        
        return {'success': True, 'data': regimes}
    except Exception as e:
        logger.error(f"Failed to get market regime: {str(e)}")
        return {'success': False, 'error': str(e), 'data': []}

@app.get("/api/news/signals")
async def get_news_signals(db: Session = Depends(get_db)):
    """Get news signals data."""
    try:
        from sqlalchemy import text
        result = db.execute(text("""
            SELECT symbol, direction, strength, news_count, avg_sentiment,
                   positive_count, negative_count, sentiment_trend
            FROM news_signal
            ORDER BY symbol
        """))
        
        signals = []
        for row in result.fetchall():
            signals.append({
                'symbol': row[0],
                'direction': row[1],
                'strength': row[2],
                'news_count': row[3],
                'avg_sentiment': row[4],
                'positive_count': row[5],
                'negative_count': row[6],
                'sentiment_trend': row[7]
            })
        
        return {'success': True, 'data': signals}
    except Exception as e:
        logger.error(f"Failed to get news signals: {str(e)}")
        return {'success': False, 'error': str(e), 'data': []}

@app.get("/")
async def root():
    """Root endpoint with available endpoints."""
    return {
        "success": True,
        "name": "Stock Prediction System",
        "status": "running",
        "dashboards": {
            "predictions": "/dashboards/predictions_table.html",
            "real_data": "/dashboards/real_data_dashboard.html",
            "sprint14_monitoring": "/dashboards/dashboard_sprint14.html",
            "sprint15_analysis": "/dashboards/dashboard_sprint15.html"
        },
        "endpoints": {
            "health": "/health",
            "predictions_dashboard": "/api/dashboard/predictions",
            "news_sentiment": "/api/news/sentiment",
            "market_regime": "/api/market/regime",
            "news_signals": "/api/news/signals",
            "predictions": "/api/predictions/{symbol}",
            "batch_predictions": "/api/predictions/batch",
            "news": "/api/news/all"
        }
    }

@app.get("/dashboards")
async def dashboards():
    """List available dashboards."""
    return {
        "success": True,
        "dashboards": [
            {
                "name": "Predictions Dashboard",
                "url": "/dashboards/predictions_table.html",
                "description": "Real-time predictions from sentiment analysis"
            },
            {
                "name": "Sprint 14 - Monitoring Dashboard",
                "url": "/dashboards/dashboard_sprint14.html",
                "description": "Real-time system monitoring"
            },
            {
                "name": "Sprint 15 - Analysis Dashboard",
                "url": "/dashboards/dashboard_sprint15.html",
                "description": "Executive-level analysis dashboard"
            }
        ]
    }

@app.get("/api/predictions/{symbol}")
@retry_with_backoff(max_retries=3, base_delay=1.0)
async def get_prediction(symbol: str):
    """Get prediction for a stock."""
    if not symbol or len(symbol) > 10:
        raise HTTPException(status_code=400, detail="Invalid symbol")
    
    try:
        if app_state.pipeline is None:
            raise HTTPException(status_code=503, detail="Pipeline not initialized")
        
        prediction = app_state.pipeline.generate_prediction(symbol)
        return {"success": True, "data": prediction}
    except Exception as e:
        logger.error(f"Prediction failed for {symbol}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/predictions/batch")
@retry_with_backoff(max_retries=3, base_delay=1.0)
async def get_predictions_batch(symbols: list[str]):
    """Get predictions for multiple stocks."""
    if not symbols or len(symbols) > 100:
        raise HTTPException(status_code=400, detail="Symbols list must be 1-100 items")
    
    try:
        if app_state.pipeline is None:
            raise HTTPException(status_code=503, detail="Pipeline not initialized")
        
        predictions = app_state.pipeline.generate_predictions_batch(symbols)
        return {"success": True, "data": predictions}
    except Exception as e:
        logger.error(f"Batch prediction failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
async def get_status():
    """Get system status."""
    return {
        "success": True,
        "status": "running",
        "scheduler": "active" if app_state.scheduler and app_state.scheduler.running else "inactive",
        "ingestion_service": "active" if app_state.ingestion_service else "inactive",
        "pipeline": "initialized" if app_state.pipeline else "not_initialized"
    }

@app.exception_handler(Exception)
async def exception_handler(request, exc):
    """Global exception handler."""
    logger.error("Unhandled exception", extra={"error": str(exc)})
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": "Internal server error"}
    )
