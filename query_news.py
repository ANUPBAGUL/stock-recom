#!/usr/bin/env python3
"""Query news from database."""

from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import NewsRaw
from common.config import config
import json
from datetime import datetime

def query_news():
    """Query and display all news."""
    try:
        engine = create_engine(config.DATABASE_URL)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        # Get all news ordered by most recent first
        news_items = db.query(NewsRaw).order_by(desc(NewsRaw.published_at)).all()
        
        if not news_items:
            print("No news found in database")
            return
        
        print(f"\nFound {len(news_items)} news items\n")
        print("=" * 100)
        
        for news in news_items:
            print(f"\nSymbol: {news.symbol}")
            print(f"Title: {news.title}")
            print(f"Description: {news.description}")
            print(f"Source: {news.source}")
            print(f"URL: {news.url}")
            print(f"Sentiment: {news.sentiment}")
            print(f"Published: {news.published_at}")
            print(f"Stored: {news.created_at}")
            print("-" * 100)
        
        print(f"\nTotal news items: {len(news_items)}")
        
        # Group by symbol
        print("\n" + "=" * 100)
        print("NEWS BY SYMBOL")
        print("=" * 100)
        
        symbols = {}
        for news in news_items:
            if news.symbol not in symbols:
                symbols[news.symbol] = []
            symbols[news.symbol].append(news)
        
        for symbol in sorted(symbols.keys()):
            print(f"\n{symbol}: {len(symbols[symbol])} news items")
            for news in symbols[symbol][:3]:  # Show first 3
                print(f"  - {news.title[:80]}...")
        
        db.close()
        
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure PostgreSQL is running and database is accessible")

if __name__ == "__main__":
    query_news()
