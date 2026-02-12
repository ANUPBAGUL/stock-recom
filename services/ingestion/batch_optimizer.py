"""Batch insert optimizer for efficient database operations."""

from sqlalchemy.orm import Session
from common.logging import get_logger


class BatchInsertOptimizer:
    """Optimizes batch inserts to database."""
    
    def __init__(self, batch_size: int = 1000):
        self.batch_size = batch_size
        self.logger = get_logger(__name__)
    
    def insert_batch(
        self,
        db: Session,
        items: list,
        insert_fn
    ) -> int:
        """
        Insert items in batches.
        
        Args:
            db: Database session
            items: List of items to insert
            insert_fn: Function to insert batch
        
        Returns:
            Total items inserted
        """
        total_inserted = 0
        
        for i in range(0, len(items), self.batch_size):
            batch = items[i:i + self.batch_size]
            try:
                inserted = insert_fn(db, batch)
                total_inserted += inserted
                
                self.logger.debug(f"Batch inserted", extra={
                    "batch_size": len(batch),
                    "total_inserted": total_inserted
                })
            except Exception as e:
                self.logger.error("Batch insert failed", extra={"error": str(e)})
                raise
        
        return total_inserted
