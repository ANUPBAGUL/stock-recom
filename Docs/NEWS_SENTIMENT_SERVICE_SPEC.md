# 📰 News Sentiment & Impact Service - Technical Specification

## 📋 Overview

The News Sentiment & Impact Service analyzes news articles to extract sentiment and generate trading signals. It enhances the system by incorporating external information that price-based signals might miss.

**Service Type:** Independent sentiment analysis module  
**Database Tables Owned:** `news_sentiment`, `news_signals`  
**Database Tables Read:** `news_raw`, `prices_raw`  
**Update Frequency:** Real-time (as news arrives)

---

## 🏗️ Architecture

### **File Structure**

```
services/news_sentiment/
├── __init__.py
├── service.py              # NewsSentimentService
├── repository.py           # NewsRepository
├── models.py               # Pydantic models
├── config.py               # Configuration
├── extractors/
│   ├── __init__.py
│   ├── sentiment.py        # Sentiment extraction
│   ├── impact.py           # Impact scoring
│   └── signal_generator.py # Signal generation
├── nlp/
│   ├── __init__.py
│   ├── tokenizer.py        # Text tokenization
│   ├── keywords.py         # Keyword extraction
│   └── models.py           # ML models (optional)
└── tests/
    ├── test_service.py
    ├── test_extractors.py
    └── test_integration.py
```

---

## 📊 News Sentiment Data Models

```python
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class SentimentType(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"

class NewsItem(BaseModel):
    """News article"""
    id: int | None = None
    symbol: str
    title: str
    description: str | None
    url: str
    source: str
    published_at: datetime
    
    # Sentiment
    sentiment: SentimentType
    sentiment_score: float = Field(ge=-1.0, le=1.0)  # -1 to +1
    confidence: float = Field(ge=0.0, le=1.0)
    
    # Keywords
    keywords: list[str] = []
    
    # Impact
    impact_score: float = Field(ge=0.0, le=1.0)  # 0-1
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class NewsSentiment(BaseModel):
    """Aggregated sentiment for symbol"""
    id: int | None = None
    symbol: str
    
    # Time period
    period_start: datetime
    period_end: datetime
    
    # Sentiment metrics
    total_articles: int
    positive_count: int
    negative_count: int
    neutral_count: int
    
    # Aggregated scores
    avg_sentiment: float = Field(ge=-1.0, le=1.0)
    sentiment_trend: str  # 'improving', 'declining', 'stable'
    
    # Impact
    avg_impact: float = Field(ge=0.0, le=1.0)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)

class NewsSignal(BaseModel):
    """Trading signal based on news"""
    id: int | None = None
    symbol: str
    
    # Signal details
    direction: str  # 'BUY', 'SELL', 'HOLD'
    strength: float = Field(ge=0.0, le=1.0)
    
    # Source
    news_count: int
    avg_sentiment: float
    
    # Reasoning
    reason: str
    
    detected_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

---

## 🎯 News Sentiment Service

### **Main Service Class**

```python
from services.base_service import BaseService
from datetime import datetime, timedelta

