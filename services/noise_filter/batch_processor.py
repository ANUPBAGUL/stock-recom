"""Batch processing for noise filter service."""

import pandas as pd
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional
import logging
from ..config import NoiseFilterConfig
from .cache import NoiseFilterCache


class BatchProcessor:
    """Optimized batch processing for multiple symbols."""
    
    def __init__(
        self,
        config: NoiseFilterConfig,
        cache: Optional[NoiseFilterCache] = None,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize batch processor.
        
        Args:
            config: Noise filter configuration
            cache: Optional cache layer
            logger: Optional logger instance
        """
        self.config = config
        self.cache = cache
        self.logger = logger or logging.getLogger(__name__)
        self.max_workers = config.parallel_workers
    
    def process_batch(
        self,
        symbols: list[str],
        data_fetcher,
        filter_func,
        start: datetime,
        end: datetime
    ) -> dict[str, list]:
        """Process multiple symbols in parallel.
        
        Args:
            symbols: List of stock symbols
            data_fetcher: Function to fetch raw data for symbol
            filter_func: Function to filter data for symbol
            start: Start datetime
            end: End datetime
            
        Returns:
            Dictionary mapping symbol to filtered moves
        """
        results = {}
        failed = []
        
        # Split into batches
        batches = self._create_batches(symbols, self.config.batch_size)
        
        for batch in batches:
            batch_results = self._process_batch_parallel(
                batch,
                data_fetcher,
                filter_func,
                start,
                end
            )
            results.update(batch_results)
            
            # Track failures
            for symbol, moves in batch_results.items():
                if moves is None:
                    failed.append(symbol)
        
        if failed:
            self.logger.warning(
                f"Failed to process {len(failed)} symbols: {failed}"
            )
        
        return results
    
    def _create_batches(self, items: list, batch_size: int) -> list[list]:
        """Create batches from items.
        
        Args:
            items: List of items
            batch_size: Size of each batch
            
        Returns:
            List of batches
        """
        batches = []
        for i in range(0, len(items), batch_size):
            batches.append(items[i:i + batch_size])
        return batches
    
    def _process_batch_parallel(
        self,
        symbols: list[str],
        data_fetcher,
        filter_func,
        start: datetime,
        end: datetime
    ) -> dict[str, list]:
        """Process batch in parallel using thread pool.
        
        Args:
            symbols: List of symbols in batch
            data_fetcher: Function to fetch data
            filter_func: Function to filter data
            start: Start datetime
            end: End datetime
            
        Returns:
            Dictionary of results
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(
                    self._process_single_symbol,
                    symbol,
                    data_fetcher,
                    filter_func,
                    start,
                    end
                ): symbol
                for symbol in symbols
            }
            
            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    moves = future.result()
                    results[symbol] = moves
                except Exception as e:
                    self.logger.error(
                        f"Error processing {symbol}: {str(e)}"
                    )
                    results[symbol] = None
        
        return results
    
    def _process_single_symbol(
        self,
        symbol: str,
        data_fetcher,
        filter_func,
        start: datetime,
        end: datetime
    ) -> Optional[list]:
        """Process single symbol.
        
        Args:
            symbol: Stock symbol
            data_fetcher: Function to fetch data
            filter_func: Function to filter data
            start: Start datetime
            end: End datetime
            
        Returns:
            List of filtered moves or None
        """
        try:
            # Fetch data
            data = data_fetcher(symbol, start, end)
            
            if data is None or len(data) == 0:
                return []
            
            # Filter data
            moves = filter_func(symbol, data)
            
            return moves
        except Exception as e:
            self.logger.error(
                f"Error processing {symbol}: {str(e)}"
            )
            return None
    
    def estimate_processing_time(
        self,
        num_symbols: int,
        avg_candles_per_symbol: int = 100
    ) -> float:
        """Estimate processing time for batch.
        
        Args:
            num_symbols: Number of symbols
            avg_candles_per_symbol: Average candles per symbol
            
        Returns:
            Estimated time in seconds
        """
        # Rough estimate: 0.05ms per candle
        time_per_symbol = (avg_candles_per_symbol * 0.00005)
        
        # Parallel processing reduces time
        num_batches = (num_symbols + self.config.batch_size - 1) // self.config.batch_size
        total_time = num_batches * time_per_symbol * self.config.batch_size / self.max_workers
        
        return total_time
    
    def get_optimal_batch_size(self, num_symbols: int) -> int:
        """Get optimal batch size for number of symbols.
        
        Args:
            num_symbols: Number of symbols to process
            
        Returns:
            Optimal batch size
        """
        # Aim for 10-20 batches for good parallelization
        optimal = max(
            self.config.batch_size,
            (num_symbols + 15) // 15
        )
        
        return min(optimal, 500)  # Cap at 500
