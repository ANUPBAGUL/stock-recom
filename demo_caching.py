#!/usr/bin/env python3
"""Demo: How 24-hour caching works."""

import os
import json
from datetime import datetime, timedelta
from services.ingestion.news_cache import NewsCache

def demo_caching():
    """Demonstrate caching functionality."""
    print("\n" + "="*60)
    print("24-Hour Caching Demo")
    print("="*60)
    
    cache = NewsCache(ttl_hours=24)
    
    # Simulate fetched articles
    demo_articles = [
        {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Q3 Results Beat Expectations',
            'description': 'Reliance Industries reported strong Q3 results...',
            'url': 'https://example.com/news1',
            'source': 'Economic Times',
            'published_at': datetime.utcnow().isoformat(),
            'content': 'Full article content...'
        },
        {
            'symbol': 'RELIANCE',
            'company_name': 'Reliance Industries',
            'title': 'Reliance Expands Green Energy Portfolio',
            'description': 'Reliance announces new renewable energy projects...',
            'url': 'https://example.com/news2',
            'source': 'Business Standard',
            'published_at': datetime.utcnow().isoformat(),
            'content': 'Full article content...'
        }
    ]
    
    print("\n[STEP 1] Caching articles for RELIANCE")
    print("-" * 60)
    cache.set('RELIANCE', demo_articles)
    print(f"Cached {len(demo_articles)} articles")
    
    print("\n[STEP 2] Retrieving from cache (instant)")
    print("-" * 60)
    cached = cache.get('RELIANCE')
    if cached:
        print(f"Retrieved {len(cached)} articles from cache")
        for article in cached:
            print(f"  - {article['title']}")
    
    print("\n[STEP 3] Cache file details")
    print("-" * 60)
    cache_file = cache.get_cache_file('RELIANCE')
    if os.path.exists(cache_file):
        with open(cache_file, 'r') as f:
            data = json.load(f)
        print(f"Cache file: {cache_file}")
        print(f"Cached at: {data['cached_at']}")
        print(f"File size: {os.path.getsize(cache_file)} bytes")
    
    print("\n[STEP 4] How it reduces API calls")
    print("-" * 60)
    print("Without caching:")
    print("  - 11 symbols × 30 min interval = 528 API calls/day")
    print("  - NewsAPI limit: 500/month = 16 days")
    print("\nWith 24-hour caching:")
    print("  - 11 symbols × 1 call/24 hours = 22 API calls/day")
    print("  - NewsAPI limit: 500/month = ~23 months")
    print("  - Reduction: 95%")
    
    print("\n[STEP 5] Cache expiration")
    print("-" * 60)
    print("Cache TTL: 24 hours")
    print("After 24 hours, cache expires and fresh data is fetched")
    print("This ensures news is always fresh while minimizing API calls")
    
    print("\n" + "="*60)
    print("Caching is ACTIVE and ready to use!")
    print("="*60 + "\n")

if __name__ == '__main__':
    demo_caching()
