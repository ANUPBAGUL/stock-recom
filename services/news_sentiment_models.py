"""News sentiment models."""

from pydantic import BaseModel, Field
from datetime import datetime, timezone, timedelta
from enum import Enum

IST = timezone(timedelta(hours=5, minutes=30))


class SentimentType(str, Enum):
    """Sentiment classification."""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class NewsItem(BaseModel):
    """News article with sentiment."""
    id: int | None = None
    symbol: str
    title: str
    description: str | None = None
    url: str
    source: str
    published_at: datetime
    
    sentiment: SentimentType
    sentiment_score: float = Field(ge=-1.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    
    keywords: list[str] = Field(default_factory=list)
    impact_score: float = Field(ge=0.0, le=1.0)
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(IST))


class NewsSentiment(BaseModel):
    """Aggregated sentiment for symbol."""
    id: int | None = None
    symbol: str
    
    period_start: datetime
    period_end: datetime
    
    total_articles: int
    positive_count: int
    negative_count: int
    neutral_count: int
    
    avg_sentiment: float = Field(ge=-1.0, le=1.0)
    sentiment_trend: str
    
    avg_impact: float = Field(ge=0.0, le=1.0)
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(IST))


class NewsSignal(BaseModel):
    """Trading signal based on news."""
    id: int | None = None
    symbol: str
    
    direction: str
    strength: float = Field(ge=0.0, le=1.0)
    
    news_count: int
    avg_sentiment: float
    positive_count: int | None = None
    negative_count: int | None = None
    neutral_count: int | None = None
    avg_impact: float | None = None
    sentiment_trend: str | None = None
    
    reason: str
    
    detected_at: datetime
    created_at: datetime = Field(default_factory=lambda: datetime.now(IST))
