"""Base repository class with transaction support."""

from contextlib import contextmanager
from sqlalchemy.orm import Session
from common.logging import get_logger


class BaseRepository:
    """Base repository with transaction management."""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = get_logger(self.__class__.__name__)
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        try:
            yield self.db
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            self.logger.error("Transaction failed", extra={"error": str(e)})
            raise
    
    def health_check(self) -> bool:
        """Check if database is accessible."""
        try:
            self.db.execute("SELECT 1")
            return True
        except Exception:
            return False
