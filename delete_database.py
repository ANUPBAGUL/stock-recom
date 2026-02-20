#!/usr/bin/env python3
"""Delete the database."""

import os
import time

db_path = "stock_predictions.db"

if os.path.exists(db_path):
    try:
        os.remove(db_path)
        print(f"[OK] Deleted {db_path}")
    except PermissionError:
        print(f"[ERROR] Database is locked. Close all connections and try again.")
        time.sleep(1)
        try:
            os.remove(db_path)
            print(f"[OK] Deleted {db_path}")
        except:
            print(f"[ERROR] Could not delete {db_path}")
else:
    print(f"[INFO] {db_path} not found")
