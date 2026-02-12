"""News sentiment repository."""

from common.repository import BaseRepository
from services.news_sentiment_models import NewsItem, NewsSentiment, NewsSignal
from datetime import datetime, timedelta
from sqlalchemy.orm import Session


class NewsRepository(BaseRepository):
    """Repository for news sentiment data."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def get_recent_news(self, symbol: str, days: int = 7) -> list[dict]:
        """Get recent news articles for symbol."""
        try:
            from models import NewsRawModel
            
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            articles = self.db.query(NewsRawModel).filter(
                NewsRawModel.symbol == symbol,
                NewsRawModel.published_at >= cutoff_date
            ).order_by(NewsRawModel.published_at.desc()).all()
            
            return [
                {
                    'id': a.id,
                    'symbol': a.symbol,
                    'title': a.title,
                    'description': a.description,
                    'url': a.url,
                    'source': a.source,
                    'published_at': a.published_at
                }
                for a in articles
            ]
        except Exception as e:
            self.logger.error("Get recent news failed", extra={"error": str(e)})
            return []
    
    def insert_sentiment(self, sentiment: NewsSentiment) -> int:
        """Insert sentiment analysis."""
        try:
            from models import NewsSentimentModel
            
            model = NewsSentimentModel(
                symbol=sentiment.symbol,
                period_start=sentiment.period_start,
                period_end=sentiment.period_end,
                total_articles=sentiment.total_articles,
                positive_count=sentiment.positive_count,
                negative_count=sentiment.negative_count,
                neutral_count=sentiment.neutral_count,
                avg_sentiment=sentiment.avg_sentiment,
                sentiment_trend=sentiment.sentiment_trend,
                avg_impact=sentiment.avg_impact,
                created_at=sentiment.created_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert sentiment failed", extra={"error": str(e)})
            raise
    
    def insert_news_signal(self, signal: NewsSignal) -> int:
        """Insert news signal."""
        try:
            from models import NewsSignalModel
            
            model = NewsSignalModel(
                symbol=signal.symbol,
                direction=signal.direction,
                strength=signal.strength,
                news_count=signal.news_count,
                avg_sentiment=signal.avg_sentiment,
                reason=signal.reason,
                detected_at=signal.detected_at,
                created_at=signal.created_at
            )
            self.db.add(model)
            self.db.commit()
            return model.id
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert news signal failed", extra={"error": str(e)})
            raise
    
    def get_latest_sentiment(self, symbol: str) -> NewsSentiment | None:
        """Get latest sentiment for symbol."""
        try:
            from models import NewsSentimentModel
            
            sentiment = self.db.query(NewsSentimentModel).filter(
                NewsSentimentModel.symbol == symbol
            ).order_by(NewsSentimentModel.created_at.desc()).first()
            
            if not sentiment:
                return None
            
            return NewsSentiment(
                id=sentiment.id,
                symbol=sentiment.symbol,
                period_start=sentiment.period_start,
                period_end=sentiment.period_end,
                total_articles=sentiment.total_articles,
                positive_count=sentiment.positive_count,
                negative_count=sentiment.negative_count,
                neutral_count=sentiment.neutral_count,
                avg_sentiment=sentiment.avg_sentiment,
                sentiment_trend=sentiment.sentiment_trend,
                avg_impact=sentiment.avg_impact,
                created_at=sentiment.created_at
            )
        except Exception as e:
            self.logger.error("Get latest sentiment failed", extra={"error": str(e)})
            return None
