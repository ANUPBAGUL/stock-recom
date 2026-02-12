"""Statistical filters for noise filtering."""

import pandas as pd
import numpy as np
from ..config import NoiseFilterConfig


class StatisticalFilter:
    """Statistical filtering using percentage threshold and z-score."""
    
    def __init__(self, config: NoiseFilterConfig):
        self.config = config
    
    def apply_percentage_filter(
        self,
        data: pd.DataFrame,
        threshold: float | None = None
    ) -> pd.DataFrame:
        """Filter moves below percentage threshold."""
        if threshold is None:
            threshold = self.config.default_pct
        
        # Calculate percentage change
        data['pct_change'] = abs(data['close'].pct_change() * 100)
        
        # Filter significant moves
        significant = data[data['pct_change'] >= threshold].copy()
        
        return significant
    
    def detect_outliers_zscore(
        self,
        data: pd.DataFrame,
        threshold: float | None = None
    ) -> pd.DataFrame:
        """Detect outliers using z-score method."""
        if threshold is None:
            threshold = self.config.z_score_threshold
        
        if len(data) < 2:
            data['z_score'] = 0.0
            data['is_outlier'] = False
            return data
        
        # Calculate z-score
        mean = data['pct_change'].mean()
        std = data['pct_change'].std()
        
        if std == 0:
            data['z_score'] = 0.0
            data['is_outlier'] = False
        else:
            data['z_score'] = (data['pct_change'] - mean) / std
            data['is_outlier'] = abs(data['z_score']) > threshold
        
        return data
    
    def detect_outliers_iqr(self, data: pd.DataFrame) -> pd.DataFrame:
        """Detect outliers using IQR method."""
        if len(data) < 4:
            data['is_outlier'] = False
            return data
        
        Q1 = data['pct_change'].quantile(0.25)
        Q3 = data['pct_change'].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - self.config.iqr_multiplier * IQR
        upper_bound = Q3 + self.config.iqr_multiplier * IQR
        
        data['is_outlier'] = (
            (data['pct_change'] < lower_bound) |
            (data['pct_change'] > upper_bound)
        )
        
        return data
    
    def detect_outliers(self, data: pd.DataFrame) -> pd.DataFrame:
        """Detect outliers using configured method."""
        if self.config.outlier_method == "iqr":
            return self.detect_outliers_iqr(data)
        else:
            return self.detect_outliers_zscore(data)
