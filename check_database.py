import sqlite3
from datetime import datetime
import os

db_path = "stock_predictions.db"

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("=" * 80)
print("DATABASE DATA COLLECTION STATUS")
print("=" * 80)
print(f"Database: {db_path}")
print(f"Checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

total_records = 0
tables_with_data = 0

for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    total_records += count
    
    if count > 0:
        tables_with_data += 1
        status = "[HAS DATA]"
    else:
        status = "[EMPTY]"
    
    print(f"{table_name:30} | {count:10,} records | {status}")

print()
print("=" * 80)
print(f"Total Tables: {len(tables)}")
print(f"Tables with Data: {tables_with_data}")
print(f"Total Records: {total_records:,}")
print()

if total_records == 0:
    print("[WARNING] NO DATA COLLECTED YET")
    print("System is ready but hasn't started collecting data.")
    print("Start the server to begin data collection during market hours.")
else:
    print("[OK] DATA COLLECTION ACTIVE")
    print(f"{total_records:,} records collected across {tables_with_data} tables")

conn.close()
