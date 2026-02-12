#!/usr/bin/env python3
"""Check database status."""

import os
from sqlalchemy import create_engine, inspect
from common.config import config

db_file = 'stock_predictions.db'

print('Database Status Check')
print('=' * 50)

# Check file
if os.path.exists(db_file):
    size = os.path.getsize(db_file)
    print(f'File: {db_file}')
    print(f'Size: {size} bytes')
else:
    print(f'File: {db_file} - NOT FOUND')
    exit(1)

# Check tables
try:
    engine = create_engine(config.DATABASE_URL)
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    print(f'Tables: {len(tables)}')
    if tables:
        for table in sorted(tables):
            print(f'  - {table}')
    else:
        print('  No tables created')
except Exception as e:
    print(f'Error: {e}')
