#!/usr/bin/env python3
"""Create all database tables from models."""

from sqlalchemy import create_engine
from common.config import config
from models import Base

def create_tables():
    """Create all tables in the database."""
    engine = create_engine(config.DATABASE_URL)
    Base.metadata.create_all(engine)
    print("✅ All tables created successfully!")
    print("\nTables created:")
    for table in Base.metadata.tables:
        print(f"  - {table}")

if __name__ == '__main__':
    create_tables()
