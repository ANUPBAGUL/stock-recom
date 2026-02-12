"""Volume filters for noise filtering."""

import pandas as pd
from ..config import NoiseFilterConfig


class VolumeFilter:
    """Volume-based filtering."""
    
    def __init__(self, config: NoiseFilterConfig):
        self.config = config
    
    def apply_volume_filter(
        self,
        data: pd.DataFrame,
        min_ratio: float | None = None
    ) -> pd.DataFrame:
        """Confirm price moves with volume."""
        if min_ratio is None:
            min_ratio = self.config.min_volume_ratio
        
        # Calculate volume MA
        data['volume_ma'] = data['volume'].rolling(
            window=self.config.volume_lookback_period
        ).mean()
        
        # Calculate volume ratio
        data['volume_ratio'] = data['volume'] / data['volume_ma']
        data['volume_ratio'] = data['volume_ratio'].fillna(1.0)
        
        # Confirm moves with sufficient volume
        data['volume_confirmed'] = data['volume_ratio'] >= min_ratio
        
        return data
    
    def detect_volume_spikes(
        self,
        data: pd.DataFrame,
        spike_threshold: float | None = None
    ) -> pd.DataFrame:
        """Detect unusual volume spikes."""
        if spike_threshold is None:
            spike_threshold = self.config.spike_threshold
        
        if 'volume_ratio' not in data.columns:
            data = self.apply_volume_filter(data)
        
        data['is_volume_spike'] = data['volume_ratio'] >= spike_threshold
        
        # Volume spike without price movement = potential accumulation
        data['accumulation_signal'] = (
            data['is_volume_spike'] &
            (data['pct_change'] < 0.5)
        )
        
        return data
