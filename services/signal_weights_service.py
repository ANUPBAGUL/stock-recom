"""Signal weights service."""

from services.base_service import BaseService
from services.learning_engine_repository import WeightRepository


class SignalWeightsService(BaseService):
    """Manages signal weights."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = WeightRepository(db)
    
    def get_current_weights(self):
        """Get current signal weights."""
        try:
            return self.repo.get_current_weights()
        except Exception as e:
            self.logger.error(f"Failed to get weights: {e}")
            return None
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            weights = self.repo.get_current_weights()
            return weights is not None
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {'status': 'operational'}
