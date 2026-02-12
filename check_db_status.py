#!/usr/bin/env python3
"""Check News Sentiment database status."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from common.config import config

def main():
    print("\n" + "="*80)
    print("NEWS SENTIMENT & IMPACT SERVICE - DATABASE STATUS")
    print("="*80 + "\n")
    
    print("Database Configuration:")
    print(f"  URL: {config.DATABASE_URL}")
    
    # Try to connect
    print("\nAttempting connection...")
    try:
        from sqlalchemy import create_engine
        engine = create_engine(config.DATABASE_URL)
        with engine.connect() as conn:
            print("  SUCCESS: Database connection established")
            
            # Try to query tables
            from sqlalchemy.orm import sessionmaker
            from models import NewsRaw, NewsSentiment, NewsSignal
            
            Session = sessionmaker(bind=engine)
            db = Session()
            
            news_raw_count = db.query(NewsRaw).count()
            sentiment_count = db.query(NewsSentiment).count()
            signal_count = db.query(NewsSignal).count()
            
            print("\nDatabase Tables:")
            print(f"  NewsRaw (articles): {news_raw_count}")
            print(f"  NewsSentiment (analysis): {sentiment_count}")
            print(f"  NewsSignal (trading signals): {signal_count}")
            
            if news_raw_count > 0:
                print("\nLatest Articles:")
                latest = db.query(NewsRaw).order_by(NewsRaw.created_at.desc()).limit(3).all()
                for i, n in enumerate(latest, 1):
                    print(f"  {i}. {n.symbol}: {n.title[:60]}...")
            
            if signal_count > 0:
                print("\nLatest Signals:")
                latest_signals = db.query(NewsSignal).order_by(NewsSignal.detected_at.desc()).limit(3).all()
                for i, s in enumerate(latest_signals, 1):
                    print(f"  {i}. {s.symbol}: {s.direction} (Strength: {s.strength:.2f})")
            
            db.close()
            
    except Exception as e:
        print(f"  FAILED: {str(e)}")
        print("\nDatabase Setup Required:")
        print("  1. Start PostgreSQL server")
        print("  2. Create database: stock_predictions")
        print("  3. Update .env with correct credentials")
        print("  4. Run migrations: alembic upgrade head")
        return False
    
    print("\n" + "="*80 + "\n")
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
