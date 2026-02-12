from common.logging import get_logger
from common.metrics import MetricsCollector

logger = get_logger(__name__)

class ServiceOrchestrator:
    def __init__(self):
        self.services = {}
        self.metrics = MetricsCollector("orchestrator")
    
    def register_service(self, name: str, service) -> None:
        self.services[name] = service
        logger.info("Service registered", extra={"service": name})
    
    def get_service(self, name: str):
        return self.services.get(name)
    
    def health_check(self) -> dict:
        health = {}
        for name, service in self.services.items():
            try:
                health[name] = service.health_check()
            except Exception as e:
                logger.error(f"Health check failed for {name}", extra={"error": str(e)})
                health[name] = False
        return health
    
    def get_all_metrics(self) -> dict:
        metrics = {}
        for name, service in self.services.items():
            try:
                metrics[name] = service.get_metrics()
            except Exception as e:
                logger.error(f"Failed to get metrics for {name}", extra={"error": str(e)})
        return metrics

orchestrator = ServiceOrchestrator()
