#!/usr/bin/env python3
"""Clean database for fresh analysis."""

from sqlalchemy import create_engine, text
from common.config import config

engine = create_engine(config.DATABASE_URL)

try:
    with engine.connect() as conn:
        tables_to_clean = ['news_signals', 'news_sentiment', 'news_raw']
        
        for table in tables_to_clean:
            try:
                conn.execute(text(f'DELETE FROM {table}'))
                print(f'Cleaned: {table}')
            except Exception as e:
                if 'no such table' in str(e):
                    print(f'Table does not exist: {table}')
                else:
                    raise
        
        conn.commit()
        print('Database ready for fresh analysis')
        
except Exception as e:
    print(f'Error: {e}')
