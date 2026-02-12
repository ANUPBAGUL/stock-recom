#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Guide to accessing predictions from the stock recommendation system.

This script shows:
1. How to query predictions via the API
2. How to query predictions from the database directly
3. Sample prediction data structure
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import json
from datetime import datetime

def show_api_endpoints():
    """Show available API endpoints for predictions."""
    print("\n" + "="*80)
    print("API ENDPOINTS FOR PREDICTIONS")
    print("="*80)
    
    endpoints = {
        "Get single prediction": {
            "method": "GET",
            "endpoint": "/api/predictions/{symbol}",
            "example": "curl http://localhost:8000/api/predictions/RELIANCE",
            "description": "Get prediction for a specific stock symbol"
        },
        "Get batch predictions": {
            "method": "POST",
            "endpoint": "/api/predictions/batch",
            "example": 'curl -X POST http://localhost:8000/api/predictions/batch -H "Content-Type: application/json" -d \'{"symbols": ["RELIANCE", "TCS", "INFY"]}\'',
            "description": "Get predictions for multiple symbols"
        },
        "Get prediction metrics": {
            "method": "GET",
            "endpoint": "/metrics/predictions",
            "example": "curl http://localhost:8000/metrics/predictions",
            "description": "Get aggregated prediction quality metrics"
        },
        "Get signals metrics": {
            "method": "GET",
            "endpoint": "/metrics/signals",
            "example": "curl http://localhost:8000/metrics/signals",
            "description": "Get signal analysis metrics (breakout, momentum, volume)"
        },
        "Get performance metrics": {
            "method": "GET",
            "endpoint": "/metrics/performance",
            "example": "curl http://localhost:8000/metrics/performance",
            "description": "Get performance tracking metrics"
        },
        "Verify raw metrics": {
            "method": "GET",
            "endpoint": "/metrics/test/verify-metrics",
            "example": "curl http://localhost:8000/metrics/test/verify-metrics",
            "description": "Verify raw counter values (for debugging)"
        }
    }
    
    for name, details in endpoints.items():
        print(f"\n[*] {name}")
        print(f"   Method: {details['method']}")
        print(f"   Endpoint: {details['endpoint']}")
        print(f"   Description: {details['description']}")
        print(f"   Example: {details['example']}")

def show_database_access():
    """Show how to access predictions from database."""
    print("\n" + "="*80)
    print("DATABASE ACCESS")
    print("="*80)
    
    print("\nCurrent Database Configuration:")
    print("   Type: PostgreSQL")
    print("   Host: localhost")
    print("   Port: 5432")
    print("   Database: stock_predictions")
    print("   User: user")
    print("   Password: password")
    
    print("\nTo query predictions from database:")
    print("\n1. Ensure PostgreSQL is running:")
    print("   - Windows: Start PostgreSQL service")
    print("   - Linux: sudo systemctl start postgresql")
    print("   - macOS: brew services start postgresql")
    
    print("\n2. Connect to database:")
    print("   psql -U user -d stock_predictions -h localhost")
    
    print("\n3. Query predictions:")
    print("""
   -- Get all predictions
   SELECT * FROM predictions ORDER BY created_at DESC;
   
   -- Get predictions for a specific symbol
   SELECT * FROM predictions WHERE symbol = 'RELIANCE' ORDER BY created_at DESC;
   
   -- Get recent predictions with high confidence
   SELECT symbol, action, confidence, predicted_at 
   FROM predictions 
   WHERE confidence > 0.65 
   ORDER BY created_at DESC 
   LIMIT 10;
   
   -- Get prediction statistics
   SELECT 
       symbol,
       COUNT(*) as total_predictions,
       AVG(confidence) as avg_confidence,
       MAX(confidence) as max_confidence,
       MIN(confidence) as min_confidence
   FROM predictions
   GROUP BY symbol
   ORDER BY total_predictions DESC;
   
   -- Get predictions by action
   SELECT action, COUNT(*) as count, AVG(confidence) as avg_confidence
   FROM predictions
   GROUP BY action;
    """)

def show_sample_prediction():
    """Show sample prediction data structure."""
    print("\n" + "="*80)
    print("SAMPLE PREDICTION DATA STRUCTURE")
    print("="*80)
    
    sample_prediction = {
        "id": 1,
        "symbol": "RELIANCE",
        "action": "BUY",
        "confidence": 0.78,
        "breakout_signal": 0.85,
        "momentum_signal": 0.72,
        "volume_signal": 0.68,
        "regime": "UPTREND",
        "regime_multiplier": 1.2,
        "reason": "Strong breakout with volume confirmation and positive momentum",
        "signal_breakdown": {
            "breakout": {
                "strength": 0.85,
                "touches": 3,
                "breakout_level": 2850.50
            },
            "momentum": {
                "rsi": 68,
                "macd_signal": "bullish",
                "adx": 35
            },
            "volume": {
                "spike_ratio": 2.3,
                "volume_confirmed": True
            }
        },
        "predicted_at": "2024-01-15T14:30:00+05:30",
        "created_at": "2024-01-15T14:30:05+05:30"
    }
    
    print("\n" + json.dumps(sample_prediction, indent=2))

