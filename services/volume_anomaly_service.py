"""Volume anomaly signal detection service."""

import pandas as pd
from datetime import datetime
from services.base_signal_service import BaseSignalService, Signal
from services.signal_repository import SignalRepository
from common.signal_strength import SignalStrengthCalculator, SignalStrengthWeights


class VolumeAnomalyService(BaseSignalService):
    """Detects volume anomalies."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        
        self.spike_threshold = config.get('spike_threshold', 2.0)
        self.lookback = config.get('lookback_candles', 20)
        
        # Initialize strength calculator with configurable weights
        weights_config = config.get('strength_weights', {})
        weights = SignalStrengthWeights(
            volume_ratio=weights_config.get('ratio', 1.0)
        )
        self.strength_calc = SignalStrengthCalculator(weights)
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except Exception:
            return False
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect volume anomalies."""
        try:
            self.metrics.increment("detect_attempts")
            
            # Fetch price data
            prices = self.repo.get_recent_prices(symbol, lookback=self.lookback + 5)
            if len(prices) < self.lookback:
                self.logger.warning(
                    "Insufficient data for volume detection",
                    extra={"symbol": symbol, "available": len(prices)}
                )
                return None
            
            # Convert to dataframe
            data = self._prices_to_dataframe(prices)
            
            # Detect volume spike
            spike = self._detect_spike(data)
            
            if spike is None:
                return None
            
            # Determine direction based on price movement
            current_price = data['close'].iloc[-1]
            prev_price = data['close'].iloc[-2]
            
            if current_price > prev_price:
                direction = 'BUY'
                reason = f"Volume spike ({spike['ratio']:.1f}x) with price increase"
            else:
                direction = 'SELL'
                reason = f"Volume spike ({spike['ratio']:.1f}x) with price decrease"
            
            # Calculate strength
            strength = self.strength_calc.volume.calculate(
                volume_ratio=spike['ratio']
            )
            
            signal = self._create_signal(
                symbol=symbol,
                direction=direction,
                strength=strength,
                reason=reason,
                metadata={
                    'volume': spike['volume'],
                    'volume_avg': spike['volume_avg'],
                    'volume_ratio': spike['ratio'],
                    'current_price': current_price
                }
            )
            
            self.metrics.increment("volume_anomaly_detected")
            from services.system_metrics_collector import get_metrics_collector
            get_metrics_collector().record_signal()
            self.logger.info(
                "Volume anomaly detected",
                extra={"symbol": symbol, "ratio": spike['ratio']}
            )
            return signal
            
        except Exception as e:
            self.logger.error(
                "Volume detection failed",
                extra={"symbol": symbol, "error": str(e)}
            )
            self.metrics.increment("detection_errors")
            return None
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'volume_anomaly_detected': self.metrics.get('volume_anomaly_detected', 0),
            'detection_errors': self.metrics.get('detection_errors', 0)
        }
    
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
    
    def _detect_spike(self, data: pd.DataFrame) -> dict | None:
        """Detect volume spike."""
        current_volume = data['volume'].iloc[-1]
        avg_volume = data['volume'].iloc[-self.lookback:-1].mean()
        
        ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
        
        if ratio >= self.spike_threshold:
            return {
                'volume': current_volume,
                'volume_avg': avg_volume,
                'ratio': ratio
            }
        
        return None
