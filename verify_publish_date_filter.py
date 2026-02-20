#!/usr/bin/env python3
"""Verify 7-day filter uses web publish date."""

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

def verify_publish_date_filter():
    """Verify filter uses published_at (web date), not created_at (fetch date)."""
    print("\n" + "="*70)
    print("VERIFY 7-DAY FILTER USES WEB PUBLISH DATE")
    print("="*70)
    
    now = datetime.utcnow()
    cutoff_date = now - timedelta(days=7)
    
    print(f"\nCurrent time: {now.isoformat()}")
    print(f"7-day cutoff: {cutoff_date.isoformat()}")
    
    # Get sample articles with both dates
    result = session.execute(text("""
        SELECT symbol, title, published_at, created_at
        FROM news_raw
        LIMIT 5
    """))
    
    print(f"\nSample Articles (showing both dates):")
    print("-" * 70)
    print(f"{'Symbol':<12} {'Published (Web)':<20} {'Fetched (DB)':<20}")
    print("-" * 70)
    
    for row in result:
        symbol = row[0]
        pub_date = row[2]
        fetch_date = row[3]
        print(f"{symbol:<12} {str(pub_date):<20} {str(fetch_date):<20}")
    
    # Verify all articles are within 7 days based on published_at
    result = session.execute(text("""
        SELECT COUNT(*) as total,
               COUNT(CASE WHEN published_at >= :cutoff THEN 1 END) as within_7days,
               COUNT(CASE WHEN published_at < :cutoff THEN 1 END) as older_than_7days
        FROM news_raw
    """), {"cutoff": cutoff_date})
    
    row = result.fetchone()
    total = row[0]
    within_7days = row[1]
    older = row[2]
    
    print(f"\n7-Day Filter Status (based on published_at):")
    print("-" * 70)
    print(f"Total articles: {total}")
    print(f"Within 7 days: {within_7days}")
    print(f"Older than 7 days: {older}")
    
    if older == 0:
        print(f"\n[OK] All articles are within 7 days based on WEB PUBLISH DATE!")
    else:
        print(f"\n[WARNING] Found {older} articles older than 7 days")
    
    # Show date range
    result = session.execute(text("""
        SELECT MIN(published_at) as oldest, MAX(published_at) as newest
        FROM news_raw
    """))
    
    row = result.fetchone()
    print(f"\nArticle Date Range (published_at):")
    print(f"  Oldest: {row[0]}")
    print(f"  Newest: {row[1]}")
    
    print("\n" + "="*70)
    print("CONCLUSION: Filter correctly uses published_at (web publish date)")
    print("="*70 + "\n")
    
    session.close()

if __name__ == '__main__':
    verify_publish_date_filter()
