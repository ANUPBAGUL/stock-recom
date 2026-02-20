"""Database inspection script for Data Ingestion Service."""

import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///stock_predictions.db"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def inspect_database():
    """Inspect database schema and data."""
    inspector = inspect(engine)
    
    print("\n" + "="*80)
    print("DATABASE INSPECTION REPORT")
    print("="*80)
    
    # List all tables
    tables = inspector.get_table_names()
    print(f"\nTotal Tables: {len(tables)}")
    print("\nTables:")
    for table in sorted(tables):
        print(f"  - {table}")
    
    # Inspect ingestion-related tables
    ingestion_tables = ['prices_raw', 'news_raw', 'failed_jobs']
    
    for table_name in ingestion_tables:
        if table_name in tables:
            print(f"\n{'-'*80}")
            print(f"TABLE: {table_name}")
            print(f"{'-'*80}")
            
            # Get columns
            columns = inspector.get_columns(table_name)
            print(f"\nColumns ({len(columns)}):")
            for col in columns:
                print(f"  - {col['name']}: {col['type']}")
            
            # Get row count
            with engine.connect() as conn:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                count = result.scalar()
                print(f"\nRow Count: {count}")
                
                # Get sample data
                if count > 0:
                    result = conn.execute(text(f"SELECT * FROM {table_name} LIMIT 5"))
                    rows = result.fetchall()
                    print(f"\nSample Data (first 5 rows):")
                    for i, row in enumerate(rows, 1):
                        print(f"  Row {i}: {dict(row)}")
                
                # Get statistics
                if table_name == 'prices_raw':
                    result = conn.execute(text("""
                        SELECT 
                            COUNT(DISTINCT symbol) as unique_symbols,
                            MIN(timestamp) as earliest_data,
                            MAX(timestamp) as latest_data,
                            COUNT(DISTINCT source) as sources
                        FROM prices_raw
                    """))
                    stats = result.fetchone()
                    print(f"\nStatistics:")
                    print(f"  - Unique Symbols: {stats[0]}")
                    print(f"  - Earliest Data: {stats[1]}")
                    print(f"  - Latest Data: {stats[2]}")
                    print(f"  - Data Sources: {stats[3]}")
                
                elif table_name == 'news_raw':
                    result = conn.execute(text("""
                        SELECT 
                            COUNT(DISTINCT symbol) as unique_symbols,
                            MIN(published_at) as earliest_news,
                            MAX(published_at) as latest_news,
                            COUNT(DISTINCT source) as sources
                        FROM news_raw
                    """))
                    stats = result.fetchone()
                    print(f"\nStatistics:")
                    print(f"  - Unique Symbols: {stats[0]}")
                    print(f"  - Earliest News: {stats[1]}")
                    print(f"  - Latest News: {stats[2]}")
                    print(f"  - News Sources: {stats[3]}")
                
                elif table_name == 'failed_jobs':
                    result = conn.execute(text("""
                        SELECT 
                            job_type,
                            COUNT(*) as count
                        FROM failed_jobs
                        GROUP BY job_type
                    """))
                    stats = result.fetchall()
                    print(f"\nFailed Jobs by Type:")
                    for job_type, count in stats:
                        print(f"  - {job_type}: {count}")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    inspect_database()
