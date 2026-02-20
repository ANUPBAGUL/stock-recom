"""Sprint 18: Debug impact score calculation"""

import sqlite3
import logging
from pathlib import Path
from datetime import datetime, timezone, timedelta

logging.basicConfig(level=logging.DEBUG)

db_path = Path("stock_predictions.db")

print("=" * 70)
print("SPRINT 18: DEBUG IMPACT SCORES")
print("=" * 70)

if not db_path.exists():
    print("[ERROR] Database not found")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n1. Check news_sentiment records:")
cursor.execute("SELECT symbol, avg_impact FROM news_sentiment")
rows = cursor.fetchall()

if not rows:
    print("  [INFO] No sentiment records yet")
    conn.close()
    exit(0)

print(f"  Total records: {len(rows)}")
for symbol, avg_impact in rows:
    print(f"  {symbol:15} avg_impact: {avg_impact:.3f}")

print("\n2. Check impact score distribution:")
cursor.execute("SELECT DISTINCT avg_impact FROM news_sentiment")
impacts = [row[0] for row in cursor.fetchall()]

if len(impacts) == 1:
    print(f"  [WARNING] All scores are same: {impacts[0]:.3f}")
    print("  This suggests impact scoring is not working correctly")
else:
    print(f"  [OK] Scores vary: {len(impacts)} different values")
    print(f"  Range: {min(impacts):.3f} to {max(impacts):.3f}")

print("\n3. Check news_raw articles:")
cursor.execute("SELECT COUNT(*) FROM news_raw")
count = cursor.fetchone()[0]
print(f"  Total articles: {count}")

if count > 0:
    cursor.execute("SELECT symbol, COUNT(*) FROM news_raw GROUP BY symbol")
    rows = cursor.fetchall()
    for symbol, cnt in rows:
        print(f"  {symbol:15} {cnt:4} articles")

print("\n4. Possible causes of 0.500 impact scores:")
print("  - Impact scorer not called during sentiment analysis")
print("  - Impact score not persisted in article dict")
print("  - Aggregation using default value (0.5)")
print("  - Database default value")

print("\n5. Next steps:")
print("  1. Check news_sentiment_service.py aggregation logic")
print("  2. Verify impact_scorer.score() is called")
print("  3. Check if impact_score is stored in article dict")
print("  4. Run sentiment analysis with debug logging enabled")

conn.close()

print("\n" + "=" * 70)
print("SPRINT 18 DEBUG COMPLETE")
print("=" * 70)
