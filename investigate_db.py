#!/usr/bin/env python3
"""Investigate database contents."""

from sqlalchemy import create_engine, text, inspect
from common.config import config

engine = create_engine(config.DATABASE_URL)

print("Database Investigation")
print("=" * 50)

inspector = inspect(engine)
tables = inspector.get_table_names()

print(f"\nTotal tables: {len(tables)}\n")

with engine.connect() as conn:
    for table in sorted(tables):
        result = conn.execute(text(f'SELECT COUNT(*) FROM {table}'))
        count = result.scalar()
        print(f"{table}: {count} rows")
        
        if count > 0 and table in ['news_raw', 'news_sentiment', 'news_signals']:
            print(f"  Sample data from {table}:")
            sample = conn.execute(text(f'SELECT * FROM {table} LIMIT 2'))
            for row in sample:
                print(f"    {row}")
