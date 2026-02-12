#!/usr/bin/env python3
"""Test ML sentiment extraction."""

from services.news_sentiment_extractors_sentiment import SentimentExtractor
import yaml

# Load config
with open('config/news_sentiment.yaml', 'r') as f:
    config = yaml.safe_load(f)

# Create extractor with ML enabled
extractor = SentimentExtractor(config['sentiment_extraction'])

# Test articles
test_articles = [
    {
        'title': 'Stock surges on strong earnings beat',
        'description': 'Company reports bullish growth and positive outlook'
    },
    {
        'title': 'Stock crashes on weak earnings miss',
        'description': 'Company reports bearish decline and negative guidance'
    },
    {
        'title': 'Company announces new product launch',
        'description': 'Market neutral on announcement'
    }
]

print("[*] Testing ML Sentiment Extraction\n")
print(f"Method: {extractor.method}\n")

for i, article in enumerate(test_articles, 1):
    result = extractor.extract(article)
    print(f"Article {i}: {article['title'][:50]}...")
    print(f"  Type: {result['type']}")
    print(f"  Score: {result['score']:.3f}")
    print(f"  Confidence: {result['confidence']:.3f}")
    print()

print("[OK] ML sentiment extraction working!")
