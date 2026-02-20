#!/usr/bin/env python3
"""
Database Data Collection Inspector
"""

import sys
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def inspect_database():
    from common.config import config
    from models import Base
    
    engine = create_engine(config.DATABASE_URL)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    print("\n" + "="*70)
    print("DATABASE DATA COLLECTION INSPECTION")
    print("="*70 + "\n")
    
    try:
        # Check database connection
        result = db.execute(text("SELECT 1"))
        print("[OK] Database connection successful\n")
        
        # Get all tables
        inspector = db.execute(text("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """))
        tables = [row[0] for row in inspector]
        print(f"[INFO] Total tables: {len(tables)}")
        print(f"[INFO] Tables: {', '.join(tables)}\n")
        
        # Check each table for data
        print("="*70)
        print("TABLE DATA SUMMARY")
        print("="*70 + "\n")
        
        for table in tables:
            try:
                count = db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                print(f"[{table}]")
                print(f"  Total records: {count}")
                
                if count > 0:
                    # Get sample data
                    if table == "prices_raw":
                        result = db.execute(text(f"""
                            SELECT symbol, COUNT(*) as count, 
                                   MIN(timestamp) as oldest, 
                                   MAX(timestamp) as newest
                            FROM {table}
                            GROUP BY symbol
                            ORDER BY count DESC
                            LIMIT 5
                        """))
                        print("  Top symbols by record count:")
                        for row in result:
                            print(f"    - {row[0]}: {row[1]} records (from {row[2]} to {row[3]})")
                    
                    elif table == "signals":
                        result = db.execute(text(f"""
                            SELECT signal_type, COUNT(*) as count,
                                   MIN(detected_at) as oldest,
                                   MAX(detected_at) as newest
                            FROM {table}
                            GROUP BY signal_type
                            ORDER BY count DESC
                        """))
                        print("  Signals by type:")
                        for row in result:
                            print(f"    - {row[0]}: {row[1]} signals (from {row[2]} to {row[3]})")
                    
                    elif table == "predictions":
                        result = db.execute(text(f"""
                            SELECT COUNT(*) as total,
                                   COUNT(CASE WHEN action='BUY' THEN 1 END) as buys,
                                   COUNT(CASE WHEN action='SELL' THEN 1 END) as sells,
                                   COUNT(CASE WHEN action='HOLD' THEN 1 END) as holds,
                                   MIN(predicted_at) as oldest,
                                   MAX(predicted_at) as newest
                            FROM {table}
                        """))
                        row = result.fetchone()
                        print(f"  Predictions breakdown:")
                        print(f"    - Total: {row[0]}")
                        print(f"    - BUY: {row[1]}")
                        print(f"    - SELL: {row[2]}")
                        print(f"    - HOLD: {row[3]}")
                        print(f"    - Date range: {row[4]} to {row[5]}")
                    
                    elif table == "news_articles":
                        result = db.execute(text(f"""
                            SELECT COUNT(*) as total,
                                   COUNT(DISTINCT symbol) as symbols,
                                   MIN(published_at) as oldest,
                                   MAX(published_at) as newest
                            FROM {table}
                        """))
                        row = result.fetchone()
                        print(f"  News articles:")
                        print(f"    - Total: {row[0]}")
                        print(f"    - Unique symbols: {row[1]}")
                        print(f"    - Date range: {row[2]} to {row[3]}")
                    
                    elif table == "performance_outcomes":
                        result = db.execute(text(f"""
                            SELECT COUNT(*) as total,
                                   COUNT(CASE WHEN outcome='win' THEN 1 END) as wins,
                                   COUNT(CASE WHEN outcome='loss' THEN 1 END) as losses,
                                   COUNT(CASE WHEN outcome='breakeven' THEN 1 END) as breakeven,
                                   MIN(exit_time) as oldest,
                                   MAX(exit_time) as newest
                            FROM {table}
                        """))
                        row = result.fetchone()
                        if row[0] > 0:
                            print(f"  Performance outcomes:")
                            print(f"    - Total: {row[0]}")
                            print(f"    - Wins: {row[1]}")
                            print(f"    - Losses: {row[2]}")
                            print(f"    - Breakeven: {row[3]}")
                            print(f"    - Date range: {row[4]} to {row[5]}")
                    
                    else:
                        # Generic info for other tables
                        result = db.execute(text(f"SELECT * FROM {table} LIMIT 1"))
                        cols = [desc[0] for desc in result.description]
                        print(f"  Columns: {', '.join(cols)}")
                
                print()
            except Exception as e:
                print(f"  [ERROR] {str(e)}\n")
        
        # Data collection health check
        print("="*70)
        print("DATA COLLECTION HEALTH CHECK")
        print("="*70 + "\n")
        
        # Check prices_raw
        prices_count = db.execute(text("SELECT COUNT(*) FROM prices_raw")).scalar()
        if prices_count > 0:
            print("[OK] Price data is being collected")
            recent = db.execute(text("""
                SELECT MAX(timestamp) FROM prices_raw
            """)).scalar()
            print(f"     Latest price data: {recent}")
        else:
            print("[WARN] No price data collected yet")
        
        # Check signals
        signals_count = db.execute(text("SELECT COUNT(*) FROM signals")).scalar()
        if signals_count > 0:
            print("[OK] Signals are being generated")
            recent = db.execute(text("""
                SELECT MAX(detected_at) FROM signals
            """)).scalar()
            print(f"     Latest signal: {recent}")
        else:
            print("[WARN] No signals generated yet")
        
        # Check predictions
        predictions_count = db.execute(text("SELECT COUNT(*) FROM predictions")).scalar()
        if predictions_count > 0:
            print("[OK] Predictions are being made")
            recent = db.execute(text("""
                SELECT MAX(predicted_at) FROM predictions
            """)).scalar()
            print(f"     Latest prediction: {recent}")
        else:
            print("[WARN] No predictions made yet")
        
        # Check news
        news_count = db.execute(text("SELECT COUNT(*) FROM news_raw")).scalar()
        if news_count > 0:
            print("[OK] News data is being collected")
            recent = db.execute(text("""
                SELECT MAX(published_at) FROM news_raw
            """)).scalar()
            print(f"     Latest news: {recent}")
        else:
            print("[WARN] No news data collected yet")
        
        # Check performance
        perf_count = db.execute(text("SELECT COUNT(*) FROM signal_performance")).scalar()
        if perf_count > 0:
            print("[OK] Performance data is being tracked")
            recent = db.execute(text("""
                SELECT MAX(timestamp) FROM signal_performance
            """)).scalar()
            print(f"     Latest outcome: {recent}")
        else:
            print("[INFO] No performance outcomes yet (normal if system just started)")
        
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        
        total_records = sum([
            db.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar() 
            for table in tables
        ])
        
        print(f"Total records in database: {total_records}")
        
        if prices_count > 0 and signals_count > 0:
            print("[OK] System is collecting and processing data properly")
            return True
        elif prices_count > 0:
            print("[OK] Price data collection working (signals will be generated during market hours)")
            return True
        else:
            print("[WARN] No data collected yet - system may need to be started")
            return False
        
    except Exception as e:
        print(f"[ERROR] Database inspection failed: {str(e)}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = inspect_database()
    sys.exit(0 if success else 1)
