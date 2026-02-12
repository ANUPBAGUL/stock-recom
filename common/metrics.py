from prometheus_client import Counter, Histogram, Gauge
from typing import Dict
from datetime import datetime
import time

class MetricsCollector:
    """Prometheus metrics collection for services."""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.start_time = time.time()
        
        # Counters
        self.requests_total = Counter(
            f"{service_name}_requests_total",
            "Total requests",
            ["status"]
        )
        self.errors_total = Counter(
            f"{service_name}_errors_total",
            "Total errors",
            ["error_type"]
        )
        self.data_processed_total = Counter(
            f"{service_name}_data_processed_total",
            "Total data items processed"
        )
        self.data_errors_total = Counter(
            f"{service_name}_data_errors_total",
            "Total data processing errors"
        )
        
        # Histograms
        self.request_duration_seconds = Histogram(
            f"{service_name}_request_duration_seconds",
            "Request duration in seconds",
            buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0)
        )
        
        # Gauges
        self.active_requests = Gauge(
            f"{service_name}_active_requests",
            "Active requests"
        )
        self.health_status = Gauge(
            f"{service_name}_health_status",
            "Health status (1=healthy, 0=unhealthy)"
        )
        self.last_execution_timestamp = Gauge(
            f"{service_name}_last_execution_timestamp",
            "Timestamp of last execution"
        )
    
    def record_request(self, status: str, duration_seconds: float) -> None:
        """Record a request with status and duration."""
        self.requests_total.labels(status=status).inc()
        self.request_duration_seconds.observe(duration_seconds)
    
    def record_error(self, error_type: str) -> None:
        """Record an error."""
        self.errors_total.labels(error_type=error_type).inc()
    
    def record_data_processed(self, count: int) -> None:
        """Record data items processed."""
        self.data_processed_total.inc(count)
    
    def record_data_error(self) -> None:
        """Record a data processing error."""
        self.data_errors_total.inc()
    
    def set_active_requests(self, count: int) -> None:
        """Set active request count."""
        self.active_requests.set(count)
    
    def set_health(self, healthy: bool) -> None:
        """Set health status."""
        self.health_status.set(1 if healthy else 0)
    
    def set_last_execution(self) -> None:
        """Set last execution timestamp."""
        self.last_execution_timestamp.set(datetime.now().timestamp())
    
    def increment(self, metric_name: str, value: int = 1) -> None:
        """Increment a custom counter (for backward compatibility)."""
        if metric_name == "filter_requests":
            self.requests_total.labels(status="pending").inc(value)
        elif metric_name == "filter_success":
            self.requests_total.labels(status="success").inc(value)
        elif metric_name == "filter_errors":
            self.errors_total.labels(error_type="filter").inc(value)
    
    def get_all(self) -> Dict:
        """Get all metrics as dictionary."""
        uptime_seconds = time.time() - self.start_time
        return {
            "service": self.service_name,
            "uptime_seconds": uptime_seconds,
            "health_status": "healthy",
            "timestamp": datetime.now().isoformat()
        }
