import sqlite3
from pathlib import Path

db_path = Path("stock_predictions.db")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("NEWS SENTIMENT SERVICE - STOCK MATCHING VERIFICATION")
print("=" * 70)

# Check news_raw distribution
print("\n1. NEWS_RAW TABLE - Articles by Symbol")
print("-" * 70)
cursor.execute("SELECT symbol, COUNT(*) as count FROM news_raw GROUP BY symbol ORDER BY count DESC")
rows = cursor.fetchall()
total = sum(r[1] for r in rows)
for symbol, count in rows:
    pct = (count / total * 100) if total > 0 else 0
    print(f"  {symbol:15} {count:4} articles ({pct:5.1f}%)")
print(f"  {'TOTAL':15} {total:4} articles")

# Check news_sentiment distribution
print("\n2. NEWS_SENTIMENT TABLE - Sentiment Analysis by Symbol")
print("-" * 70)
cursor.execute("""
    SELECT symbol, COUNT(*) as count, 
           ROUND(AVG(avg_sentiment), 3) as avg_sent,
           ROUND(AVG(avg_impact), 3) as avg_imp
    FROM news_sentiment 
    GROUP BY symbol 
    ORDER BY count DESC
""")
rows = cursor.fetchall()
for symbol, count, avg_sent, avg_imp in rows:
    print(f"  {symbol:15} {count:2} records | Sentiment: {avg_sent:6.3f} | Impact: {avg_imp:6.3f}")

# Check news_signal distribution
print("\n3. NEWS_SIGNAL TABLE - Signals by Symbol and Direction")
print("-" * 70)
cursor.execute("""
    SELECT symbol, direction, COUNT(*) as count,
           ROUND(AVG(strength), 3) as avg_strength
    FROM news_signal 
    GROUP BY symbol, direction 
    ORDER BY symbol, direction
""")
rows = cursor.fetchall()
for symbol, direction, count, avg_strength in rows:
    print(f"  {symbol:15} {direction:6} {count:2} signals | Avg Strength: {avg_strength:6.3f}")

# Check for data quality
print("\n4. DATA QUALITY CHECKS")
print("-" * 70)

# Check if all symbols in news_sentiment have corresponding news_raw
cursor.execute("SELECT DISTINCT symbol FROM news_sentiment")
sentiment_symbols = set(r[0] for r in cursor.fetchall())

cursor.execute("SELECT DISTINCT symbol FROM news_raw")
raw_symbols = set(r[0] for r in cursor.fetchall())

print(f"  Symbols in news_raw: {len(raw_symbols)}")
print(f"  Symbols in news_sentiment: {len(sentiment_symbols)}")
print(f"  Symbols in news_signal: {len(set(r[0] for r in cursor.execute('SELECT DISTINCT symbol FROM news_signal').fetchall()))}")

# Check for orphaned records
orphaned = sentiment_symbols - raw_symbols
if orphaned:
    print(f"  WARNING: Sentiment records without raw news: {orphaned}")
else:
    print(f"  OK: All sentiment records have corresponding raw news")

# Sample articles
print("\n5. SAMPLE ARTICLES (first 3)")
print("-" * 70)
cursor.execute("SELECT symbol, title, source FROM news_raw LIMIT 3")
for symbol, title, source in cursor.fetchall():
    print(f"  [{symbol}] {title[:60]}... ({source})")

conn.close()
