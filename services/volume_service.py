"""Volume anomaly signal detection service."""

import pandas as pd
from services.base_signal_service import BaseSignalService, Signal
from services.signal_repository import SignalRepository


class VolumeAnomalyService(BaseSignalService):
    """Detects volume anomalies."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = SignalRepository(db)
        self.lookback = config.get('lookback_candles', 20)
        self.threshold = config.get('threshold', 1.5)
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def detect(self, symbol: str, timeframe: str = '5m') -> Signal | None:
        """Detect volume anomalies."""
        try:
            self.metrics.increment("detect_attempts")
            
            prices = self.repo.get_recent_prices(symbol, lookback=self.lookback)
            if len(prices) < 10:
                return None
            
            data = pd.DataFrame([
                {
                    'volume': p.volume,
                    'close': p.close,
                    'high': p.high,
                    'low': p.low
                }
                for p in prices
            ])
            
            avg_volume = data['volume'].iloc[:-1].mean()
            current_volume = data['volume'].iloc[-1]
            
            if current_volume > avg_volume * self.threshold:
                strength = min(current_volume / (avg_volume * self.threshold), 1.0)
                
                signal = self._create_signal(
                    symbol=symbol,
                    direction='BUY',
                    strength=strength,
                    reason=f"Volume spike: {current_volume/avg_volume:.1f}x average",
                    metadata={'volume_ratio': current_volume / avg_volume}
                )
                
                self.metrics.increment("anomaly_detected")
                return signal
            
            return None
            
        except Exception as e:
            self.logger.error(f"Volume detection failed: {e}")
            self.metrics.increment("detection_errors")
            return None
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'detect_attempts': self.metrics.get('detect_attempts', 0),
            'anomaly_detected': self.metrics.get('anomaly_detected', 0),
            'detection_errors': self.metrics.get('detection_errors', 0)
        }
