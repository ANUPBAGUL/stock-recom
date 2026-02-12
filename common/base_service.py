from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from common.logging import get_logger
from common.metrics import MetricsCollector

class BaseService(ABC):
    def __init__(self, config: dict, db: Session):
        self.config = config
        self.db = db
        self.logger = get_logger(self.__class__.__name__)
        self.metrics = MetricsCollector(self.__class__.__name__)
    
    @abstractmethod
    def health_check(self) -> bool:
        pass
    
    def get_metrics(self) -> dict:
        return self.metrics.get_all()
