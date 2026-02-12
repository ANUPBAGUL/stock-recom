"""Parallel fetcher for concurrent data source requests."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable
from common.logging import get_logger


class ParallelFetcher:
    """Fetches data from multiple sources in parallel."""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.logger = get_logger(__name__)
    
    def fetch_parallel(
        self,
        items: list[str],
        fetch_fn: Callable,
        timeout: int = 30
    ) -> dict[str, any]:
        """
        Fetch items in parallel.
        
        Args:
            items: List of items to fetch (e.g., symbols)
            fetch_fn: Function to call for each item
            timeout: Timeout per item in seconds
        
        Returns:
            Dict mapping item to result
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {
                executor.submit(fetch_fn, item): item
                for item in items
            }
            
            for future in as_completed(futures, timeout=timeout):
                item = futures[future]
                try:
                    results[item] = future.result()
                except Exception as e:
                    self.logger.error(f"Failed to fetch {item}", extra={"error": str(e)})
                    results[item] = None
        
        return results
