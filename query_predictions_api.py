#!/usr/bin/env python3
"""Query predictions from the API."""

import requests
import json
from datetime import datetime

def query_predictions_from_api():
    """Query predictions from the running API."""
    base_url = "http://localhost:8000"
    
    try:
        # Test if server is running
        health = requests.get(f"{base_url}/health", timeout=5)
        if health.status_code != 200:
            print("❌ Server is not responding correctly")
            return
        
        print("✅ Server is running\n")
        
        # Get prediction metrics
        print("📊 Fetching prediction metrics...\n")
        pred_metrics = requests.get(f"{base_url}/metrics/predictions", timeout=5).json()
        print(json.dumps(pred_metrics, indent=2))
        
        # Get signals metrics
        print("\n📊 Fetching signals metrics...\n")
        signals_metrics = requests.get(f"{base_url}/metrics/signals", timeout=5).json()
        print(json.dumps(signals_metrics, indent=2))
        
        # Get performance metrics
        print("\n📊 Fetching performance metrics...\n")
        perf_metrics = requests.get(f"{base_url}/metrics/performance", timeout=5).json()
        print(json.dumps(perf_metrics, indent=2))
        
        # Get raw counter verification
        print("\n📊 Fetching raw counter verification...\n")
        verify = requests.get(f"{base_url}/metrics/test/verify-metrics", timeout=5).json()
        print(json.dumps(verify, indent=2))
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server at http://localhost:8000")
        print("   Make sure the server is running: python main.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    query_predictions_from_api()
