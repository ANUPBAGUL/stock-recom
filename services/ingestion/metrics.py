"""Comprehensive metrics collection for ingestion service."""

import time
from typing import Dict, Any


class IngestionMetrics:
    """Comprehensive metrics for ingestion service."""
    
    def __init__(self, metrics_collector):
        """Initialize metrics collector.
        
        Args:
            metrics_collector: Metrics collector instance
        """
        self.metrics = metrics_collector
    
    def record_fetch_attempt(self, source: str, symbol: str) -> float:
        """Record fetch attempt start time.
        
        Args:
            source: Data source name
            symbol: Stock symbol
            
        Returns:
            Start time for latency calculation
        """
        self.metrics.increment(f"fetch_attempts_{source}")
        return time.time()
    
    def record_fetch_success(
        self,
        source: str,
        symbol: str,
        candles_count: int,
        start_time: float
    ):
        """Record successful fetch.
        
        Args:
            source: Data source name
            symbol: Stock symbol
            candles_count: Number of candles fetched
            start_time: Fetch start time
        """
        latency = time.time() - start_time
        
        self.metrics.increment(f"fetch_success_{source}")
        self.metrics.histogram(f"fetch_latency_{source}", latency)
        self.metrics.gauge(f"data_quality_{source}", candles_count / 100)
        self.metrics.increment("candles_fetched", candles_count)
    
    def record_fetch_error(
        self,
        source: str,
        symbol: str,
        error: str,
        start_time: float
    ):
        """Record fetch error.
        
        Args:
            source: Data source name
            symbol: Stock symbol
            error: Error message
            start_time: Fetch start time
        """
        latency = time.time() - start_time
        
        self.metrics.increment(f"fetch_error_{source}")
        self.metrics.histogram(f"fetch_latency_{source}", latency)
        self.metrics.increment(f"fetch_error_rate_{source}")
    
    def record_rate_limit(self, source: str):
        """Record rate limit hit.
        
        Args:
            source: Data source name
        """
        self.metrics.increment(f"rate_limit_hit_{source}")
    
    def record_circuit_breaker_open(self, source: str):
        """Record circuit breaker open.
        
        Args:
            source: Data source name
        """
        self.metrics.increment(f"circuit_breaker_open_{source}")
        self.metrics.gauge(f"circuit_breaker_state_{source}", 1)
    
    def record_circuit_breaker_closed(self, source: str):
        """Record circuit breaker closed.
        
        Args:
            source: Data source name
        """
        self.metrics.gauge(f"circuit_breaker_state_{source}", 0)
    
    def record_ingestion(
        self,
        symbol: str,
        inserted: int,
        duplicates: int,
        start_time: float
    ):
        """Record ingestion operation.
        
        Args:
            symbol: Stock symbol
            inserted: Number of candles inserted
            duplicates: Number of duplicates detected
            start_time: Ingestion start time
        """
        duration = time.time() - start_time
        
        self.metrics.increment("candles_ingested", inserted)
        self.metrics.increment("duplicates_detected", duplicates)
        self.metrics.histogram("ingestion_duration", duration)
        
        if duplicates > 0:
            duplicate_rate = duplicates / (inserted + duplicates) if (inserted + duplicates) > 0 else 0
            self.metrics.gauge("duplicate_rate", duplicate_rate)
    
    def record_batch_ingestion(
        self,
        total_symbols: int,
        success_count: int,
        failed_count: int,
        total_candles: int,
        duration: float
    ):
        """Record batch ingestion operation.
        
        Args:
            total_symbols: Total symbols processed
            success_count: Successful symbols
            failed_count: Failed symbols
            total_candles: Total candles ingested
            duration: Total duration
        """
        success_rate = success_count / total_symbols if total_symbols > 0 else 0
        throughput = total_candles / duration if duration > 0 else 0
        
        self.metrics.increment("batch_ingestion_attempts")
        self.metrics.gauge("batch_success_rate", success_rate)
        self.metrics.gauge("batch_throughput", throughput)
        self.metrics.histogram("batch_duration", duration)
    
    def record_validation(self, valid: bool, issues_count: int):
        """Record data validation.
        
        Args:
            valid: Whether data is valid
            issues_count: Number of validation issues
        """
        if valid:
            self.metrics.increment("validation_passed")
        else:
            self.metrics.increment("validation_failed")
            self.metrics.increment("validation_issues", issues_count)
    
    def record_stale_data(self, symbol: str, age_minutes: float):
        """Record stale data detection.
        
        Args:
            symbol: Stock symbol
            age_minutes: Data age in minutes
        """
        self.metrics.increment("stale_data_detected")
        self.metrics.gauge("stale_data_age", age_minutes)
    
    def get_health_metrics(self) -> Dict[str, Any]:
        """Get health metrics summary.
        
        Returns:
            Dictionary with health metrics
        """
        return {
            'fetch_attempts': self.metrics.get_counter("fetch_attempts_total"),
            'fetch_success': self.metrics.get_counter("fetch_success_total"),
            'fetch_errors': self.metrics.get_counter("fetch_error_total"),
            'candles_ingested': self.metrics.get_counter("candles_ingested_total"),
            'duplicates_detected': self.metrics.get_counter("duplicates_detected_total"),
            'validation_passed': self.metrics.get_counter("validation_passed_total"),
            'validation_failed': self.metrics.get_counter("validation_failed_total"),
        }
