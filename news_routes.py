"""News API endpoints."""

from fastapi import APIRouter, HTTPException
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import NewsRaw, NewsSignal
from common.config import config
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/news", tags=["news"])

def get_db_session():
    """Get database session."""
    try:
        engine = create_engine(config.DATABASE_URL)
        Session = sessionmaker(bind=engine)
        return Session()
    except Exception as e:
        logger.error(f"Failed to create database session: {e}")
        return None

@router.get("/all")
async def get_all_news(limit: int = 100):
    """Get all news items."""
    try:
        db = get_db_session()
        if not db:
            return {"total": 0, "news": [], "error": "Database unavailable"}
        news = db.query(NewsRaw).order_by(desc(NewsRaw.published_at)).limit(limit).all()
        db.close()
        
        return {
            "total": len(news),
            "news": [
                {
                    "id": n.id,
                    "symbol": n.symbol,
                    "title": n.title,
                    "description": n.description,
                    "url": n.url,
                    "source": n.source,
                    "sentiment": n.sentiment,
                    "published_at": n.published_at.isoformat() if n.published_at else None,
                    "created_at": n.created_at.isoformat() if n.created_at else None
                }
                for n in news
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/symbol/{symbol}")
async def get_news_by_symbol(symbol: str, limit: int = 50):
    """Get news for specific symbol."""
    try:
        db = get_db_session()
        news = db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol.upper()
        ).order_by(desc(NewsRaw.published_at)).limit(limit).all()
        db.close()
        
        return {
            "symbol": symbol.upper(),
            "total": len(news),
            "news": [
                {
                    "id": n.id,
                    "title": n.title,
                    "description": n.description,
                    "url": n.url,
                    "source": n.source,
                    "sentiment": n.sentiment,
                    "published_at": n.published_at.isoformat() if n.published_at else None
                }
                for n in news
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recent")
async def get_recent_news(hours: int = 24, limit: int = 100):
    """Get news from last N hours."""
    try:
        db = get_db_session()
        since = datetime.utcnow() - timedelta(hours=hours)
        news = db.query(NewsRaw).filter(
            NewsRaw.published_at >= since
        ).order_by(desc(NewsRaw.published_at)).limit(limit).all()
        db.close()
        
        return {
            "hours": hours,
            "total": len(news),
            "news": [
                {
                    "id": n.id,
                    "symbol": n.symbol,
                    "title": n.title,
                    "description": n.description,
                    "url": n.url,
                    "source": n.source,
                    "sentiment": n.sentiment,
                    "published_at": n.published_at.isoformat() if n.published_at else None
                }
                for n in news
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment/{symbol}")
async def get_news_sentiment(symbol: str):
    """Get sentiment analysis for symbol."""
    try:
        db = get_db_session()
        news = db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol.upper()
        ).all()
        db.close()
        
        if not news:
            return {"symbol": symbol.upper(), "total": 0, "sentiment": None}
        
        sentiments = [n.sentiment for n in news if n.sentiment is not None]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else None
        
        return {
            "symbol": symbol.upper(),
            "total": len(news),
            "average_sentiment": avg_sentiment,
            "positive": len([s for s in sentiments if s > 0.5]),
            "negative": len([s for s in sentiments if s < -0.5]),
            "neutral": len([s for s in sentiments if -0.5 <= s <= 0.5])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sources")
async def get_news_sources():
    """Get all news sources."""
    try:
        db = get_db_session()
        sources = db.query(NewsRaw.source).distinct().all()
        db.close()
        
        return {
            "sources": [s[0] for s in sources if s[0]]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_news_stats():
    """Get news statistics."""
    try:
        db = get_db_session()
        total = db.query(NewsRaw).count()
        symbols = db.query(NewsRaw.symbol).distinct().count()
        sources = db.query(NewsRaw.source).distinct().count()
        
        # Get latest news date
        latest = db.query(NewsRaw).order_by(desc(NewsRaw.published_at)).first()
        latest_date = latest.published_at.isoformat() if latest else None
        
        db.close()
        
        return {
            "total_news": total,
            "unique_symbols": symbols,
            "unique_sources": sources,
            "latest_news_date": latest_date
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/signals/test")
async def test_signals():
    """Test endpoint for debugging signals."""
    try:
        db = get_db_session()
        count = db.query(NewsSignal).count()
        db.close()
        return {"status": "ok", "signal_count": count}
    except Exception as e:
        logger.error(f"Test error: {str(e)}", exc_info=True)
        return {"status": "error", "detail": str(e)}

@router.get("/signals/latest")
async def get_latest_signals(limit: int = 10):
    """Get latest news signals from database."""
    try:
        db = get_db_session()
        signals = db.query(NewsSignal).order_by(desc(NewsSignal.detected_at)).limit(limit).all()
        db.close()
        
        if not signals:
            return {"total": 0, "signals": []}
        
        return {
            "total": len(signals),
            "signals": [
                {
                    "symbol": s.symbol,
                    "direction": s.direction,
                    "strength": s.strength,
                    "news_count": s.news_count,
                    "avg_sentiment": s.avg_sentiment,
                    "positive_count": s.positive_count,
                    "negative_count": s.negative_count,
                    "neutral_count": s.neutral_count,
                    "avg_impact": s.avg_impact,
                    "sentiment_trend": s.sentiment_trend,
                    "reason": s.reason,
                    "detected_at": s.detected_at.isoformat() if s.detected_at else None
                }
                for s in signals
            ]
        }
    except Exception as e:
        logger.error(f"Error fetching signals: {str(e)}", exc_info=True)
        return {"total": 0, "signals": [], "error": "Database connection failed"}
