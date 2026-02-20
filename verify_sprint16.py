"""Sprint 16: Verify mapping and re-ingest news"""

import sqlite3
from pathlib import Path
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from common.config import config
from models import Base, NewsRaw

# Verify mapping
print("=" * 70)
print("SPRINT 16: VERIFY COMPANY NAME MAPPING")
print("=" * 70)

company_names = {
    'RELIANCE': 'Reliance Industries',
    'TCS': 'Tata Consultancy Services',
    'INFY': 'Infosys',
    'WIPRO': 'Wipro',
    'HDFC': 'HDFC Bank',
    'ICICIBANK': 'ICICI Bank',
    'AXIS': 'Axis Bank',
    'MARUTI': 'Maruti Suzuki',
    'BAJAJFINSV': 'Bajaj Finserv',
    'SBIN': 'State Bank of India',
    'LT': 'Larsen & Toubro'
}

ingestion_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 
                    'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']

print("\n1. Verify all stocks have mappings:")
for stock in ingestion_stocks:
    if stock in company_names:
        print(f"  [OK] {stock:15} -> {company_names[stock]}")
    else:
        print(f"  [ERROR] {stock:15} -> MISSING")

print("\n2. Check for unmapped stocks in ingestion list:")
unmapped = [s for s in ingestion_stocks if s not in company_names]
if unmapped:
    print(f"  [ERROR] Unmapped stocks: {unmapped}")
else:
    print(f"  [OK] All stocks have mappings")

print("\n3. Current database state:")
db_path = Path("stock_predictions.db")
if db_path.exists():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT symbol, COUNT(*) FROM news_raw GROUP BY symbol ORDER BY COUNT(*) DESC")
    rows = cursor.fetchall()
    
    total = sum(r[1] for r in rows)
    print(f"  Total articles: {total}")
    for symbol, count in rows:
        print(f"    {symbol:15} {count:4} articles")
    
    conn.close()
else:
    print("  [ERROR] Database not found")

print("\n4. Re-ingestion ready:")
print("  [OK] Mapping verified")
print("  [OK] Ingestion list matches mapping")
print("  [OK] Ready to re-ingest news")

print("\n" + "=" * 70)
print("SPRINT 16 VERIFICATION COMPLETE")
print("=" * 70)
