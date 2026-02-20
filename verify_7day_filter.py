#!/usr/bin/env python3
"""Verify 7-day news filter is working."""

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

def verify_7day_filter():
    """Verify only 7-day old articles are in database."""
    print("\n" + "="*70)
    print("7-DAY NEWS FILTER VERIFICATION")
    print("="*70)
    
    now = datetime.utcnow()
    cutoff_date = now - timedelta(days=7)
    
    print(f"\nCurrent time: {now.isoformat()}")
    print(f"7-day cutoff: {cutoff_date.isoformat()}")
    
    # Get all articles
    result = session.execute(text("""
        SELECT COUNT(*) as total,
               MIN(published_at) as oldest,
               MAX(published_at) as newest
        FROM news_raw
    """))
    
    row = result.fetchone()
    total = row[0]
    oldest = row[1]
    newest = row[2]
    
    print(f"\nDatabase Statistics:")
    print(f"  Total articles: {total}")
    print(f"  Oldest article: {oldest}")
    print(f"  Newest article: {newest}")
    
    # Check for articles older than 7 days
    result = session.execute(text("""
        SELECT COUNT(*) as old_count
        FROM news_raw
        WHERE published_at < :cutoff_date
    """), {"cutoff_date": cutoff_date})
    
    old_count = result.scalar()
    
    print(f"\n7-Day Filter Status:")
    print(f"  Articles within 7 days: {total - old_count}")
    print(f"  Articles older than 7 days: {old_count}")
    
    if old_count > 0:
        print(f"\n[WARNING] Found {old_count} articles older than 7 days!")
        print("These should be cleaned up by the cleanup_old_articles() function")
        
        # Show oldest articles
        result = session.execute(text("""
            SELECT symbol, title, published_at
            FROM news_raw
            WHERE published_at < :cutoff_date
            ORDER BY published_at ASC
            LIMIT 5
        """), {"cutoff_date": cutoff_date})
        
        print("\nOldest articles (should be removed):")
        for row in result:
            age_days = (now - row[2]).days
            print(f"  {row[0]}: {row[1][:50]}... ({age_days} days old)")
    else:
        print(f"\n[OK] All articles are within 7-day window!")
    
    # Distribution by age
    print(f"\nArticle Age Distribution:")
    result = session.execute(text("""
        SELECT 
            CASE 
                WHEN published_at >= :day0 THEN '0-1 days'
                WHEN published_at >= :day1 THEN '1-2 days'
                WHEN published_at >= :day2 THEN '2-3 days'
                WHEN published_at >= :day3 THEN '3-4 days'
                WHEN published_at >= :day4 THEN '4-5 days'
                WHEN published_at >= :day5 THEN '5-6 days'
                WHEN published_at >= :day6 THEN '6-7 days'
                ELSE 'Older than 7 days'
            END as age_range,
            COUNT(*) as count
        FROM news_raw
        GROUP BY age_range
        ORDER BY age_range
    """), {
        "day0": now - timedelta(days=1),
        "day1": now - timedelta(days=2),
        "day2": now - timedelta(days=3),
        "day3": now - timedelta(days=4),
        "day4": now - timedelta(days=5),
        "day5": now - timedelta(days=6),
        "day6": now - timedelta(days=7),
    })
    
    for row in result:
        print(f"  {row[0]:<20s}: {row[1]:>5d} articles")
    
    print("\n" + "="*70)
    session.close()

if __name__ == '__main__':
    verify_7day_filter()
