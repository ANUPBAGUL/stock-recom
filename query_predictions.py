#!/usr/bin/env python3
"""Query predictions from database."""

from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import Prediction
from common.config import config
import json
from datetime import datetime

def query_predictions():
    """Query and display all predictions."""
    engine = create_engine(config.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    try:
        # Get all predictions ordered by most recent first
        predictions = db.query(Prediction).order_by(desc(Prediction.created_at)).all()
        
        if not predictions:
            print("❌ No predictions found in database")
            return
        
        print(f"\n📊 Found {len(predictions)} predictions\n")
        print("=" * 120)
        
        for pred in predictions:
            print(f"\n🎯 Symbol: {pred.symbol}")
            print(f"   Action: {pred.action}")
            print(f"   Confidence: {pred.confidence:.2%}")
            print(f"   Regime: {pred.regime}")
            print(f"   Regime Multiplier: {pred.regime_multiplier:.2f}")
            print(f"   Predicted At: {pred.predicted_at}")
            print(f"   Created At: {pred.created_at}")
            
            if pred.breakout_signal is not None:
                print(f"   Breakout Signal: {pred.breakout_signal:.2f}")
            if pred.momentum_signal is not None:
                print(f"   Momentum Signal: {pred.momentum_signal:.2f}")
            if pred.volume_signal is not None:
                print(f"   Volume Signal: {pred.volume_signal:.2f}")
            
            if pred.reason:
                print(f"   Reason: {pred.reason}")
            
            if pred.signal_breakdown:
                print(f"   Signal Breakdown: {json.dumps(pred.signal_breakdown, indent=6)}")
            
            print("-" * 120)
        
        print(f"\n✅ Total predictions: {len(predictions)}")
        
    finally:
        db.close()

if __name__ == "__main__":
    query_predictions()
