"""Breakout signal detection service."""

import pandas as pd
import traceback
from datetime import datetime
from services.base_signal_service import BaseSignalService, Signal
from services.signal_repository import SignalRepository
from common.indicators import AdaptiveClusteringTolerance
from common.signal_strength import SignalStrengthCalculator, SignalStrengthWeights
from common.timezone import get_ist_now, format_ist
from common.exceptions import InsufficientDataError, ValidationError


class BreakoutService(BaseSignalService):
    """Detects resistance/support breakouts."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        self.tolerance_calc = AdaptiveClusteringTolerance(
            base_tolerance=config.get('base_tolerance', 0.01)
        )
        
        # Initialize strength calculator with configurable weights
        weights_config = config.get('strength_weights', {})
        weights = SignalStrengthWeights(
            breakout_magnitude=weights_config.get('magnitude', 0.30),
            breakout_touches=weights_config.get('touches', 0.40),
            breakout_age=weights_config.get('age', 0.30)
        )
        self.strength_calc = SignalStrengthCalculator(weights)
        
        self.min_touches = config.get('min_touches', 2)
        self.lookback = config.get('lookback_candles', 100)
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except Exception:
            return False
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect breakout signals."""
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch price data
            prices = self.repo.get_recent_prices(symbol, lookback=self.lookback)
            if len(prices) < 50:
                raise InsufficientDataError(
                    f"Need 50 candles, got {len(prices)} for {symbol}"
                )
            
            # Convert to dataframe
            data = self._prices_to_dataframe(prices)
            
            # Calculate resistance/support levels
            resistance = self._calculate_resistance(data)
            support = self._calculate_support(data)
            
            current_price = data['close'].iloc[-1]
            
            # Check for resistance breakout (BUY)
            if current_price > resistance['level']:
                break_magnitude = (current_price - resistance['level']) / resistance['level']
                strength = self.strength_calc.breakout.calculate(
                    break_magnitude=break_magnitude,
                    touches=resistance['touches'],
                    age_candles=resistance['age_candles']
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='BUY',
                    strength=strength,
                    reason=f"Broke above resistance at {resistance['level']:.2f}",
                    metadata={
                        'resistance_level': resistance['level'],
                        'break_magnitude': break_magnitude,
                        'touches': resistance['touches'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("breakout_detected")
                from services.system_metrics_collector import get_metrics_collector
                get_metrics_collector().record_signal()
                self.logger.info(
                    "Resistance breakout detected",
                    extra={"symbol": symbol, "strength": strength}
                )
                return signal
            
            # Check for support breakout (SELL)
            elif current_price < support['level']:
                break_magnitude = (support['level'] - current_price) / support['level']
                strength = self.strength_calc.breakout.calculate(
                    break_magnitude=break_magnitude,
                    touches=support['touches'],
                    age_candles=support['age_candles']
                )
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='SELL',
                    strength=strength,
                    reason=f"Broke below support at {support['level']:.2f}",
                    metadata={
                        'support_level': support['level'],
                        'break_magnitude': break_magnitude,
                        'touches': support['touches'],
                        'current_price': current_price
                    }
                )
                
                self.metrics.increment("breakout_detected")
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
            self.logger.error("Breakout detection failed", extra={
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
    
    def _calculate_resistance(self, data: pd.DataFrame) -> dict:
        """Calculate resistance level."""
        highs = self._find_local_highs(data)
        
        if not highs:
            return {
                'level': data['high'].max(),
                'touches': 1,
                'age_candles': len(data)
            }
        
        # Get adaptive tolerance
        tolerance = self.tolerance_calc.get_tolerance_for_symbol(data)
        
        # Cluster highs
        clusters = self._cluster_levels(highs, tolerance)
        
        if not clusters:
            return {
                'level': data['high'].max(),
                'touches': 1,
                'age_candles': len(data)
            }
        
        # Find strongest cluster
        strongest = max(clusters, key=lambda c: len(c['touches']))
        
        return {
            'level': strongest['level'],
            'touches': len(strongest['touches']),
            'age_candles': len(data) - strongest['touches'][-1]
        }
    
    def _calculate_support(self, data: pd.DataFrame) -> dict:
        """Calculate support level."""
        lows = self._find_local_lows(data)
        
        if not lows:
            return {
                'level': data['low'].min(),
                'touches': 1,
                'age_candles': len(data)
            }
        
        # Get adaptive tolerance
        tolerance = self.tolerance_calc.get_tolerance_for_symbol(data)
        
        # Cluster lows
        clusters = self._cluster_levels(lows, tolerance)
        
        if not clusters:
            return {
                'level': data['low'].min(),
                'touches': 1,
                'age_candles': len(data)
            }
        
        # Find strongest cluster
        strongest = max(clusters, key=lambda c: len(c['touches']))
        
        return {
            'level': strongest['level'],
            'touches': len(strongest['touches']),
            'age_candles': len(data) - strongest['touches'][-1]
        }
    
    def _find_local_highs(self, data: pd.DataFrame) -> list:
        """Find local high points."""
        highs = []
        
        for i in range(1, len(data) - 1):
            if (data.iloc[i]['high'] > data.iloc[i-1]['high'] and
                data.iloc[i]['high'] > data.iloc[i+1]['high']):
                highs.append({
                    'price': data.iloc[i]['high'],
                    'index': i
                })
        
        return highs
    
    def _find_local_lows(self, data: pd.DataFrame) -> list:
        """Find local low points."""
        lows = []
        
        for i in range(1, len(data) - 1):
            if (data.iloc[i]['low'] < data.iloc[i-1]['low'] and
                data.iloc[i]['low'] < data.iloc[i+1]['low']):
                lows.append({
                    'price': data.iloc[i]['low'],
                    'index': i
                })
        
        return lows
    
    def _cluster_levels(self, levels: list, tolerance: float) -> list:
        """Cluster nearby levels."""
        if not levels:
            return []
        
        clusters = []
        sorted_levels = sorted(levels, key=lambda l: l['price'])
        
        current_cluster = [sorted_levels[0]]
        
        for level in sorted_levels[1:]:
            # Check if within tolerance
            if abs(level['price'] - current_cluster[0]['price']) / current_cluster[0]['price'] <= tolerance:
                current_cluster.append(level)
            else:
                if len(current_cluster) >= self.min_touches:
                    clusters.append({
                        'level': sum(l['price'] for l in current_cluster) / len(current_cluster),
                        'touches': [l['index'] for l in current_cluster]
                    })
                current_cluster = [level]
        
        if len(current_cluster) >= self.min_touches:
            clusters.append({
                'level': sum(l['price'] for l in current_cluster) / len(current_cluster),
                'touches': [l['index'] for l in current_cluster]
            })
        
        return clusters
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'breakout_detected': self.metrics.get('breakout_detected', 0),
            'detection_errors': self.metrics.get('detection_errors', 0)
        }
