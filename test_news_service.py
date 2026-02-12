#!/usr/bin/env python3
"""Test News Sentiment Service."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from common.config import config
from services.news_sentiment_service import NewsSentimentService
from models import NewsSignal

def test_service():
    """Test the service."""
    print("=" * 60)
    print("Testing News Sentiment Service")
    print("=" * 60)
    
    try:
        # Connect to database
        print("\n1. Connecting to database...")
        engine = create_engine(config.DATABASE_URL)
        Session = sessionmaker(bind=engine)
        db = Session()
        print("✅ Connected")
        
        # Initialize service
        print("\n2. Initializing service...")
        service = NewsSentimentService({}, db)
        print("✅ Service initialized")
        
        # Test with a stock
        symbol = 'RELIANCE'
        print(f"\n3. Analyzing news for {symbol}...")
        sentiment = service.analyze_news(symbol, days=7)
        
        if sentiment:
            print(f"✅ Sentiment analyzed:")
            print(f"   - Articles: {sentiment.total_articles}")
            print(f"   - Positive: {sentiment.positive_count}")
            print(f"   - Negative: {sentiment.negative_count}")
            print(f"   - Neutral: {sentiment.neutral_count}")
            print(f"   - Avg Sentiment: {sentiment.avg_sentiment:.3f}")
            print(f"   - Trend: {sentiment.sentiment_trend}")
            
            # Generate signal
            print(f"\n4. Generating signal...")
            signal = service.generate_signal(symbol, sentiment)
            
            if signal:
                print(f"✅ Signal generated:")
                print(f"   - Direction: {signal.direction}")
                print(f"   - Strength: {signal.strength:.3f}")
                print(f"   - Reason: {signal.reason}")
                
                # Verify in database
                print(f"\n5. Verifying in database...")
                count = db.query(NewsSignal).filter(NewsSignal.symbol == symbol).count()
                print(f"✅ Found {count} signals for {symbol}")
                
            else:
                print("❌ No signal generated (not enough articles or weak sentiment)")
        else:
            print("❌ No sentiment data (no news found)")
        
        db.close()
        print("\n" + "=" * 60)
        print("✅ Test completed successfully")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_service()
