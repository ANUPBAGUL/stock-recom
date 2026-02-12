"""Market Regime Service - Detects market conditions (bullish/bearish/sideways)."""

import pandas as pd
import traceback
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc

from common.base_service import BaseService
from common.indicators import (
    IndicatorConfig,
    ADXCalculator,
    ATRCalculator
)
from common.logging import get_logger
from models import MarketRegime as MarketRegimeModel, PriceRaw


class MarketRegimeService(BaseService):
    """Detects market regime (bullish/bearish/sideways)."""
    
    def __init__(self, config: dict, db: Session):
        super().__init__(config, db)
        self.db = db
        
        # Indicator configuration
        self.indicator_config = IndicatorConfig(
            adx_period=config.get('adx_period', 14),
            atr_period=config.get('atr_period', 14)
        )
        
        self.adx_calc = ADXCalculator(self.indicator_config)
        self.atr_calc = ATRCalculator(self.indicator_config)
        
        self.lookback = config.get('lookback_candles', 100)
    
    def detect_regime(self, symbol: str) -> dict | None:
        """Detect market regime for symbol.
        
        Returns:
            dict with regime, trend_strength, volatility, support, resistance, etc.
        """
        try:
            self.metrics.increment("detect_attempts")
            
            # Get price data
            prices = self._get_recent_prices(symbol, self.lookback)
            if len(prices) < 50:
                self.logger.warning("Insufficient data", extra={"symbol": symbol})
                return None
            
            # Convert to dataframe
            data = self._prices_to_dataframe(prices)
            
            # Calculate indicators
            sma_short = data['close'].rolling(window=20).mean().iloc[-1]
            sma_long = data['close'].rolling(window=50).mean().iloc[-1]
            
            # Trend detection
            trend_strength = self._calculate_trend_strength(sma_short, sma_long, data['close'].iloc[-1])
            trend_direction = 1.0 if sma_short > sma_long else -1.0
            
            # Volatility
            volatility = data['close'].pct_change().std() * 100
            volatility_percentile = self._calculate_volatility_percentile(volatility)
            
            # ADX for trend confirmation
            adx_result = self.adx_calc.calculate(data)
            adx_value = adx_result['value'] if adx_result else 0
            
            # Support/Resistance
            support = data['low'].rolling(window=20).min().iloc[-1]
            resistance = data['high'].rolling(window=20).max().iloc[-1]
            
            # ATR
            atr = self.atr_calc.calculate(data) or 0
            
            # Classify regime
            regime = self._classify_regime(sma_short, sma_long, adx_value, trend_strength)
            
            # Calculate confidence
            confidence = self._calculate_confidence(regime, trend_strength, adx_value)
            
            # Create result
            result = {
                'symbol': symbol,
                'regime': regime,
                'trend_strength': trend_strength,
                'trend_direction': trend_direction,
                'volatility': volatility,
                'volatility_percentile': volatility_percentile,
                'support_level': float(support),
                'resistance_level': float(resistance),
                'confidence': confidence,
                'sma_short': float(sma_short),
                'sma_long': float(sma_long),
                'atr': float(atr),
                'adx': adx_value,
                'detected_at': datetime.utcnow()
            }
            
            # Save to database
            self._save_regime(result)
            
            self.metrics.increment("regime_detected")
            self.logger.info("Regime detected", extra={
                "symbol": symbol,
                "regime": regime,
                "strength": trend_strength
            })
            
            return result
            
        except Exception as e:
            self.logger.error("Regime detection failed", extra={
                "symbol": symbol,
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            self.metrics.increment("detection_errors")
            return None
    
    def get_regime_multiplier(self, regime: dict, direction: str) -> float:
        """Get multiplier for signal based on regime alignment.
        
        Args:
            regime: Market regime dict
            direction: 'BUY' or 'SELL'
        
        Returns:
            Multiplier (0.5-1.5) to adjust signal confidence
        """
        regime_type = regime.get('regime', 'sideways')
        trend_strength = regime.get('trend_strength', 0.5)
        
        if regime_type == 'sideways':
            return 0.8
        
        is_aligned = (
            (regime_type == 'bullish' and direction == 'BUY') or
            (regime_type == 'bearish' and direction == 'SELL')
        )
        
        if is_aligned:
            # Boost aligned signals: 1.0 to 1.5
            return 1.0 + (trend_strength * 0.5)
        else:
            # Reduce misaligned signals: 0.5 to 0.8
            return 0.5 + (trend_strength * 0.3)
    
    def get_latest_regime(self, symbol: str) -> dict | None:
        """Get latest regime for symbol."""
        try:
            regime = self.db.query(MarketRegimeModel).filter(
                MarketRegimeModel.symbol == symbol
            ).order_by(desc(MarketRegimeModel.detected_at)).first()
            
            if not regime:
                return None
            
            return {
                'symbol': regime.symbol,
                'regime': regime.regime,
                'trend_strength': regime.trend_strength,
                'trend_direction': regime.trend_direction,
                'volatility': regime.volatility,
                'volatility_percentile': regime.volatility_percentile,
                'support_level': regime.support_level,
                'resistance_level': regime.resistance_level,
                'confidence': regime.confidence,
                'sma_short': regime.sma_short,
                'sma_long': regime.sma_long,
                'atr': regime.atr,
                'adx': regime.adx,
                'detected_at': regime.detected_at
            }
        except Exception as e:
            self.logger.error("Failed to get latest regime", extra={"error": str(e)})
            return None
    
    def _get_recent_prices(self, symbol: str, lookback: int) -> list:
        """Get recent price data."""
        try:
            prices = self.db.query(PriceRaw).filter(
                PriceRaw.symbol == symbol
            ).order_by(desc(PriceRaw.timestamp)).limit(lookback).all()
            
            return list(reversed(prices))
        except Exception as e:
            self.logger.error("Failed to get prices", extra={"error": str(e)})
            return []
    
    def _prices_to_dataframe(self, prices: list) -> pd.DataFrame:
        """Convert price objects to dataframe."""
        return pd.DataFrame([
            {
                'timestamp': p.timestamp,
                'open': p.open,
                'high': p.high,
                'low': p.low,
                'close': p.close,
                'volume': p.volume
            }
            for p in prices
        ])
    
    def _classify_regime(self, sma_short: float, sma_long: float, adx: float, trend_strength: float) -> str:
        """Classify market regime."""
        if sma_short > sma_long and adx > 25:
            return 'bullish'
        elif sma_short < sma_long and adx > 25:
            return 'bearish'
        else:
            return 'sideways'
    
    def _calculate_trend_strength(self, sma_short: float, sma_long: float, current_price: float) -> float:
        """Calculate trend strength (0-1)."""
        if sma_long == 0:
            return 0.0
        
        distance = abs(sma_short - sma_long) / sma_long
        strength = min(distance * 10, 1.0)
        return max(0.0, strength)
    
    def _calculate_volatility_percentile(self, volatility: float) -> float:
        """Convert volatility to percentile (0-100)."""
        percentile = min((volatility / 5.0) * 100, 100)
        return max(0, percentile)
    
    def _calculate_confidence(self, regime: str, trend_strength: float, adx: float) -> float:
        """Calculate confidence in regime classification."""
        if regime == 'sideways':
            return 0.5
        
        adx_score = min(adx / 50, 1.0)
        confidence = (trend_strength + adx_score) / 2
        return max(0.0, min(1.0, confidence))
    
    def _save_regime(self, regime_data: dict) -> None:
        """Save regime to database."""
        try:
            db_regime = MarketRegimeModel(
                symbol=regime_data['symbol'],
                regime=regime_data['regime'],
                trend_strength=regime_data['trend_strength'],
                trend_direction=regime_data['trend_direction'],
                volatility=regime_data['volatility'],
                volatility_percentile=regime_data['volatility_percentile'],
                support_level=regime_data['support_level'],
                resistance_level=regime_data['resistance_level'],
                confidence=regime_data['confidence'],
                sma_short=regime_data['sma_short'],
                sma_long=regime_data['sma_long'],
                atr=regime_data['atr'],
                adx=regime_data['adx'],
                detected_at=regime_data['detected_at'],
                created_at=datetime.utcnow()
            )
            
            self.db.add(db_regime)
            self.db.commit()
        except Exception as e:
            self.logger.error("Failed to save regime", extra={"error": str(e)})
            self.db.rollback()
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            self.db.query(MarketRegimeModel).limit(1).all()
            return True
        except Exception:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'regime_detected': self.metrics.get('regime_detected', 0),
            'detection_errors': self.metrics.get('detection_errors', 0)
        }
