#!/usr/bin/env python3
"""Diagnostic script to check News Sentiment Service status."""

import sys
from datetime import datetime

def check_database():
    """Check database connection and tables."""
    try:
        from sqlalchemy import create_engine, inspect
        from common.config import config
        
        print("🔍 Checking Database Connection...")
        engine = create_engine(config.DATABASE_URL)
        
        with engine.connect() as conn:
            print("✅ Database connected")
        
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        print(f"\n📊 Available Tables: {len(tables)}")
        for table in tables:
            print(f"  - {table}")
        
        # Check news_signal table
        if 'news_signal' in tables:
            print("\n✅ news_signal table exists")
            
            from sqlalchemy.orm import sessionmaker
            Session = sessionmaker(bind=engine)
            db = Session()
            
            from models import NewsSignal
            count = db.query(NewsSignal).count()
            print(f"   Records: {count}")
            
            if count > 0:
                latest = db.query(NewsSignal).order_by(NewsSignal.detected_at.desc()).first()
                print(f"   Latest: {latest.symbol} - {latest.direction} at {latest.detected_at}")
            
            db.close()
        else:
            print("\n❌ news_signal table NOT found")
        
        # Check news_raw table
        if 'news_raw' in tables:
            print("\n✅ news_raw table exists")
            
            from sqlalchemy.orm import sessionmaker
            Session = sessionmaker(bind=engine)
            db = Session()
            
            from models import NewsRaw
            count = db.query(NewsRaw).count()
            print(f"   Records: {count}")
            
            db.close()
        else:
            print("\n❌ news_raw table NOT found")
        
        return True
        
    except Exception as e:
        print(f"❌ Database Error: {str(e)}")
        return False

def check_api():
    """Check if API is running."""
    try:
        import requests
        
        print("\n🔍 Checking API Endpoints...")
        
        endpoints = [
            ('http://localhost:8000/health', 'Health Check'),
            ('http://localhost:8000/api/news/signals/latest', 'Signals Endpoint'),
            ('http://localhost:8000/api/news/all', 'All News Endpoint'),
        ]
        
        for url, name in endpoints:
            try:
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    print(f"✅ {name}: {url}")
                else:
                    print(f"⚠️  {name}: Status {response.status_code}")
            except Exception as e:
                print(f"❌ {name}: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ API Check Error: {str(e)}")
        return False

def check_service():
    """Check News Sentiment Service."""
    try:
        print("\n🔍 Checking News Sentiment Service...")
        
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from common.config import config
        from services.news_sentiment_service import NewsSentimentService
        
        engine = create_engine(config.DATABASE_URL)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        service = NewsSentimentService({}, db)
        
        if service.health_check():
            print("✅ Service is healthy")
        else:
            print("❌ Service health check failed")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"❌ Service Check Error: {str(e)}")
        return False

def main():
    """Run all diagnostics."""
    print("=" * 60)
    print("News Sentiment Service - Diagnostic Report")
    print("=" * 60)
    print(f"Time: {datetime.now().isoformat()}\n")
    
    results = {
        'Database': check_database(),
        'API': check_api(),
        'Service': check_service(),
    }
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    for name, status in results.items():
        symbol = "✅" if status else "❌"
        print(f"{symbol} {name}")
    
    all_ok = all(results.values())
    print("\n" + ("✅ All systems operational" if all_ok else "❌ Some issues detected"))
    
    return 0 if all_ok else 1

if __name__ == '__main__':
    sys.exit(main())
