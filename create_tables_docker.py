#!/usr/bin/env python3
"""Create all database tables from models - runs inside Docker."""

from sqlalchemy import create_engine
from models import Base

def create_tables():
    """Create all tables in the database."""
    # Use localhost since we're inside the container
    engine = create_engine("postgresql://postgres@localhost:5432/stock_predictions")
    Base.metadata.create_all(engine)
    print("✅ All tables created successfully!")
    print("\nTables created:")
    for table in Base.metadata.tables:
        print(f"  - {table}")

if __name__ == '__main__':
    create_tables()
