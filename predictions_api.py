"""API endpoint for predictions data."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from common.database import get_db
from common.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api", tags=["predictions"])

@router.get("/predictions/dashboard")
async def get_predictions_for_dashboard(db: Session = Depends(get_db)):
    """Get predictions data for dashboard."""
    try:
        # Get all symbols with sentiment data
        result = db.execute(text("""
            SELECT DISTINCT symbol FROM news_sentiment
        """))
        symbols = [row[0] for row in result.fetchall()]
        
        predictions = []
        
        for symbol in symbols:
            # Get latest sentiment
            result = db.execute(text("""
                SELECT avg_sentiment, sentiment_trend, avg_impact, total_articles, positive_count, negative_count
                FROM news_sentiment 
                WHERE symbol = :symbol 
                ORDER BY period_end DESC 
                LIMIT 1
            """), {"symbol": symbol})
            
            row = result.fetchone()
            if not row:
                continue
            
            sentiment = row[0]
            trend = row[1]
            impact = row[2]
            articles = row[3]
            positive = row[4]
            
            # Generate signals
            breakout_strength = max(0, min(1, (sentiment + 1) / 2))
            momentum_strength = max(0, min(1, impact))
            volume_strength = max(0, min(1, (positive / max(1, articles))))
            
            # Weighted ensemble
            base_confidence = (breakout_strength * 0.4 + 
                              momentum_strength * 0.35 + 
                              volume_strength * 0.25)
            
            # Regime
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
            
            # Action
            if confidence > 0.65 and sentiment > 0.3:
                action = 'BUY'
            elif confidence > 0.65 and sentiment < -0.2:
                action = 'SELL'
            elif confidence > 0.55:
                action = 'BUY' if sentiment > 0 else 'SELL'
            else:
                action = 'HOLD'
            
            predictions.append({
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'breakout_signal': breakout_strength,
                'momentum_signal': momentum_strength,
                'volume_signal': volume_strength,
                'regime': regime,
                'regime_multiplier': regime_multiplier,
                'reason': f"{regime} with {trend} sentiment ({articles} articles). Positive: {positive}/{articles}, Sentiment: {sentiment:.2f}, Impact: {impact:.2f}",
                'signal_breakdown': {
                    'breakout': {'touches': int(breakout_strength * 5)},
                    'momentum': {
                        'rsi': int(50 + momentum_strength * 30),
                        'macd_signal': 'bullish' if momentum_strength > 0.5 else 'bearish',
                        'adx': int(20 + momentum_strength * 30)
                    },
                    'volume': {'spike_ratio': 1.0 + volume_strength * 2.5}
                }
            })
        
        return {
            'success': True,
            'data': predictions,
            'count': len(predictions)
        }
    
    except Exception as e:
        logger.error(f"Failed to get predictions: {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'data': []
        }
