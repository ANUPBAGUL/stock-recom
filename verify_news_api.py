#!/usr/bin/env python3
"""Verify news API integration with provided key."""

import yaml
import os
from services.ingestion.sources.newsapi_adapter import NewsAPIAdapter

def verify_news_api():
    """Verify NewsAPI configuration and connectivity."""
    
    # Load config
    config_path = os.path.join(os.path.dirname(__file__), 'config', 'news_sentiment.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    news_api_config = config.get('news_api', {})
    api_key = news_api_config.get('api_key', '')
    
    print("=" * 60)
    print("NEWS API VERIFICATION")
    print("=" * 60)
    
    if not api_key:
        print("❌ API key not configured")
        return False
    
    print(f"✅ API key configured: {api_key[:10]}...{api_key[-10:]}")
    
    # Test connection
    adapter = NewsAPIAdapter(news_api_config)
    
    print("\nTesting connection...")
    if adapter.test_connection():
        print("✅ Connection successful")
    else:
        print("❌ Connection failed")
        return False
    
    # Test fetching news
    print("\nFetching sample news for RELIANCE...")
    articles = adapter.fetch_news('RELIANCE', days=7)
    
    if articles:
        print(f"✅ Fetched {len(articles)} articles")
        print("\nSample articles:")
        for i, article in enumerate(articles[:3], 1):
            print(f"\n  {i}. {article['title'][:60]}...")
            print(f"     Source: {article['source']}")
            print(f"     Published: {article['published_at']}")
    else:
        print("❌ No articles fetched")
        return False
    
    print("\n" + "=" * 60)
    print("✅ NEWS API VERIFICATION COMPLETE")
    print("=" * 60)
    return True

if __name__ == '__main__':
    verify_news_api()
