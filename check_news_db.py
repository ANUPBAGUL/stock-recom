#!/usr/bin/env python3
"""Check News Sentiment & Impact Service database."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from common.config import config
from models import NewsRaw, NewsSentiment, NewsSignal

def main():
    print("\n" + "="*80)
    print("NEWS SENTIMENT & IMPACT SERVICE - DATABASE CHECK")
    print("="*80 + "\n")
    
    try:
        engine = create_engine(config.DATABASE_URL)
        Session = sessionmaker(bind=engine)
        db = Session()
        
        # Check NewsRaw table
        print("NEWS RAW TABLE (Ingested Articles)")
        print("-" * 80)
        news_raw_count = db.query(NewsRaw).count()
        print(f"Total articles: {news_raw_count}")
        
        if news_raw_count > 0:
            news_raw = db.query(NewsRaw).order_by(NewsRaw.created_at.desc()).limit(5).all()
            for i, n in enumerate(news_raw, 1):
                print(f"\n{i}. {n.title[:70]}")
                print(f"   Symbol: {n.symbol}")
                print(f"   Source: {n.source}")
                print(f"   Published: {n.published_at}")
                print(f"   Sentiment: {n.sentiment}")
        
        # Check NewsSentiment table
        print("\n\nNEWS SENTIMENT TABLE (Sentiment Analysis)")
        print("-" * 80)
        sentiment_count = db.query(NewsSentiment).count()
        print(f"Total sentiment records: {sentiment_count}")
        
        if sentiment_count > 0:
            sentiments = db.query(NewsSentiment).order_by(NewsSentiment.created_at.desc()).limit(5).all()
            for i, s in enumerate(sentiments, 1):
                print(f"\n{i}. Symbol: {s.symbol}")
                print(f"   Period: {s.period_start} to {s.period_end}")
                print(f"   Total Articles: {s.total_articles}")
                print(f"   Positive: {s.positive_count} | Negative: {s.negative_count} | Neutral: {s.neutral_count}")
                print(f"   Avg Sentiment: {s.avg_sentiment:.3f}")
                print(f"   Sentiment Trend: {s.sentiment_trend}")
                print(f"   Avg Impact: {s.avg_impact:.3f}")
        
        # Check NewsSignal table
        print("\n\nNEWS SIGNAL TABLE (Trading Signals)")
        print("-" * 80)
        signal_count = db.query(NewsSignal).count()
        print(f"Total signals: {signal_count}")
        
        if signal_count > 0:
            signals = db.query(NewsSignal).order_by(NewsSignal.detected_at.desc()).limit(10).all()
            for i, sig in enumerate(signals, 1):
                print(f"\n{i}. {sig.symbol} - {sig.direction} (Strength: {sig.strength:.2f})")
                print(f"   News Count: {sig.news_count}")
                print(f"   Sentiment: {sig.avg_sentiment:.3f} | Trend: {sig.sentiment_trend}")
                print(f"   Positive: {sig.positive_count} | Negative: {sig.negative_count} | Neutral: {sig.neutral_count}")
                print(f"   Avg Impact: {sig.avg_impact:.3f}")
                print(f"   Reason: {sig.reason}")
                print(f"   Detected: {sig.detected_at}")
        
        # Summary statistics
        print("\n\n" + "="*80)
        print("SUMMARY STATISTICS")
        print("="*80)
        
        # Get unique symbols
        unique_symbols = db.query(NewsRaw.symbol).distinct().count()
        unique_sources = db.query(NewsRaw.source).distinct().count()
        
        print(f"\nNews Raw Table:")
        print(f"  Total articles: {news_raw_count}")
        print(f"  Unique symbols: {unique_symbols}")
        print(f"  Unique sources: {unique_sources}")
        
        print(f"\nNews Sentiment Table:")
        print(f"  Total sentiment records: {sentiment_count}")
        
        print(f"\nNews Signal Table:")
        print(f"  Total signals: {signal_count}")
        
        if signal_count > 0:
            buy_signals = db.query(NewsSignal).filter(NewsSignal.direction == 'BUY').count()
            sell_signals = db.query(NewsSignal).filter(NewsSignal.direction == 'SELL').count()
            hold_signals = db.query(NewsSignal).filter(NewsSignal.direction == 'HOLD').count()
            print(f"  BUY signals: {buy_signals}")
            print(f"  SELL signals: {sell_signals}")
            print(f"  HOLD signals: {hold_signals}")
        
        print("\n" + "="*80 + "\n")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
