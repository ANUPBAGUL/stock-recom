"""Repository for filtered moves persistence."""

from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
from common.repository import BaseRepository
from models import FilteredMove as FilteredMoveModel
from .models import FilteredMove, TrendType


class FilteredMoveRepository(BaseRepository):
    """Repository for filtered moves table."""
    
    def save(self, move: FilteredMove) -> FilteredMove:
        """Save a filtered move."""
        db_move = FilteredMoveModel(
            symbol=move.symbol,
            timestamp=move.timestamp,
            open=move.open,
            high=move.high,
            low=move.low,
            close=move.close,
            volume=move.volume,
            pct_change=move.pct_change,
            volume_ratio=move.volume_ratio,
            trend=move.trend.value,
            trend_strength=move.trend_strength,
            is_outlier=move.is_outlier,
            confidence=move.confidence,
            volume_confirmed=move.volume_confirmed,
            trend_confirmed=move.trend_confirmed,
        )
        self.db.add(db_move)
        self.commit()
        
        move.id = db_move.id
        move.created_at = db_move.created_at
        return move
    
    def save_batch(self, moves: list[FilteredMove]) -> list[FilteredMove]:
        """Save multiple filtered moves."""
        db_moves = [
            FilteredMoveModel(
                symbol=move.symbol,
                timestamp=move.timestamp,
                open=move.open,
                high=move.high,
                low=move.low,
                close=move.close,
                volume=move.volume,
                pct_change=move.pct_change,
                volume_ratio=move.volume_ratio,
                trend=move.trend.value,
                trend_strength=move.trend_strength,
                is_outlier=move.is_outlier,
                confidence=move.confidence,
                volume_confirmed=move.volume_confirmed,
                trend_confirmed=move.trend_confirmed,
            )
            for move in moves
        ]
        self.db.add_all(db_moves)
        self.commit()
        
        for move, db_move in zip(moves, db_moves):
            move.id = db_move.id
            move.created_at = db_move.created_at
        
        return moves
    
    def get_by_symbol_and_date(
        self, 
        symbol: str, 
        start: datetime, 
        end: datetime
    ) -> list[FilteredMove]:
        """Get filtered moves for symbol within date range."""
        results = self.db.query(FilteredMoveModel).filter(
            FilteredMoveModel.symbol == symbol,
            FilteredMoveModel.timestamp >= start,
            FilteredMoveModel.timestamp <= end,
        ).order_by(FilteredMoveModel.timestamp).all()
        
        return [
            FilteredMove(
                id=r.id,
                symbol=r.symbol,
                timestamp=r.timestamp,
                open=r.open,
                high=r.high,
                low=r.low,
                close=r.close,
                volume=r.volume,
                pct_change=r.pct_change,
                volume_ratio=r.volume_ratio,
                trend=TrendType(r.trend),
                trend_strength=r.trend_strength,
                is_outlier=r.is_outlier,
                confidence=r.confidence,
                volume_confirmed=r.volume_confirmed,
                trend_confirmed=r.trend_confirmed,
                created_at=r.created_at,
            )
            for r in results
        ]
    
    def get_latest(self, symbol: str, limit: int = 100) -> list[FilteredMove]:
        """Get latest filtered moves for symbol."""
        results = self.db.query(FilteredMoveModel).filter(
            FilteredMoveModel.symbol == symbol
        ).order_by(desc(FilteredMoveModel.timestamp)).limit(limit).all()
        
        return [
            FilteredMove(
                id=r.id,
                symbol=r.symbol,
                timestamp=r.timestamp,
                open=r.open,
                high=r.high,
                low=r.low,
                close=r.close,
                volume=r.volume,
                pct_change=r.pct_change,
                volume_ratio=r.volume_ratio,
                trend=TrendType(r.trend),
                trend_strength=r.trend_strength,
                is_outlier=r.is_outlier,
                confidence=r.confidence,
                volume_confirmed=r.volume_confirmed,
                trend_confirmed=r.trend_confirmed,
                created_at=r.created_at,
            )
            for r in reversed(results)
        ]
    
    def count_by_symbol(self, symbol: str) -> int:
        """Count filtered moves for symbol."""
        return self.db.query(FilteredMoveModel).filter(
            FilteredMoveModel.symbol == symbol
        ).count()
