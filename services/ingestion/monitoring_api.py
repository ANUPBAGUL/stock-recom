"""Production monitoring dashboard for Data Ingestion Service - Real data only."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, text, desc
from datetime import datetime, timedelta
from typing import Dict, List, Any

from common.database import get_db

router = APIRouter(prefix="/api/monitoring", tags=["monitoring"])

@router.get("/ingestion/summary")
def get_ingestion_summary(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get real ingestion metrics from database."""
    
    # Total records
    total = db.execute(text("SELECT COUNT(*) FROM prices_raw")).scalar() or 0
    
    # Unique symbols
    symbols = db.execute(text(
        "SELECT COUNT(DISTINCT symbol) FROM prices_raw"
    )).scalar() or 0
    
    # Latest timestamp
    latest = db.execute(text(
        "SELECT MAX(timestamp) FROM prices_raw"
    )).scalar()
    
    # Duplicates (same symbol, timestamp, source)
    duplicates = db.execute(text("""
        SELECT COUNT(*) - COUNT(DISTINCT idempotency_key) 
        FROM prices_raw
    """)).scalar() or 0
    
    # Throughput (last hour)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    recent = db.execute(text(f"""
        SELECT COUNT(*) FROM prices_raw 
        WHERE timestamp > '{one_hour_ago}'
    """)).scalar() or 0
    throughput = round(recent / 3600, 2)
    
    # Data sources
    sources = db.execute(text(
        "SELECT COUNT(DISTINCT source) FROM prices_raw"
    )).scalar() or 0
    
    return {
        "total_records": total,
        "unique_symbols": symbols,
        "data_sources": sources,
        "duplicates": duplicates,
        "throughput_per_second": throughput,
        "latest_data": latest.isoformat() if latest else None,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/ingestion/by-source")
def get_metrics_by_source(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get metrics grouped by data source."""
    
    results = db.execute(text("""
        SELECT 
            source,
            COUNT(*) as total,
            COUNT(DISTINCT symbol) as symbols,
            MIN(timestamp) as earliest,
            MAX(timestamp) as latest
        FROM prices_raw
        WHERE source IN ('zerodha_kite', 'yahoo_finance')
        GROUP BY source
        ORDER BY total DESC
    """)).fetchall()
    
    sources = {}
    for row in results:
        sources[row[0]] = {
            "total_records": row[1],
            "unique_symbols": row[2],
            "earliest_data": row[3].isoformat() if row[3] else None,
            "latest_data": row[4].isoformat() if row[4] else None
        }
    
    return sources

@router.get("/ingestion/by-symbol")
def get_metrics_by_symbol(limit: int = 20, db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Get top symbols by record count."""
    
    results = db.execute(text(f"""
        SELECT 
            symbol,
            COUNT(*) as total,
            COUNT(DISTINCT source) as sources,
            MIN(timestamp) as earliest,
            MAX(timestamp) as latest
        FROM prices_raw
        GROUP BY symbol
        ORDER BY total DESC
        LIMIT {limit}
    """)).fetchall()
    
    symbols = []
    for row in results:
        symbols.append({
            "symbol": row[0],
            "total_records": row[1],
            "data_sources": row[2],
            "earliest_data": row[3].isoformat() if row[3] else None,
            "latest_data": row[4].isoformat() if row[4] else None
        })
    
    return symbols

@router.get("/ingestion/data-freshness")
def get_data_freshness(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get data freshness metrics."""
    
    now = datetime.utcnow()
    
    # Latest data per symbol
    results = db.execute(text("""
        SELECT 
            symbol,
            MAX(timestamp) as latest
        FROM prices_raw
        GROUP BY symbol
    """)).fetchall()
    
    stale_count = 0
    age_minutes = []
    
    for symbol, latest in results:
        if latest:
            age = (now - latest).total_seconds() / 60
            age_minutes.append(age)
            if age > 30:  # Stale if >30 minutes
                stale_count += 1
    
    avg_age = sum(age_minutes) / len(age_minutes) if age_minutes else 0
    max_age = max(age_minutes) if age_minutes else 0
    
    return {
        "stale_symbols": stale_count,
        "avg_data_age_minutes": round(avg_age, 2),
        "max_data_age_minutes": round(max_age, 2),
        "total_symbols": len(results),
        "freshness_percent": round(100 * (1 - stale_count / len(results)) if results else 0, 2)
    }

@router.get("/ingestion/failed-jobs")
def get_failed_jobs(limit: int = 10, db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Get recent failed jobs."""
    
    results = db.execute(text(f"""
        SELECT 
            job_type,
            symbol,
            source,
            error_message,
            failed_at
        FROM failed_jobs
        ORDER BY failed_at DESC
        LIMIT {limit}
    """)).fetchall()
    
    jobs = []
    for row in results:
        jobs.append({
            "job_type": row[0],
            "symbol": row[1],
            "source": row[2],
            "error": row[3],
            "timestamp": row[4].isoformat() if row[4] else None
        })
    
    return jobs

@router.get("/ingestion/hourly-stats")
def get_hourly_stats(hours: int = 24, db: Session = Depends(get_db)) -> List[Dict[str, Any]]:
    """Get hourly ingestion statistics."""
    
    results = db.execute(text(f"""
        SELECT 
            DATE_TRUNC('hour', timestamp) as hour,
            COUNT(*) as records,
            COUNT(DISTINCT symbol) as symbols,
            COUNT(DISTINCT source) as sources
        FROM prices_raw
        WHERE timestamp > NOW() - INTERVAL '{hours} hours'
        GROUP BY DATE_TRUNC('hour', timestamp)
        ORDER BY hour DESC
    """)).fetchall()
    
    stats = []
    for row in results:
        stats.append({
            "hour": row[0].isoformat() if row[0] else None,
            "records": row[1],
            "unique_symbols": row[2],
            "data_sources": row[3]
        })
    
    return stats

@router.get("/ingestion/news-stats")
def get_news_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get news ingestion statistics."""
    
    total = db.execute(text("SELECT COUNT(*) FROM news_raw")).scalar() or 0
    symbols = db.execute(text(
        "SELECT COUNT(DISTINCT symbol) FROM news_raw"
    )).scalar() or 0
    sources = db.execute(text(
        "SELECT COUNT(DISTINCT source) FROM news_raw"
    )).scalar() or 0
    latest = db.execute(text(
        "SELECT MAX(published_at) FROM news_raw"
    )).scalar()
    
    return {
        "total_articles": total,
        "unique_symbols": symbols,
        "news_sources": sources,
        "latest_article": latest.isoformat() if latest else None
    }

@router.get("/ingestion/health")
def health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Health check with real data."""
    
    try:
        # Check database
        db.execute(text("SELECT 1"))
        
        # Get latest data age
        latest = db.execute(text(
            "SELECT MAX(timestamp) FROM prices_raw"
        )).scalar()
        
        if not latest:
            return {"status": "no_data", "message": "No data in database"}
        
        age_minutes = (datetime.utcnow() - latest).total_seconds() / 60
        
        if age_minutes > 60:
            status = "stale"
        elif age_minutes > 30:
            status = "warning"
        else:
            status = "healthy"
        
        return {
            "status": status,
            "database": "connected",
            "latest_data_age_minutes": round(age_minutes, 2),
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        return {
            "status": "error",
            "database": "disconnected",
            "error": str(e)
        }
