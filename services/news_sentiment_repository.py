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
        from models import NewsRaw
        
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        articles = self.db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol,
            NewsRaw.published_at >= cutoff_date
        ).order_by(NewsRaw.published_at.desc()).all()
        
        return [
            {
                'id': a.id,
                'symbol': a.symbol,
                'company_name': a.company_name,
                'title': a.title,
                'description': a.description,
                'url': a.url,
                'source': a.source,
                'published_at': a.published_at,
                'sentiment': a.sentiment
            }
            for a in articles
        ]
    
    def insert_sentiment(self, sentiment: NewsSentiment) -> int:
        """Insert sentiment analysis."""
        try:
            from models import NewsSentiment as NewsSentimentModel
            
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
            from models import NewsSignal as NewsSignalModel
            
            model = NewsSignalModel(
                symbol=signal.symbol,
                direction=signal.direction,
                strength=signal.strength,
                news_count=signal.news_count,
                avg_sentiment=signal.avg_sentiment,
                positive_count=signal.positive_count,
                negative_count=signal.negative_count,
                neutral_count=signal.neutral_count,
                avg_impact=signal.avg_impact,
                sentiment_trend=signal.sentiment_trend,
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
            from models import NewsSentiment as NewsSentimentModel
            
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
    
    def get_news_for_stock(self, symbol: str, limit: int = 20) -> list[dict]:
        """Get recent news articles for a stock with sentiment."""
        from models import NewsRaw
        
        articles = self.db.query(NewsRaw).filter(
            NewsRaw.symbol == symbol
        ).order_by(NewsRaw.published_at.desc()).limit(limit).all()
        
        return [
            {
                'id': a.id,
                'title': a.title,
                'description': a.description,
                'url': a.url,
                'source': a.source,
                'published_at': a.published_at.isoformat() if a.published_at else None,
                'sentiment': a.sentiment
            }
            for a in articles
        ]