class NewsSentimentService(BaseService):
    """
    Analyzes news sentiment and generates signals.
    
    Public Interface:
        - analyze_news(symbol) -> NewsSentiment
        - generate_signal(symbol) -> NewsSignal | None
        - get_sentiment_trend(symbol, days=7) -> dict
        - get_metrics() -> dict
        - health_check() -> bool
    """
    
    def __init__(self, config: NewsSentimentConfig, db: Database):
        super().__init__(config, db)
        self.repo = NewsRepository(db)
        
        # Initialize extractors
        self.sentiment_extractor = SentimentExtractor(config)
        self.impact_scorer = ImpactScorer(config)
        self.signal_generator = SignalGenerator(config)
    
    def analyze_news(self, symbol: str, days: int = 7) -> NewsSentiment | None:
        """
        Analyze news sentiment for symbol.
        
        Algorithm:
        1. Fetch recent news articles
        2. Extract sentiment from each article
        3. Score impact of each article
        4. Aggregate sentiment metrics
        5. Detect sentiment trend
        6. Persist results
        """
        try:
            self.metrics.increment("analyze_attempts")
            
            # 1. Fetch recent news
            news_items = self.repo.get_recent_news(symbol, days=days)
            if not news_items:
                self.logger.warning("No news found", extra={"symbol": symbol})
                return None
            
            # 2. Extract sentiment
            sentiments = []
            for item in news_items:
                sentiment = self.sentiment_extractor.extract(item)
                sentiments.append(sentiment)
            
            # 3. Score impact
            for i, item in enumerate(news_items):
                impact = self.impact_scorer.score(
                    item=item,
                    sentiment=sentiments[i]
                )
                news_items[i]['impact_score'] = impact
            
            # 4. Aggregate metrics
            positive = sum(1 for s in sentiments if s['type'] == 'positive')
            negative = sum(1 for s in sentiments if s['type'] == 'negative')
            neutral = sum(1 for s in sentiments if s['type'] == 'neutral')
            
            avg_sentiment = sum(s['score'] for s in sentiments) / len(sentiments)
            avg_impact = sum(item['impact_score'] for item in news_items) / len(news_items)
            
            # 5. Detect trend
            trend = self._detect_sentiment_trend(symbol, sentiments)
            
            # 6. Create sentiment object
            sentiment_obj = NewsSentiment(
                symbol=symbol,
                period_start=datetime.utcnow() - timedelta(days=days),
                period_end=datetime.utcnow(),
                total_articles=len(news_items),
                positive_count=positive,
                negative_count=negative,
                neutral_count=neutral,
                avg_sentiment=avg_sentiment,
                sentiment_trend=trend,
                avg_impact=avg_impact
            )
            
            # 7. Persist
            self.repo.insert_sentiment(sentiment_obj)
            
            self.metrics.increment("analyze_success")
            self.logger.info("News analyzed", extra={
                "symbol": symbol,
                "articles": len(news_items),
                "avg_sentiment": avg_sentiment,
                "trend": trend
            })
            
            return sentiment_obj
            
        except Exception as e:
            self.logger.error("News analysis failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("analyze_errors")
            return None
    
    def generate_signal(self, symbol: str) -> NewsSignal | None:
        """
        Generate trading signal based on news sentiment.
        
        Algorithm:
        1. Get latest sentiment analysis
        2. Check sentiment strength
        3. Determine signal direction
        4. Calculate signal strength
        5. Generate signal
        """
        try:
            self.metrics.increment("signal_attempts")
            
            # 1. Get latest sentiment
            sentiment = self.repo.get_latest_sentiment(symbol)
            if not sentiment:
                return None
            
            # 2. Check if sentiment is strong enough
            min_articles = self.config.get('min_articles_for_signal', 3)
            if sentiment.total_articles < min_articles:
                return None
            
            # 3. Determine direction
            if sentiment.avg_sentiment > self.config.get('positive_threshold', 0.3):
                direction = 'BUY'
            elif sentiment.avg_sentiment < self.config.get('negative_threshold', -0.3):
                direction = 'SELL'
            else:
                direction = 'HOLD'
            
            # 4. Calculate strength
            strength = self._calculate_signal_strength(sentiment)
            
            # 5. Generate signal
            signal = NewsSignal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                news_count=sentiment.total_articles,
                avg_sentiment=sentiment.avg_sentiment,
                reason=self._generate_reason(sentiment),
                detected_at=datetime.utcnow()
            )
            
            # 6. Persist
            self.repo.insert_news_signal(signal)
            
            self.metrics.increment("signal_generated")
            self.logger.info("News signal generated", extra={
                "symbol": symbol,
                "direction": direction,
                "strength": strength
            })
            
            return signal
            
        except Exception as e:
            self.logger.error("Signal generation failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("signal_errors")
            return None
    
    def _detect_sentiment_trend(
        self, 
        symbol: str, 
        sentiments: list
    ) -> str:
        """Detect if sentiment is improving, declining, or stable"""
        if len(sentiments) < 2:
            return 'stable'
        
        # Compare first half vs second half
        mid = len(sentiments) // 2
        first_half_avg = sum(s['score'] for s in sentiments[:mid]) / mid
        second_half_avg = sum(s['score'] for s in sentiments[mid:]) / (len(sentiments) - mid)
        
        change = second_half_avg - first_half_avg
        
        if change > 0.1:
            return 'improving'
        elif change < -0.1:
            return 'declining'
        else:
            return 'stable'
    
    def _calculate_signal_strength(self, sentiment: NewsSentiment) -> float:
        """Calculate signal strength (0-1)"""
        # Factors:
        # 1. Sentiment magnitude (0-0.5)
        # 2. Article count (0-0.3)
        # 3. Impact score (0-0.2)
        
        sentiment_score = min(abs(sentiment.avg_sentiment), 1.0) * 0.5
        
        article_score = min(sentiment.total_articles / 10, 1.0) * 0.3
        
        impact_score = sentiment.avg_impact * 0.2
        
        return min(sentiment_score + article_score + impact_score, 1.0)
    
    def _generate_reason(self, sentiment: NewsSentiment) -> str:
        """Generate human-readable reason"""
        if sentiment.avg_sentiment > 0.3:
            return f"Positive sentiment ({sentiment.positive_count} positive articles)"
        elif sentiment.avg_sentiment < -0.3:
            return f"Negative sentiment ({sentiment.negative_count} negative articles)"
        else:
            return f"Mixed sentiment ({sentiment.positive_count} positive, {sentiment.negative_count} negative)"
```

---

## 💭 Sentiment Extractor

```python
class SentimentExtractor:
    """Extracts sentiment from news articles"""
    
    def __init__(self, config: dict):
        self.config = config
        self.method = config.get('method', 'rule_based')  # 'rule_based' or 'ml'
        
        if self.method == 'ml':
            self._load_ml_model()
    
    def extract(self, article: dict) -> dict:
        """
        Extract sentiment from article.
        
        Returns:
            Dict with type, score, confidence
        """
        if self.method == 'ml':
            return self._extract_ml(article)
        else:
            return self._extract_rule_based(article)
    
    def _extract_rule_based(self, article: dict) -> dict:
        """
        Rule-based sentiment extraction.
        
        Uses keyword matching and simple heuristics.
        """
        text = (article.get('title', '') + ' ' + article.get('description', '')).lower()
        
        # Positive keywords
        positive_keywords = [
            'surge', 'rally', 'gain', 'profit', 'beat', 'strong',
            'bullish', 'upgrade', 'outperform', 'growth', 'success'
        ]
        
        # Negative keywords
        negative_keywords = [
            'crash', 'plunge', 'loss', 'miss', 'weak', 'bearish',
            'downgrade', 'underperform', 'decline', 'failure', 'risk'
        ]
        
        positive_count = sum(1 for kw in positive_keywords if kw in text)
        negative_count = sum(1 for kw in negative_keywords if kw in text)
        
        # Calculate sentiment
        if positive_count > negative_count:
            sentiment_type = 'positive'
            score = min(positive_count / 5, 1.0)  # Normalize
        elif negative_count > positive_count:
            sentiment_type = 'negative'
            score = -min(negative_count / 5, 1.0)
        else:
            sentiment_type = 'neutral'
            score = 0.0
        
        # Confidence based on keyword count
        total_keywords = positive_count + negative_count
        confidence = min(total_keywords / 3, 1.0)
        
        return {
            'type': sentiment_type,
            'score': score,
            'confidence': confidence
        }
    
    def _extract_ml(self, article: dict) -> dict:
        """ML-based sentiment extraction"""
        # Use pre-trained model (e.g., FinBERT)
        text = article.get('title', '') + ' ' + article.get('description', '')
        
        # Placeholder for ML model
        # In production, use transformers library with FinBERT
        prediction = self.model.predict(text)
        
        return {
            'type': prediction['label'],
            'score': prediction['score'],
            'confidence': prediction['confidence']
        }
```

---

## 📈 Impact Scorer

```python
class ImpactScorer:
    """Scores impact of news on stock"""
    
    def __init__(self, config: dict):
        self.config = config
    
    def score(self, item: dict, sentiment: dict) -> float:
        """
        Score impact of news article (0-1).
        
        Factors:
        - Sentiment strength (0-0.4)
        - Source credibility (0-0.3)
        - Recency (0-0.2)
        - Relevance (0-0.1)
        """
        scores = []
        
        # 1. Sentiment strength (0-0.4)
        sentiment_strength = abs(sentiment['score']) * 0.4
        scores.append(sentiment_strength)
        
        # 2. Source credibility (0-0.3)
        source = item.get('source', '').lower()
        credible_sources = ['reuters', 'bloomberg', 'cnbc', 'wsj', 'ft']
        source_score = 0.3 if any(s in source for s in credible_sources) else 0.1
        scores.append(source_score)
        
        # 3. Recency (0-0.2)
        # Older news has less impact
        age_hours = (datetime.utcnow() - item['published_at']).total_seconds() / 3600
        recency_score = max(0.2 - (age_hours / 24 * 0.2), 0)
        scores.append(recency_score)
        
        # 4. Relevance (0-0.1)
        # Check if article mentions company name or ticker
        text = (item.get('title', '') + item.get('description', '')).lower()
        symbol = item.get('symbol', '').lower()
        relevance_score = 0.1 if symbol in text else 0.05
        scores.append(relevance_score)
        
        return min(sum(scores), 1.0)
```

---

## 🎯 Signal Generator

```python
class SignalGenerator:
    """Generates trading signals from sentiment"""
    
    def __init__(self, config: dict):
        self.config = config
        self.positive_threshold = config.get('positive_threshold', 0.3)
        self.negative_threshold = config.get('negative_threshold', -0.3)
    
    def generate(self, sentiment: dict) -> dict:
        """Generate signal from sentiment"""
        if sentiment['avg_sentiment'] > self.positive_threshold:
            direction = 'BUY'
        elif sentiment['avg_sentiment'] < self.negative_threshold:
            direction = 'SELL'
        else:
            direction = 'HOLD'
        
        # Calculate strength
        strength = abs(sentiment['avg_sentiment'])
        
        return {
            'direction': direction,
            'strength': strength
        }
```

---

## ⚙️ Configuration

```yaml
# config/news_sentiment.yaml

sentiment_extraction:
  method: 'rule_based'  # 'rule_based' or 'ml'
  
  # Rule-based thresholds
  positive_keywords:
    - surge
    - rally
    - gain
    - profit
    - beat
    - strong
    - bullish
    - upgrade
  
  negative_keywords:
    - crash
    - plunge
    - loss
    - miss
    - weak
    - bearish
    - downgrade

signal_generation:
  positive_threshold: 0.3    # Sentiment > 0.3 = BUY
  negative_threshold: -0.3   # Sentiment < -0.3 = SELL
  min_articles_for_signal: 3 # Need 3+ articles
  min_confidence: 0.5        # Minimum confidence

impact_scoring:
  sentiment_weight: 0.4
  source_weight: 0.3
  recency_weight: 0.2
  relevance_weight: 0.1
  
  credible_sources:
    - reuters
    - bloomberg
    - cnbc
    - wsj
    - ft

analysis:
  lookback_days: 7           # Analyze last 7 days
  update_frequency: 'hourly' # Update hourly
  batch_size: 100            # Process 100 articles at a time

filtering:
  min_article_length: 50     # Minimum 50 characters
  exclude_sources: []        # Exclude certain sources
  language: 'en'             # English only
```

---

## 🧪 Testing

```python
def test_sentiment_extraction_positive():
    """Test positive sentiment extraction"""
    extractor = SentimentExtractor(config)
    
    article = {
        'title': 'Stock surges on strong earnings beat',
        'description': 'Company reports bullish growth'
    }
    
    result = extractor.extract(article)
    
    assert result['type'] == 'positive'
    assert result['score'] > 0
    assert result['confidence'] > 0

def test_sentiment_extraction_negative():
    """Test negative sentiment extraction"""
    extractor = SentimentExtractor(config)
    
    article = {
        'title': 'Stock crashes on weak earnings miss',
        'description': 'Company reports bearish decline'
    }
    
    result = extractor.extract(article)
    
    assert result['type'] == 'negative'
    assert result['score'] < 0

def test_impact_scoring():
    """Test impact scoring"""
    scorer = ImpactScorer(config)
    
    article = {
        'symbol': 'AAPL',
        'title': 'Apple reports strong earnings',
        'source': 'Reuters',
        'published_at': datetime.utcnow()
    }
    
    sentiment = {'score': 0.8}
    
    impact = scorer.score(article, sentiment)
    
    assert 0 <= impact <= 1
    assert impact > 0.5  # Should be high impact

def test_signal_generation():
    """Test signal generation"""
    service = NewsSentimentService(config, mock_db)
    
    # Mock sentiment data
    mock_db.insert_sentiment({
        'symbol': 'AAPL',
        'avg_sentiment': 0.6,
        'total_articles': 5
    })
    
    signal = service.generate_signal('AAPL')
    
    assert signal is not None
    assert signal.direction == 'BUY'
    assert signal.strength > 0.5

def test_sentiment_trend():
    """Test sentiment trend detection"""
    service = NewsSentimentService(config, mock_db)
    
    sentiments = [
        {'score': -0.5},  # Negative
        {'score': -0.3},
        {'score': 0.0},
        {'score': 0.3},   # Positive
        {'score': 0.5}
    ]
    
    trend = service._detect_sentiment_trend('AAPL', sentiments)
    
    assert trend == 'improving'
```

---

## ✅ Success Criteria

- [ ] Sentiment extracted correctly
- [ ] Impact scores in valid range (0-1)
- [ ] News signals generated
- [ ] Sentiment trends detected
- [ ] Multiple sources supported
- [ ] Configurable thresholds
- [ ] All tests passing
- [ ] No Ruff warnings

---

## 🚀 Implementation Checklist

**Phase 1: Core (Days 1-2)**
- [ ] Service class structure
- [ ] Rule-based sentiment extractor
- [ ] Impact scorer
- [ ] Repository implementation

**Phase 2: Advanced (Days 3-4)**
- [ ] Signal generator
- [ ] Sentiment trend detection
- [ ] ML model integration (optional)
- [ ] Batch processing

**Phase 3: Polish (Day 5)**
- [ ] Error handling
- [ ] Logging
- [ ] Metrics
- [ ] Configuration
- [ ] Documentation
- [ ] Testing

---

## 💡 Key Design Decisions

1. **Rule-Based First** - Start with keywords, add ML later
2. **Impact Scoring** - Not all news is equally important
3. **Source Credibility** - Reuters > random blog
4. **Recency** - Older news has less impact
5. **Configurable** - Easy to adjust thresholds

---

## 📊 Example Analysis

```
Articles for AAPL (last 7 days):
1. "Apple surges on strong earnings" (Reuters, positive)
2. "iPhone sales beat expectations" (Bloomberg, positive)
3. "Apple faces supply chain issues" (CNBC, negative)
4. "Apple stock rallies" (WSJ, positive)
5. "Analyst upgrades Apple" (FT, positive)

Sentiment Analysis:
- Positive: 4 articles
- Negative: 1 article
- Neutral: 0 articles
- Avg sentiment: +0.6

Signal Generation:
- Direction: BUY (sentiment > 0.3)
- Strength: 0.6
- Reason: "Positive sentiment (4 positive articles)"

Result: BUY signal with 60% strength
```

---

This specification provides a production-ready news sentiment service that enhances your system with external information.
