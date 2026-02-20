#!/usr/bin/env python3
"""Check how many stocks we're gathering news for."""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def check_news_coverage():
    """Check news coverage by stock."""
    print("\n" + "="*70)
    print("NEWS COLLECTION COVERAGE")
    print("="*70)
    
    # Get unique symbols with news
    result = session.execute(text("""
        SELECT symbol, COUNT(*) as article_count
        FROM news_raw
        GROUP BY symbol
        ORDER BY article_count DESC
    """))
    
    rows = result.fetchall()
    
    if not rows:
        print("\nNo news data found in database")
        session.close()
        return
    
    print(f"\nTotal Stocks with News: {len(rows)}")
    print(f"Total Articles: {sum(row[1] for row in rows)}")
    print("\n" + "-"*70)
    print(f"{'Symbol':<15} {'Articles':<15} {'Percentage':<15}")
    print("-"*70)
    
    total_articles = sum(row[1] for row in rows)
    
    for symbol, count in rows:
        percentage = (count / total_articles) * 100
        print(f"{symbol:<15} {count:<15} {percentage:>6.1f}%")
    
    print("-"*70)
    print(f"{'TOTAL':<15} {total_articles:<15} {'100.0%':>6}")
    
    # Check configured stocks
    print("\n" + "="*70)
    print("CONFIGURED STOCKS (from main.py)")
    print("="*70)
    configured = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']
    print(f"\nConfigured: {len(configured)} stocks")
    for stock in configured:
        print(f"  - {stock}")
    
    # Check coverage
    print("\n" + "="*70)
    print("COVERAGE STATUS")
    print("="*70)
    collected_symbols = [row[0] for row in rows]
    
    covered = [s for s in configured if s in collected_symbols]
    missing = [s for s in configured if s not in collected_symbols]
    
    print(f"\nCovered: {len(covered)}/{len(configured)}")
    for stock in covered:
        count = next(row[1] for row in rows if row[0] == stock)
        print(f"  [OK] {stock}: {count} articles")
    
    if missing:
        print(f"\nMissing: {len(missing)}/{len(configured)}")
        for stock in missing:
            print(f"  [NO] {stock}: 0 articles")
    
    print("\n" + "="*70)
    session.close()

if __name__ == '__main__':
    check_news_coverage()
