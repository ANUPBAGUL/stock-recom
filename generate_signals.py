#!/usr/bin/env python3
"""Generate signals from existing news data."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.config import config
from services.news_sentiment_service import NewsSentimentService
import yaml
import os
import traceback

def load_news_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

news_config = load_news_config()
sentiment_service = NewsSentimentService(news_config, db)

indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']

print("[*] Generating signals from existing news...")
for symbol in indian_stocks:
    try:
        print(f"\n[*] Processing {symbol}...")
        sentiment = sentiment_service.analyze_news(symbol)
        if sentiment:
            print(f"  [OK] Sentiment: {sentiment.avg_sentiment:.3f}")
            signal = sentiment_service.generate_signal(symbol, sentiment)
            if signal:
                print(f"  [OK] Signal: {signal.direction} (strength: {signal.strength:.3f})")
            else:
                print(f"  [-] No signal generated")
        else:
            print(f"  [-] No sentiment data")
    except Exception as e:
        print(f"  [ERROR] {e}")
        traceback.print_exc()

print("\n[OK] Done!")
db.close()
