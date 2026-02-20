#!/usr/bin/env python3
"""Test Google News RSS adapter."""

from services.ingestion.sources.google_news_adapter import GoogleNewsAdapter

def test_google_news():
    """Test Google News RSS functionality."""
    print("\n" + "="*60)
    print("Testing Google News RSS Adapter")
    print("="*60)
    
    adapter = GoogleNewsAdapter({})
    symbols = ['RELIANCE', 'TCS', 'INFY', 'WIPRO', 'HDFC']
    
    for symbol in symbols:
        print(f"\n[{symbol}]")
        print("-" * 60)
        
        try:
            articles = adapter.fetch_news(symbol, days=7)
            
            if articles:
                print(f"Status: SUCCESS - {len(articles)} articles fetched")
                print("\nSample articles:")
                for i, article in enumerate(articles[:3], 1):
                    print(f"\n  {i}. {article['title'][:70]}")
                    print(f"     Source: {article['source']}")
                    print(f"     Published: {article['published_at']}")
            else:
                print("Status: NO ARTICLES FOUND")
        
        except Exception as e:
            print(f"Status: ERROR - {str(e)}")
    
    print("\n" + "="*60)
    print("Test Complete")
    print("="*60 + "\n")

if __name__ == '__main__':
    test_google_news()
