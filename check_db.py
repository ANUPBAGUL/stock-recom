import sqlite3
from pathlib import Path

db_path = Path("stock_predictions.db")

if not db_path.exists():
    print("[ERROR] Database file not found")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print(f"Database: {db_path}")
print(f"Tables found: {len(tables)}\n")

total_rows = 0
for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    total_rows += count
    status = "[DATA]" if count > 0 else "[EMPTY]"
    print(f"{status} {table_name}: {count} rows")

print(f"\nTotal rows: {total_rows}")
conn.close()
