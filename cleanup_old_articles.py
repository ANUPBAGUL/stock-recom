#!/usr/bin/env python3
"""Clean up articles older than 7 days."""

import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def cleanup_old_articles():
    """Remove articles older than 7 days."""
    print("\n" + "="*70)
    print("CLEANING UP ARTICLES OLDER THAN 7 DAYS")
    print("="*70)
    
    now = datetime.utcnow()
    cutoff_date = now - timedelta(days=7)
    
    print(f"\nCurrent time: {now.isoformat()}")
    print(f"Cutoff date: {cutoff_date.isoformat()}")
    
    # Count old articles
    result = session.execute(text("""
        SELECT COUNT(*) as old_count
        FROM news_raw
        WHERE published_at < :cutoff_date
    """), {"cutoff_date": cutoff_date})
    
    old_count = result.scalar()
    print(f"\nArticles to delete: {old_count}")
    
    if old_count > 0:
        # Delete old articles
        session.execute(text("""
            DELETE FROM news_raw
            WHERE published_at < :cutoff_date
        """), {"cutoff_date": cutoff_date})
        
        session.commit()
        print(f"[OK] Deleted {old_count} articles older than 7 days")
    else:
        print("[OK] No articles older than 7 days found")
    
    # Verify
    result = session.execute(text("""
        SELECT COUNT(*) as total
        FROM news_raw
    """))
    
    total = result.scalar()
    print(f"\nRemaining articles: {total}")
    
    print("\n" + "="*70)
    session.close()

if __name__ == '__main__':
    cleanup_old_articles()
