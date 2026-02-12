"""Market regime repository."""

from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
from common.repository import BaseRepository
from services.market_regime_models import MarketRegime


class RegimeRepository(BaseRepository):
    """Repository for market regime persistence."""
    
    def __init__(self, db: Session):
        super().__init__(db)
    
    def insert_regime(self, regime: MarketRegime) -> MarketRegime:
        """Insert regime into database."""
        try:
            from models import MarketRegimeModel
            
            model = MarketRegimeModel(
                symbol=regime.symbol,
                regime=regime.regime,
                trend_strength=regime.trend_strength,
                trend_direction=regime.trend_direction,
                volatility=regime.volatility,
                volatility_percentile=regime.volatility_percentile,
                support_level=regime.support_level,
                resistance_level=regime.resistance_level,
                confidence=regime.confidence,
                sma_short=regime.sma_short,
                sma_long=regime.sma_long,
                atr=regime.atr,
                adx=regime.adx,
                detected_at=regime.detected_at,
                created_at=datetime.utcnow()
            )
            self.db.add(model)
            self.db.commit()
            return regime
        except Exception as e:
            self.db.rollback()
            self.logger.error("Insert regime failed", extra={"error": str(e)})
            raise
    
    def get_latest_regime(self, symbol: str) -> MarketRegime | None:
        """Get most recent regime for symbol."""
        try:
            from models import MarketRegimeModel
            
            result = self.db.query(MarketRegimeModel).filter(
                MarketRegimeModel.symbol == symbol
            ).order_by(desc(MarketRegimeModel.created_at)).first()
            
            if not result:
                return None
            
            return MarketRegime(
                id=result.id,
                symbol=result.symbol,
                regime=result.regime,
                trend_strength=result.trend_strength,
                trend_direction=result.trend_direction,
                volatility=result.volatility,
                volatility_percentile=result.volatility_percentile,
                support_level=result.support_level,
                resistance_level=result.resistance_level,
                confidence=result.confidence,
                sma_short=result.sma_short,
                sma_long=result.sma_long,
                atr=result.atr,
                adx=result.adx,
                detected_at=result.detected_at,
                created_at=result.created_at
            )
        except Exception as e:
            self.logger.error("Get latest regime failed", extra={"error": str(e)})
            return None
    
    def get_historical_prices(self, symbol: str, lookback: int = 200) -> list:
        """Get historical price data for regime calculation."""
        try:
            from models import PriceRaw
            
            results = self.db.query(PriceRaw).filter(
                PriceRaw.symbol == symbol
            ).order_by(desc(PriceRaw.timestamp)).limit(lookback).all()
            
            return list(reversed(results))
        except Exception as e:
            self.logger.error("Get historical prices failed", extra={"error": str(e)})
            return []
    
    def health_check(self) -> bool:
        """Check database connectivity."""
        try:
            from models import MarketRegimeModel
            self.db.query(MarketRegimeModel).limit(1).all()
            return True
        except:
            return False
