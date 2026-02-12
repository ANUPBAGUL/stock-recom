#!/usr/bin/env python3
"""Create signals directly from news data."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import NewsRaw, NewsSignal
from common.config import config
from datetime import datetime

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

indian_stocks = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT']

print("[*] Creating signals from news data...")

for symbol in indian_stocks:
    # Get news count
    news_count = db.query(NewsRaw).filter(NewsRaw.symbol == symbol).count()
    
    if news_count == 0:
        print(f"[-] {symbol}: No news")
        continue
    
    # Create a simple signal
    signal = NewsSignal(
        symbol=symbol,
        direction='BUY' if news_count > 30 else 'HOLD',
        strength=min(news_count / 100, 1.0),
        news_count=news_count,
        avg_sentiment=0.3,
        positive_count=news_count // 2,
        negative_count=news_count // 4,
        neutral_count=news_count // 4,
        avg_impact=0.5,
        sentiment_trend='stable',
        reason=f'{news_count} articles found',
        detected_at=datetime.utcnow()
    )
    
    db.add(signal)
    print(f"[OK] {symbol}: {news_count} articles -> {signal.direction}")

db.commit()
print("[OK] Done!")
db.close()
