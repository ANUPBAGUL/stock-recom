"""News API endpoints."""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models import NewsRaw, NewsSignal
from common.config import config
from common.database import get_db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/all")
async def get_all_news(limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    """Get all news items."""
    try:
        total = db.query(NewsRaw).count()
        news = db.query(NewsRaw).order_by(desc(NewsRaw.published_at)).offset(offset).limit(limit).all()
        
        return {
            "success": True,
            "total": total,
            "limit": limit,
            "offset": offset,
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
        logger.error(f"Failed to get all news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/symbol/{symbol}")
async def get_news_by_symbol(symbol: str, limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    """Get news for specific symbol."""
    try:
        if not symbol or len(symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        total = db.query(NewsRaw).filter(NewsRaw.symbol == symbol.upper()).count()
        news = db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol.upper()
        ).order_by(desc(NewsRaw.published_at)).offset(offset).limit(limit).all()
        
        return {
            "success": True,
            "symbol": symbol.upper(),
            "total": total,
            "limit": limit,
            "offset": offset,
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
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get news for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recent")
async def get_recent_news(hours: int = 24, limit: int = 100, offset: int = 0, db: Session = Depends(get_db)):
    """Get news from last N hours."""
    try:
        if hours < 1 or hours > 365:
            raise HTTPException(status_code=400, detail="Hours must be between 1 and 365")
        
        since = datetime.utcnow() - timedelta(hours=hours)
        total = db.query(NewsRaw).filter(NewsRaw.published_at >= since).count()
        news = db.query(NewsRaw).filter(
            NewsRaw.published_at >= since
        ).order_by(desc(NewsRaw.published_at)).offset(offset).limit(limit).all()
        
        return {
            "success": True,
            "hours": hours,
            "total": total,
            "limit": limit,
            "offset": offset,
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
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get recent news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment/{symbol}")
async def get_news_sentiment(symbol: str, db: Session = Depends(get_db)):
    """Get sentiment analysis for symbol."""
    try:
        if not symbol or len(symbol) > 10:
            raise HTTPException(status_code=400, detail="Invalid symbol")
        
        news = db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol.upper()
        ).all()
        
        if not news:
            return {"success": True, "symbol": symbol.upper(), "total": 0, "sentiment": None}
        
        sentiments = [n.sentiment for n in news if n.sentiment is not None]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else None
        
        return {
            "success": True,
            "symbol": symbol.upper(),
            "total": len(news),
            "average_sentiment": avg_sentiment,
            "positive": len([s for s in sentiments if s > 0.5]),
            "negative": len([s for s in sentiments if s < -0.5]),
            "neutral": len([s for s in sentiments if -0.5 <= s <= 0.5])
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get sentiment for {symbol}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sources")
async def get_news_sources(db: Session = Depends(get_db)):
    """Get all news sources."""
    try:
        sources = db.query(NewsRaw.source).distinct().all()
        return {
            "success": True,
            "sources": [s[0] for s in sources if s[0]]
        }
    except Exception as e:
        logger.error(f"Failed to get news sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_news_stats(db: Session = Depends(get_db)):
    """Get news statistics."""
    try:
        total = db.query(NewsRaw).count()
        symbols = db.query(NewsRaw.symbol).distinct().count()
        sources = db.query(NewsRaw.source).distinct().count()
        
        latest = db.query(NewsRaw).order_by(desc(NewsRaw.published_at)).first()
        latest_date = latest.published_at.isoformat() if latest else None
        
        return {
            "success": True,
            "total_news": total,
            "unique_symbols": symbols,
            "unique_sources": sources,
            "latest_news_date": latest_date
        }
    except Exception as e:
        logger.error(f"Failed to get news stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/signals/test")
async def test_signals(db: Session = Depends(get_db)):
    """Test endpoint for debugging signals."""
    try:
        count = db.query(NewsSignal).count()
        return {"success": True, "status": "ok", "signal_count": count}
    except Exception as e:
        logger.error(f"Test error: {str(e)}", exc_info=True)
        return {"success": False, "status": "error", "detail": str(e)}

@router.get("/signals/latest")
async def get_latest_signals(limit: int = 10, db: Session = Depends(get_db)):
    """Get latest news signals from database."""
    try:
        if limit < 1 or limit > 100:
            raise HTTPException(status_code=400, detail="Limit must be between 1 and 100")
        
        signals = db.query(NewsSignal).order_by(desc(NewsSignal.detected_at)).limit(limit).all()
        
        if not signals:
            return {"success": True, "total": 0, "signals": []}
        
        return {
            "success": True,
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
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching signals: {str(e)}", exc_info=True)
        return {"success": False, "total": 0, "signals": [], "error": "Database connection failed"}
