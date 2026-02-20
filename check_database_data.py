#!/usr/bin/env python3
"""Check database for collected data."""

import os
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Load environment
from dotenv import load_dotenv
load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def check_table_data(table_name):
    """Check data in a table."""
    try:
        result = session.execute(text(f"SELECT COUNT(*) as count FROM {table_name}"))
        count = result.scalar()
        
        # Get sample data
        sample = session.execute(text(f"SELECT * FROM {table_name} LIMIT 3"))
        rows = sample.fetchall()
        
        print(f"\n{'-'*60}")
        print(f"Table: {table_name}")
        print(f"{'-'*60}")
        print(f"Total Records: {count}")
        
        if rows:
            print(f"\nSample Data (first 3 rows):")
            for row in rows:
                print(f"  {row}")
        
        return count
    except Exception as e:
        print(f"\nError checking {table_name}: {str(e)}")
        return 0

def main():
    """Check all tables."""
    print(f"\nDatabase Check - {DATABASE_URL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    
    tables = [
        'news_raw',
        'news_sentiment',
        'market_data',
        'candles',
        'signals',
        'predictions',
        'performance_metrics',
        'learning_updates',
        'audit_trail',
        'risk_assessments',
        'explainability_logs'
    ]
    
    total_records = {}
    for table in tables:
        total_records[table] = check_table_data(table)
    
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    for table, count in total_records.items():
        status = "[OK]" if count > 0 else "[EMPTY]"
        print(f"{status} {table:30s}: {count:6d} records")
    
    total = sum(total_records.values())
    print(f"\nTotal Records Across All Tables: {total}")
    
    session.close()

if __name__ == '__main__':
    main()
