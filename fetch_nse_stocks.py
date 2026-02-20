#!/usr/bin/env python3
"""Fetch all NSE stocks and update configuration."""

import requests
import json

# Fetch NSE stock list
url = "https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%20500"

try:
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    stocks = []
    
    if 'data' in data:
        for item in data['data']:
            symbol = item.get('symbol', '').strip()
            if symbol:
                stocks.append(symbol)
    
    stocks = sorted(list(set(stocks)))
    
    print(f"[OK] Fetched {len(stocks)} NSE stocks")
    print(f"\nStocks: {stocks[:20]}...")  # Show first 20
    
    # Save to file
    with open('nse_stocks.json', 'w') as f:
        json.dump(stocks, f, indent=2)
    
    print(f"\n[OK] Saved to nse_stocks.json")
    
except Exception as e:
    print(f"[ERROR] Failed to fetch NSE stocks: {e}")
    print("\nUsing fallback: Top 50 NSE stocks")
    
    # Fallback list of top 50 NSE stocks
    stocks = [
        'RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC', 'ICICIBANK', 'SBIN', 'MARUTI', 'BAJAJFINSV', 'LT',
        'ASIANPAINT', 'HCLTECH', 'TECHM', 'AXISBANK', 'KOTAKBANK', 'INDUSINDBK', 'BAJAJHLDNG', 'SUNPHARMA',
        'DMART', 'NESTLEIND', 'POWERGRID', 'NTPC', 'COALINDIA', 'ONGC', 'IOC', 'BPCL', 'JSWSTEEL', 'TATASTEEL',
        'HINDALCO', 'GAIL', 'ADANIPORTS', 'ADANIGREEN', 'ADANIENT', 'BHARTIARTL', 'IDEA', 'VODAFONE', 'SBILIFE',
        'HDFCBANK', 'ICICIPRULI', 'BAJAJINSUR', 'SHRIRAMFIN', 'MUTHOOTFIN', 'MANAPPURAM', 'PGHH', 'BRITANNIA',
        'MARICO', 'ITC', 'GODREJCP', 'DABUR', 'COLPAL'
    ]
    
    with open('nse_stocks.json', 'w') as f:
        json.dump(stocks, f, indent=2)
    
    print(f"[OK] Saved {len(stocks)} fallback stocks to nse_stocks.json")
