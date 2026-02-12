"""Repository for raw price data."""

from sqlalchemy.orm import Session
from models import PriceRaw
from common.repository import BaseRepository


class RawDataRepository(BaseRepository):
    """Repository for raw price data."""
    
    def __init__(self, db: Session):
        """Initialize repository.
        
        Args:
            db: Database session
        """
        super().__init__(db)
    
    def insert_price_candle(self, candle):
        """Insert single price candle.
        
        Args:
            candle: PriceCandle to insert
        """
        price_raw = PriceRaw(
            symbol=candle.symbol,
            timestamp=candle.timestamp,
            open=candle.open,
            high=candle.high,
            low=candle.low,
            close=candle.close,
            volume=candle.volume,
            source=candle.source,
            idempotency_key=candle.idempotency_key
        )
        
        self.db.add(price_raw)
        self.db.commit()
    
    def bulk_insert_candles(self, candles: list):
        """Bulk insert price candles.
        
        Args:
            candles: List of PriceCandle objects
        """
        price_raws = [
            PriceRaw(
                symbol=c.symbol,
                timestamp=c.timestamp,
                open=c.open,
                high=c.high,
                low=c.low,
                close=c.close,
                volume=c.volume,
                source=c.source,
                idempotency_key=c.idempotency_key
            )
            for c in candles
        ]
        
        self.db.bulk_save_objects(price_raws)
        self.db.commit()
    
    def exists_by_idempotency_key(self, key: str) -> bool:
        """Check if candle exists by idempotency key.
        
        Args:
            key: Idempotency key
            
        Returns:
            True if exists
        """
        return self.db.query(PriceRaw).filter(
            PriceRaw.idempotency_key == key
        ).first() is not None
    
    def get_latest_timestamp(self, symbol: str):
        """Get latest timestamp for symbol.
        
        Args:
            symbol: Stock symbol
            
        Returns:
            Latest timestamp or None
        """
        result = self.db.query(PriceRaw.timestamp).filter(
            PriceRaw.symbol == symbol
        ).order_by(PriceRaw.timestamp.desc()).first()
        
        return result[0] if result else None
    
    def get_price_candles(self, symbol: str, limit: int = 100):
        """Get price candles for symbol.
        
        Args:
            symbol: Stock symbol
            limit: Maximum number of candles
            
        Returns:
            List of PriceRaw objects
        """
        return self.db.query(PriceRaw).filter(
            PriceRaw.symbol == symbol
        ).order_by(PriceRaw.timestamp.desc()).limit(limit).all()
    
    def count_price_candles(self, symbol: str = None) -> int:
        """Count price candles.
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            Number of candles
        """
        query = self.db.query(PriceRaw)
        if symbol:
            query = query.filter(PriceRaw.symbol == symbol)
        return query.count()
