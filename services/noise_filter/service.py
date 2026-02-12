"""Noise Filter Service - Main implementation."""

import pandas as pd
from datetime import datetime
from sqlalchemy.orm import Session
from common.base_service import BaseService
from common.logging import get_logger
from common.timezone import get_ist_now
from services.system_metrics_collector import get_metrics_collector
from models import PriceRaw
from .config import NoiseFilterConfig
from .repository import FilteredMoveRepository
from .models import FilteredMove, TrendType, ValidationResult, FilteringResult
from .filters import (
    StatisticalFilter,
    VolumeFilter,
    TrendFilter,
    AdaptiveThresholdCalculator,
)
from .cache import NoiseFilterCache
from .batch_processor import BatchProcessor


class NoiseFilterService(BaseService):
    """Service for filtering market noise from price data."""
    
    def __init__(self, config: NoiseFilterConfig, db: Session, redis_client=None):
        """Initialize noise filter service.
        
        Args:
            config: Noise filter configuration
            db: Database session
            redis_client: Optional Redis client for caching
        """
        super().__init__(config.__dict__, db)
        self.config = config
        self.repo = FilteredMoveRepository(db)
        self.statistical_filter = StatisticalFilter(config)
        self.volume_filter = VolumeFilter(config)
        self.trend_filter = TrendFilter(config)
        self.adaptive_calculator = AdaptiveThresholdCalculator(config)
        self.cache = NoiseFilterCache(config, redis_client)
        self.batch_processor = BatchProcessor(config, self.cache, self.logger)
        self.metrics_collector = get_metrics_collector()
    
    def filter_moves(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> list[FilteredMove]:
        """Filter price moves for a symbol within date range."""
        try:
            # Get raw price data
            raw_data = self._get_raw_prices(symbol, start, end)
            
            if len(raw_data) < self.config.lookback_candles:
                self.logger.warning(
                    "Insufficient data for filtering",
                    extra={
                        "symbol": symbol,
                        "required": self.config.lookback_candles,
                        "available": len(raw_data),
                    }
                )
                return []
            
            # Validate data
            validation = self._validate_data(raw_data)
            if not validation.is_valid:
                self.logger.error(
                    "Data validation failed",
                    extra={"symbol": symbol, "issues": validation.issues}
                )
                self.metrics.increment("validation_errors")
                return []
            
            # Apply filters
            filtered_data = self._apply_filters(raw_data)
            
            # Calculate confidence scores
            filtered_data = self._calculate_confidence(filtered_data)
            
            # Convert to models
            moves = self._convert_to_models(filtered_data, symbol)
            
            # Persist
            if moves:
                self.repo.save_batch(moves)
            
            # Log metrics
            self.metrics.increment("filter_requests")
            self.metrics.gauge("filtered_moves", len(moves))
            self.metrics_collector.record_signal(len(moves), "noise_filter")
            
            return moves
            
        except Exception as e:
            self.logger.error(
                "Error filtering moves",
                extra={"symbol": symbol, "error": str(e)}
            )
            self.metrics.increment("filter_errors")
            self.metrics_collector.record_error("noise_filter")
            raise
    
    def filter_batch(
        self,
        symbols: list[str],
        start: datetime,
        end: datetime,
        use_parallel: bool = True
    ) -> dict[str, list[FilteredMove]]:
        """Filter moves for multiple symbols.
        
        Args:
            symbols: List of stock symbols
            start: Start datetime
            end: End datetime
            use_parallel: Whether to use parallel processing
            
        Returns:
            Dictionary mapping symbol to filtered moves
        """
        if use_parallel and len(symbols) > 5:
            return self._filter_batch_parallel(symbols, start, end)
        else:
            return self._filter_batch_sequential(symbols, start, end)
    
    def _filter_batch_sequential(
        self,
        symbols: list[str],
        start: datetime,
        end: datetime
    ) -> dict[str, list[FilteredMove]]:
        """Filter moves sequentially (for small batches)."""
        results = {}
        for symbol in symbols:
            try:
                results[symbol] = self.filter_moves(symbol, start, end)
            except Exception as e:
                self.logger.error(
                    "Failed to filter symbol",
                    extra={"symbol": symbol, "error": str(e)}
                )
                results[symbol] = []
        
        return results
    
    def _filter_batch_parallel(
        self,
        symbols: list[str],
        start: datetime,
        end: datetime
    ) -> dict[str, list[FilteredMove]]:
        """Filter moves in parallel (for large batches)."""
        def fetch_data(symbol: str, start: datetime, end: datetime) -> pd.DataFrame:
            """Fetch raw price data."""
            return self._get_raw_prices(symbol, start, end)
        
        def filter_data(symbol: str, data: pd.DataFrame) -> list[FilteredMove]:
            """Filter data for symbol."""
            if len(data) < self.config.lookback_candles:
                return []
            
            validation = self._validate_data(data)
            if not validation.is_valid:
                return []
            
            filtered_data = self._apply_filters(data)
            filtered_data = self._calculate_confidence(filtered_data)
            
            return self._convert_to_models(filtered_data, symbol)
        
        results = self.batch_processor.process_batch(
            symbols,
            fetch_data,
            filter_data,
            start,
            end
        )
        
        # Persist results
        for symbol, moves in results.items():
            if moves:
                try:
                    self.repo.save_batch(moves)
                except Exception as e:
                    self.logger.error(
                        "Failed to persist moves",
                        extra={"symbol": symbol, "error": str(e)}
                    )
        
        self.metrics.increment("batch_filter_requests")
        self.metrics.gauge("batch_symbols_processed", len(symbols))
        self.metrics_collector.record_data(len(symbols), "noise_filter_batch")
        
        return results
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except Exception as e:
            self.logger.error("Health check failed", extra={"error": str(e)})
            return False
    
    def get_cache_stats(self) -> dict:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        return self.cache.get_stats()
    
    def clear_cache(self, symbol: str = None) -> bool:
        """Clear cache for symbol or all.
        
        Args:
            symbol: Optional symbol to clear (clears all if None)
            
        Returns:
            True if cleared successfully
        """
        if symbol:
            return self.cache.invalidate_symbol(symbol)
        else:
            return self.cache.clear_all()
    
    # Private methods
    
    def _get_raw_prices(
        self,
        symbol: str,
        start: datetime,
        end: datetime
    ) -> pd.DataFrame:
        """Get raw price data from database."""
        results = self.db.query(PriceRaw).filter(
            PriceRaw.symbol == symbol,
            PriceRaw.timestamp >= start,
            PriceRaw.timestamp <= end,
        ).order_by(PriceRaw.timestamp).all()
        
        data = pd.DataFrame([
            {
                "timestamp": r.timestamp,
                "open": r.open,
                "high": r.high,
                "low": r.low,
                "close": r.close,
                "volume": r.volume,
            }
            for r in results
        ])
        
        return data
    
    def _validate_data(self, data: pd.DataFrame) -> ValidationResult:
        """Validate raw price data quality."""
        issues = []
        
        if data.empty:
            issues.append("Empty dataset")
            return ValidationResult(is_valid=False, issues=issues)
        
        # Check timezone (should be IST)
        if data['timestamp'].dt.tz is None:
            self.logger.warning("Timestamps are timezone-naive, assuming IST")
        
        # Check for missing values
        if data.isnull().any().any():
            issues.append("Missing OHLCV values")
        
        # Check OHLC consistency
        invalid_ohlc = data[data['high'] < data['low']]
        if not invalid_ohlc.empty:
            issues.append(f"Invalid OHLC: {len(invalid_ohlc)} rows")
        
        # Check for duplicates
        duplicates = data[data.duplicated(subset=['timestamp'])]
        if not duplicates.empty:
            issues.append(f"Duplicate timestamps: {len(duplicates)}")
        
        return ValidationResult(
            is_valid=len(issues) == 0,
            issues=issues,
            rows_validated=len(data),
            rows_failed=len(invalid_ohlc),
        )
    
    def _apply_filters(self, data: pd.DataFrame) -> pd.DataFrame:
        """Apply multi-layer filtering."""
        # Calculate percentage change
        data['pct_change'] = abs(data['close'].pct_change() * 100)
        
        # Adaptive threshold
        adaptive_threshold = self.adaptive_calculator.calculate(data)
        
        # Layer 1: Percentage filter
        data = self.statistical_filter.apply_percentage_filter(
            data,
            threshold=adaptive_threshold
        )
        
        if data.empty:
            return data
        
        # Layer 2: Outlier detection
        data = self.statistical_filter.detect_outliers(data)
        
        # Layer 3: Volume confirmation
        data = self.volume_filter.apply_volume_filter(data)
        
        # Layer 4: Trend confirmation
        data = self.trend_filter.apply_trend_filter(data)
        
        return data
    
    def _calculate_confidence(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate confidence scores for filtered moves."""
        data['confidence'] = 0.0
        
        # Magnitude score (0-0.3)
        pct_normalized = (data['pct_change'] / 5.0).clip(0, 1)
        data['confidence'] += pct_normalized * self.config.magnitude_weight
        
        # Volume score (0-0.25)
        volume_score = (data['volume_ratio'] / 3.0).clip(0, 1)
        data.loc[data['volume_confirmed'], 'confidence'] += (
            volume_score[data['volume_confirmed']] * self.config.volume_weight
        )
        
        # Trend score (0-0.25)
        trend_score = (data['trend_strength'] * 10).clip(0, 1)
        data.loc[data['trend_confirmed'], 'confidence'] += (
            trend_score[data['trend_confirmed']] * self.config.trend_weight
        )
        
        # Outlier bonus (0-0.2)
        data.loc[data['is_outlier'], 'confidence'] += self.config.outlier_weight
        
        # Clamp to 0-1
        data['confidence'] = data['confidence'].clip(0, 1)
        
        return data
    
    def _convert_to_models(
        self,
        data: pd.DataFrame,
        symbol: str
    ) -> list[FilteredMove]:
        """Convert dataframe to FilteredMove models."""
        moves = []
        
        for _, row in data.iterrows():
            move = FilteredMove(
                symbol=symbol,
                timestamp=row['timestamp'],
                open=row['open'],
                high=row['high'],
                low=row['low'],
                close=row['close'],
                volume=int(row['volume']),
                pct_change=row['pct_change'],
                volume_ratio=row['volume_ratio'],
                trend=TrendType(row['trend']),
                trend_strength=row['trend_strength'],
                is_outlier=bool(row['is_outlier']),
                confidence=row['confidence'],
                volume_confirmed=bool(row['volume_confirmed']),
                trend_confirmed=bool(row['trend_confirmed']),
            )
            moves.append(move)
        
        return moves
