#!/usr/bin/env python3
"""Delete database file."""

import os
import sys

db_file = 'stock_predictions.db'

if os.path.exists(db_file):
    try:
        os.remove(db_file)
        print(f'Deleted: {db_file}')
    except Exception as e:
        print(f'Error: {e}')
        sys.exit(1)
else:
    print(f'{db_file} does not exist')
