#!/usr/bin/env python3
"""Clean database - delete all data."""

import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def clean_database():
    """Delete all data from database."""
    print("\n" + "="*70)
    print("CLEANING DATABASE")
    print("="*70)
    
    tables = [
        'news_raw',
        'news_sentiment',
        'news_signal',
        'signals',
        'predictions',
        'signal_performance',
        'market_regime',
        'filtered_moves',
        'prices_raw',
        'signal_weights',
        'failed_jobs'
    ]
    
    print("\nDeleting data from tables:")
    total_deleted = 0
    
    for table in tables:
        try:
            result = session.execute(text(f"DELETE FROM {table}"))
            deleted = result.rowcount
            total_deleted += deleted
            if deleted > 0:
                print(f"  {table:<25s}: {deleted:>6d} records deleted")
            else:
                print(f"  {table:<25s}: 0 records")
        except Exception as e:
            print(f"  {table:<25s}: [SKIP] {str(e)[:40]}")
    
    session.commit()
    
    print("\n" + "-"*70)
    print(f"Total records deleted: {total_deleted}")
    print("-"*70)
    
    # Verify
    print("\nVerifying cleanup:")
    for table in tables:
        try:
            result = session.execute(text(f"SELECT COUNT(*) FROM {table}"))
            count = result.scalar()
            print(f"  {table:<25s}: {count:>6d} records")
        except:
            pass
    
    print("\n" + "="*70)
    print("DATABASE CLEANED - READY FOR FRESH START")
    print("="*70 + "\n")
    
    session.close()

if __name__ == '__main__':
    clean_database()
