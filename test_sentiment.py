#!/usr/bin/env python3
"""Test sentiment extraction directly."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import NewsRaw
from common.config import config
from services.news_sentiment_extractors_sentiment import SentimentExtractor
import yaml
import os

def load_news_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

news_config = load_news_config()
extractor = SentimentExtractor(news_config.get('sentiment_extraction', {}))

# Get news for RELIANCE
news_items = db.query(NewsRaw).filter(NewsRaw.symbol == 'RELIANCE').limit(3).all()

print(f"Found {len(news_items)} news items for RELIANCE\n")

for item in news_items:
    article = {
        'title': item.title,
        'description': item.description or ''
    }
    sentiment = extractor.extract(article)
    print(f"Title: {item.title[:60]}...")
    print(f"Sentiment: {sentiment}")
    print()

db.close()