def show_python_examples():
    """Show Python code examples for accessing predictions."""
    print("\n" + "="*80)
    print("PYTHON EXAMPLES")
    print("="*80)
    
    print("\n[1] Using requests library (API):")
    print("""
import requests

# Get single prediction
response = requests.get('http://localhost:8000/api/predictions/RELIANCE')
prediction = response.json()
print(f"Action: {prediction['action']}, Confidence: {prediction['confidence']:.2%}")

# Get batch predictions
response = requests.post(
    'http://localhost:8000/api/predictions/batch',
    json={'symbols': ['RELIANCE', 'TCS', 'INFY']}
)
predictions = response.json()
for symbol, pred in predictions.items():
    print(f"{symbol}: {pred['action']} ({pred['confidence']:.2%})")

# Get metrics
response = requests.get('http://localhost:8000/metrics/predictions')
metrics = response.json()
print(f"Total predictions: {metrics['total_predictions']}")
print(f"Average confidence: {metrics['average_confidence']:.2%}")
    """)
    
    print("\n[2] Using SQLAlchemy (Direct Database):")
    print("""
from sqlalchemy import create_engine, desc
from sqlalchemy.orm import sessionmaker
from models import Prediction

# Setup
engine = create_engine('postgresql://user:password@localhost:5432/stock_predictions')
Session = sessionmaker(bind=engine)
db = Session()

# Get all predictions
predictions = db.query(Prediction).order_by(desc(Prediction.created_at)).all()

# Get predictions for symbol
reliance_preds = db.query(Prediction).filter(
    Prediction.symbol == 'RELIANCE'
).order_by(desc(Prediction.created_at)).limit(10).all()

# Get high confidence predictions
high_conf = db.query(Prediction).filter(
    Prediction.confidence > 0.65
).order_by(desc(Prediction.created_at)).all()

for pred in high_conf:
    print(f"{pred.symbol}: {pred.action} ({pred.confidence:.2%})")
    """)

def show_dashboard_access():
    """Show how to access predictions via dashboards."""
    print("\n" + "="*80)
    print("DASHBOARD ACCESS")
    print("="*80)
    
    print("\nAvailable Dashboards:")
    print("\n[1] Sprint 14 - Monitoring Dashboard")
    print("   URL: http://localhost:8000/dashboards/dashboard_sprint14.html")
    print("   Features:")
    print("   - Real-time system monitoring")
    print("   - Service health status")
    print("   - Performance metrics")
    print("   - Clickable metrics for inspection")
    
    print("\n[2] Sprint 15 - Analysis Dashboard")
    print("   URL: http://localhost:8000/dashboards/dashboard_sprint15.html")
    print("   Features:")
    print("   - Executive-level analysis")
    print("   - Insights and recommendations")
    print("   - Performance tracking")
    print("   - Clickable metrics for detailed inspection")
    
    print("\n[3] Metrics Inspector")
    print("   URL: http://localhost:8000/dashboards/metrics_inspector.html")
    print("   Features:")
    print("   - Click any metric on dashboards to inspect")
    print("   - View raw counters and calculations")
    print("   - See API responses")
    print("   - Verify data authenticity")

def show_quick_start():
    """Show quick start instructions."""
    print("\n" + "="*80)
    print("QUICK START")
    print("="*80)
    
    print("\n[1] Start the server:")
    print("   python main.py")
    
    print("\n[2] In another terminal, run the API query script:")
    print("   python query_predictions_api.py")
    
    print("\n[3] Or use curl to get predictions:")
    print("   curl http://localhost:8000/api/predictions/RELIANCE")
    
    print("\n[4] View dashboards:")
    print("   - Open http://localhost:8000/dashboards/dashboard_sprint14.html")
    print("   - Open http://localhost:8000/dashboards/dashboard_sprint15.html")
    
    print("\n[5] Click any metric on the dashboard to inspect:")
    print("   - See raw counter values")
    print("   - View calculation formulas")
    print("   - Verify data authenticity")

def main():
    """Show all prediction access methods."""
    print("\n" + "="*80)
    print("STOCK PREDICTION SYSTEM - PREDICTIONS GUIDE")
    print("="*80)
    
    show_quick_start()
    show_api_endpoints()
    show_sample_prediction()
    show_python_examples()
    show_database_access()
    show_dashboard_access()
    
    print("\n" + "="*80)
    print("For more information, check the dashboards or API endpoints")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
