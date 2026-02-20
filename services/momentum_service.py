"""Momentum signal detection service."""

import pandas as pd
import traceback
from datetime import datetime
from services.base_signal_service import BaseSignalService, Signal
from services.signal_repository import SignalRepository
from common.indicators import (
    IndicatorConfig,
    IndicatorValidator,
    RSICalculator,
    MACDCalculator,
    ADXCalculator
)
from common.signal_strength import SignalStrengthCalculator, SignalStrengthWeights
from common.timezone import get_ist_now, format_ist
from common.exceptions import InsufficientDataError, ValidationError


class MomentumService(BaseSignalService):
    """Detects momentum signals using technical indicators."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        
        # Initialize indicator components
        self.indicator_config = IndicatorConfig(
            rsi_period=config.get('rsi_period', 14),
            macd_fast=config.get('macd_fast', 12),
            macd_slow=config.get('macd_slow', 26),
            macd_signal=config.get('macd_signal', 9),
            adx_period=config.get('adx_period', 14)
        )
        
        self.validator = IndicatorValidator(self.indicator_config)
        self.rsi_calc = RSICalculator(self.indicator_config)
        self.macd_calc = MACDCalculator(self.indicator_config)
        self.adx_calc = ADXCalculator(self.indicator_config)
        
        # Initialize strength calculator with configurable weights
        weights_config = config.get('strength_weights', {})
        weights = SignalStrengthWeights(
            momentum_rsi=weights_config.get('rsi', 0.33),
            momentum_macd=weights_config.get('macd', 0.33),
            momentum_adx=weights_config.get('adx', 0.34)
        )
        self.strength_calc = SignalStrengthCalculator(weights)
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except Exception:
            return False
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect momentum signals."""
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch price data
            prices = self.repo.get_recent_prices(symbol, lookback=100)
            if len(prices) < 50:
                raise InsufficientDataError(
                    f"Need 50 candles, got {len(prices)} for {symbol}"
                )
            
            # Convert to dataframe
            data = self._prices_to_dataframe(prices)
            
            # Validate data sufficiency
            validation = self.validator.validate_all(len(data))
            if not all(validation.values()):
                self.logger.warning(
                    "Insufficient data for indicators",
                    extra={"symbol": symbol, "validation": validation}
                )
                return None
            
            # Calculate indicators safely
            rsi = self.rsi_calc.calculate(data)
            macd = self.macd_calc.calculate(data)
            adx = self.adx_calc.calculate(data)
            
            # Handle None results
            if rsi is None or macd is None or adx is None:
                self.logger.warning(
                    "Indicator calculation failed",
                    extra={
                        "symbol": symbol,
                        "rsi": rsi is not None,
                        "macd": macd is not None,
                        "adx": adx is not None
                    }
                )
                return None
            
            current_price = data['close'].iloc[-1]
            
            # Check for BUY momentum
            if self._is_buy_momentum(rsi, macd, adx):
                strength = self.strength_calc.momentum.calculate(
                    rsi_value=rsi['value'],
                    macd_histogram=macd['histogram'],
                    adx_value=adx['value'],
                    direction='BUY'
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='BUY',
                    strength=strength,
                    reason=f"Bullish momentum: RSI={rsi['value']:.1f}, MACD={'positive' if macd['positive'] else 'negative'}",
                    metadata={
                        'rsi': rsi['value'],
                        'macd_histogram': macd['histogram'],
                        'adx': adx['value'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("momentum_detected")
                from services.system_metrics_collector import get_metrics_collector
                get_metrics_collector().record_signal()
                self.logger.info(
                    "Bullish momentum detected",
                    extra={"symbol": symbol, "strength": strength}
                )
                return signal
            
            # Check for SELL momentum
            elif self._is_sell_momentum(rsi, macd, adx):
                strength = self.strength_calc.momentum.calculate(
                    rsi_value=rsi['value'],
                    macd_histogram=macd['histogram'],
                    adx_value=adx['value'],
                    direction='SELL'
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='SELL',
                    strength=strength,
                    reason=f"Bearish momentum: RSI={rsi['value']:.1f}, MACD={'positive' if macd['positive'] else 'negative'}",
                    metadata={
                        'rsi': rsi['value'],
                        'macd_histogram': macd['histogram'],
                        'adx': adx['value'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("momentum_detected")
                from services.system_metrics_collector import get_metrics_collector
                get_metrics_collector().record_signal()
                return signal
            
            return None
            
        except InsufficientDataError as e:
            self.logger.warning("Insufficient data", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_skipped")
            return None
            
        except ValidationError as e:
            self.logger.warning("Validation failed", extra={
                "symbol": symbol,
                "error": str(e)
            })
            self.metrics.increment("detection_skipped")
            return None
            
        except Exception as e:
            self.logger.error("Momentum detection failed", extra={
                "symbol": symbol,
                "error": str(e),
                "traceback": traceback.format_exc()
            })
            self.metrics.increment("detection_errors")
            raise
    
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
    
    def _is_buy_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bullish momentum."""
        rsi_bullish = rsi['value'] > 50
        macd_bullish = macd['positive'] and macd['histogram'] > 0
        adx_strong = adx['strong_trend']
        
        # Need at least 2 of 3 indicators
        return sum([rsi_bullish, macd_bullish, adx_strong]) >= 2
    
    def _is_sell_momentum(self, rsi: dict, macd: dict, adx: dict) -> bool:
        """Check for bearish momentum."""
        rsi_bearish = rsi['value'] < 50
        macd_bearish = not macd['positive'] and macd['histogram'] < 0
        adx_strong = adx['strong_trend']
        
        # Need at least 2 of 3 indicators
        return sum([rsi_bearish, macd_bearish, adx_strong]) >= 2
    
    def update_strength_weights(self, new_weights: SignalStrengthWeights):
        """Update strength calculation weights (called by learning engine)."""
        self.strength_calc.update_weights(new_weights)
        self.logger.info(
            "Momentum strength weights updated",
            extra={'weights': new_weights.to_dict()}
        )
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'momentum_detected': self.metrics.get('momentum_detected', 0),
            'detection_errors': self.metrics.get('detection_errors', 0)
        }
