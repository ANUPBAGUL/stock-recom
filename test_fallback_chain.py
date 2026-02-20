#!/usr/bin/env python3
"""Test complete fallback chain: NewsAPI -> Google News."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from services.ingestion.news_service import NewsIngestionService

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def test_fallback_chain():
    """Test fallback chain."""
    print("\n" + "="*60)
    print("Testing Fallback Chain: NewsAPI -> Google News")
    print("="*60)
    
    config = {
        'news_api': {
            'api_key': os.getenv('NEWSAPI_KEY', ''),
            'timeout': 10
        }
    }
    
    service = NewsIngestionService(config, session)
    symbols = ['RELIANCE', 'TCS', 'INFY']
    
    print("\nIngesting news with automatic fallback...")
    print("-" * 60)
    
    for symbol in symbols:
        print(f"\n[{symbol}]")
        count = service.ingest_news(symbol, days=7)
        print(f"  Ingested: {count} articles")
    
    print("\n" + "="*60)
    print("Fallback Chain Test Complete")
    print("="*60 + "\n")
    
    session.close()

if __name__ == '__main__':
    test_fallback_chain()
