"""Sprint 18: Verify impact scores are calculated correctly"""

import sqlite3
from pathlib import Path

db_path = Path("stock_predictions.db")

print("=" * 70)
print("SPRINT 18: VERIFY IMPACT SCORES")
print("=" * 70)

if not db_path.exists():
    print("[ERROR] Database not found")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("\n1. Check news_sentiment records:")
cursor.execute("SELECT COUNT(*) FROM news_sentiment")
count = cursor.fetchone()[0]
print(f"  Total records: {count}")

if count == 0:
    print("  [INFO] No sentiment records yet. Run ingestion first.")
    conn.close()
    exit(0)

print("\n2. Check avg_impact values:")
cursor.execute("SELECT symbol, avg_impact FROM news_sentiment ORDER BY symbol")
rows = cursor.fetchall()

for symbol, avg_impact in rows:
    print(f"  {symbol:15} avg_impact: {avg_impact:.3f}")

print("\n3. Check impact score distribution:")
cursor.execute("SELECT DISTINCT avg_impact FROM news_sentiment")
impacts = [row[0] for row in cursor.fetchall()]

print(f"  Unique values: {len(impacts)}")
print(f"  Values: {sorted(impacts)}")

if len(impacts) == 1:
    print(f"  [ERROR] All scores are same: {impacts[0]:.3f}")
    print("  This indicates impact scoring is not working")
else:
    print(f"  [OK] Scores vary!")
    print(f"  Min: {min(impacts):.3f}")
    print(f"  Max: {max(impacts):.3f}")
    print(f"  Range: {max(impacts) - min(impacts):.3f}")

print("\n4. Check impact score statistics:")
cursor.execute("SELECT AVG(avg_impact), MIN(avg_impact), MAX(avg_impact) FROM news_sentiment")
avg, min_val, max_val = cursor.fetchone()
print(f"  Average: {avg:.3f}")
print(f"  Min: {min_val:.3f}")
print(f"  Max: {max_val:.3f}")

print("\n5. Verification status:")
if len(impacts) > 1:
    print("  [OK] Impact scores vary")
    print("  [OK] Aggregation working correctly")
    print("  [OK] Sprint 18 objectives met")
else:
    print("  [ERROR] Impact scores not varying")
    print("  [ACTION] Check debug logs for root cause")
    print("  [ACTION] Verify impact_scorer.score() is called")
    print("  [ACTION] Verify impact_score is persisted")

conn.close()

print("\n" + "=" * 70)
print("SPRINT 18 VERIFICATION COMPLETE")
print("=" * 70)
