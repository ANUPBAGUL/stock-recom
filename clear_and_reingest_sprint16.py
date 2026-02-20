"""Sprint 16: Clear and re-ingest news with expanded mapping"""

import sqlite3
from pathlib import Path

db_path = Path("stock_predictions.db")

if not db_path.exists():
    print("[ERROR] Database not found")
    exit(1)

print("=" * 70)
print("SPRINT 16: CLEAR AND RE-INGEST NEWS")
print("=" * 70)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Clear tables
print("\n1. Clearing news tables...")
cursor.execute("DELETE FROM news_raw")
cursor.execute("DELETE FROM news_sentiment")
cursor.execute("DELETE FROM news_signal")
conn.commit()
print("  [OK] Tables cleared")

# Verify cleared
cursor.execute("SELECT COUNT(*) FROM news_raw")
count = cursor.fetchone()[0]
print(f"  [OK] news_raw: {count} rows")

cursor.execute("SELECT COUNT(*) FROM news_sentiment")
count = cursor.fetchone()[0]
print(f"  [OK] news_sentiment: {count} rows")

cursor.execute("SELECT COUNT(*) FROM news_signal")
count = cursor.fetchone()[0]
print(f"  [OK] news_signal: {count} rows")

conn.close()

print("\n2. Ready for re-ingestion:")
print("  [OK] Tables cleared")
print("  [OK] Mapping expanded (SBIN, BAJAJFINSV added)")
print("  [OK] Ready to run ingestion scheduler")

print("\n" + "=" * 70)
print("NEXT STEP: Start server to trigger ingestion scheduler")
print("=" * 70)
