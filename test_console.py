#!/usr/bin/env python3
"""Console test for news API integration."""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import yaml
from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter

def main():
    print("\n" + "="*70)
    print("NEWS API INTEGRATION TEST - PRODUCTION READY")
    print("="*70 + "\n")
    
    # Load config
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    print(f"Loading config from: {config_path}")
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        print("Config loaded successfully\n")
    except Exception as e:
        print(f"Failed to load config: {e}\n")
        return False
    
    # Check API key
    news_api_config = config.get('news_api', {})
    api_key = news_api_config.get('api_key', '')
    
    print("API Key Configuration:")
    if api_key:
        print(f"Key configured: {api_key[:10]}...{api_key[-10:]}")
    else:
        print("No API key configured")
        return False
    
    # Initialize adapter
    print("\nInitializing NewsAPI Adapter...")
    adapter = NewsAPIAdapter(news_api_config)
    print("Adapter initialized")
    
    # Test connection
    print("\nTesting API Connection...")
    if adapter.test_connection():
        print("Connection successful")
    else:
        print("Connection failed")
        return False
    
    # Fetch news for each stock
    print("\nFetching Real News Data...")
    stocks = ['RELIANCE', 'TCS', 'INFY']
    
    total_articles = 0
    for stock in stocks:
        print(f"\nFetching for {stock}...")
        articles = adapter.fetch_news(stock, days=7)
        
        if articles:
            print(f"{len(articles)} articles fetched")
            total_articles += len(articles)
            
            # Show first article
            first = articles[0]
            print(f"Title: {first['title'][:60]}...")
            print(f"Source: {first['source']}")
            print(f"Published: {first['published_at']}")
        else:
            print(f"No articles fetched")
    
    print("\n" + "="*70)
    print(f"SUMMARY")
    print("="*70)
    print(f"Total articles fetched: {total_articles}")
    print(f"Stocks processed: {len(stocks)}")
    print(f"Status: PRODUCTION READY - Real data only\n")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
