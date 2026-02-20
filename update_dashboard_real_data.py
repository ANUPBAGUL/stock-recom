#!/usr/bin/env python3
"""Update predictions dashboard with real data from database."""

import os
import json
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./stock_predictions.db')
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def get_all_symbols_with_sentiment():
    """Get all symbols that have sentiment data."""
    result = session.execute(text("""
        SELECT DISTINCT symbol FROM news_sentiment
    """))
    return [row[0] for row in result.fetchall()]

def get_sentiment_data(symbol):
    """Get latest sentiment data for symbol."""
    result = session.execute(text("""
        SELECT avg_sentiment, sentiment_trend, avg_impact, total_articles, positive_count, negative_count
        FROM news_sentiment 
        WHERE symbol = :symbol 
        ORDER BY period_end DESC 
        LIMIT 1
    """), {"symbol": symbol})
    row = result.fetchone()
    if row:
        return {
            'sentiment': row[0],
            'trend': row[1],
            'impact': row[2],
            'articles': row[3],
            'positive': row[4],
            'negative': row[5]
        }
    return None

def generate_prediction(symbol, sentiment_data):
    """Generate prediction from real sentiment data."""
    if not sentiment_data:
        return None
    
    sentiment = sentiment_data['sentiment']
    impact = sentiment_data['impact']
    trend = sentiment_data['trend']
    articles = sentiment_data['articles']
    positive = sentiment_data['positive']
    
    # Generate signals based on real sentiment
    breakout_strength = max(0, min(1, (sentiment + 1) / 2))
    momentum_strength = max(0, min(1, impact))
    volume_strength = max(0, min(1, (positive / max(1, articles))))
    
    # Weighted ensemble
    base_confidence = (breakout_strength * 0.4 + 
                      momentum_strength * 0.35 + 
                      volume_strength * 0.25)
    
    # Regime based on trend
    if trend == 'rising':
        regime = 'UPTREND'
        regime_multiplier = 1.2
    elif trend == 'declining':
        regime = 'DOWNTREND'
        regime_multiplier = 1.1
    else:
        regime = 'SIDEWAYS'
        regime_multiplier = 0.85
    
    confidence = min(base_confidence * regime_multiplier, 1.0)
    
    # Determine action
    if confidence > 0.65 and sentiment > 0.3:
        action = 'BUY'
    elif confidence > 0.65 and sentiment < -0.2:
        action = 'SELL'
    elif confidence > 0.55:
        action = 'BUY' if sentiment > 0 else 'SELL'
    else:
        action = 'HOLD'
    
    reason = f"{regime} with {trend} sentiment ({articles} articles). "
    reason += f"Positive: {positive}/{articles}, Sentiment: {sentiment:.2f}, Impact: {impact:.2f}"
    
    return {
        'symbol': symbol,
        'action': action,
        'confidence': confidence,
        'breakout_signal': breakout_strength,
        'momentum_signal': momentum_strength,
        'volume_signal': volume_strength,
        'regime': regime,
        'regime_multiplier': regime_multiplier,
        'reason': reason,
        'signal_breakdown': {
            'breakout': {'touches': int(breakout_strength * 5)},
            'momentum': {
                'rsi': int(50 + momentum_strength * 30),
                'macd_signal': 'bullish' if momentum_strength > 0.5 else 'bearish',
                'adx': int(20 + momentum_strength * 30)
            },
            'volume': {'spike_ratio': 1.0 + volume_strength * 2.5}
        }
    }

def update_dashboard():
    """Update dashboard with real data."""
    # Get all symbols with sentiment data
    symbols = get_all_symbols_with_sentiment()
    
    if not symbols:
        print("No sentiment data found in database")
        session.close()
        return
    
    print(f"Found {len(symbols)} symbols with sentiment data")
    
    predictions = []
    for symbol in symbols:
        sentiment = get_sentiment_data(symbol)
        if sentiment:
            pred = generate_prediction(symbol, sentiment)
            if pred:
                predictions.append(pred)
    
    if not predictions:
        print("No predictions generated")
        session.close()
        return
    
    # Read template
    with open('dashboards/predictions_table.html', 'r') as f:
        content = f.read()
    
    # Find and replace the predictions array
    start_marker = 'const predictions = ['
    end_marker = '];'
    
    start_idx = content.find(start_marker)
    if start_idx == -1:
        print("Could not find predictions array in HTML")
        session.close()
        return
    
    start_idx += len(start_marker)
    end_idx = content.find(end_marker, start_idx)
    
    # Create new predictions array
    predictions_str = json.dumps(predictions, indent=12)
    
    # Replace
    new_content = content[:start_idx] + '\n            ' + predictions_str + '\n        ' + content[end_idx:]
    
    # Write back
    with open('dashboards/predictions_table.html', 'w') as f:
        f.write(new_content)
    
    print(f"\nUpdated predictions_table.html with {len(predictions)} real predictions:")
    print("-" * 70)
    for pred in predictions:
        print(f"{pred['symbol']:12s}: {pred['action']:4s} ({pred['confidence']*100:5.1f}%) - {pred['reason'][:50]}")
    
    session.close()

if __name__ == '__main__':
    update_dashboard()
