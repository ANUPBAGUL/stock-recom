#!/usr/bin/env python3
"""Check database data."""

from sqlalchemy import create_engine, text
from common.config import config

engine = create_engine(config.DATABASE_URL)

print("Database Data Check")
print("=" * 60)

with engine.connect() as conn:
    tables = ['news_raw', 'news_sentiment', 'news_signal', 'predictions', 'signals']
    
    for table in tables:
        try:
            result = conn.execute(text(f'SELECT COUNT(*) FROM {table}'))
            count = result.scalar()
            print(f"{table}: {count} rows")
        except Exception as e:
            print(f"{table}: Error - {str(e)[:50]}")

print("\n" + "=" * 60)
print("Summary:")

with engine.connect() as conn:
    total = 0
    for table in tables:
        try:
            result = conn.execute(text(f'SELECT COUNT(*) FROM {table}'))
            count = result.scalar()
            total += count
        except:
            pass
    
    if total == 0:
        print("Database is EMPTY - No data found")
    else:
        print(f"Database has DATA - Total rows: {total}")
