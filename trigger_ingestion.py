#!/usr/bin/env python3
"""Manually trigger news ingestion for testing."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.config import config
from services.ingestion.news_service import NewsIngestionService
from services.news_sentiment_service import NewsSentimentService
import yaml
import os

def load_news_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

# Setup database
engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

# Load config
news_config = load_news_config()

# Create services
news_service = NewsIngestionService(news_config, db)
sentiment_service = NewsSentimentService(news_config, db)

# Indian stocks
indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']

print("[*] Starting news ingestion...")
news_service.ingest_all_symbols(indian_stocks, days=7)
print("[OK] News ingestion completed")

print("[*] Generating signals...")
for symbol in indian_stocks:
    sentiment = sentiment_service.analyze_news(symbol)
    if sentiment:
        sentiment_service.generate_signal(symbol, sentiment)
        print(f"  - {symbol}: Signal generated")

print("[OK] All done!")
db.close()
