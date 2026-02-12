#!/usr/bin/env python3
"""Create SQLite database with all tables."""

from sqlalchemy import create_engine
from models import Base

engine = create_engine("sqlite:///./stock_predictions.db")
Base.metadata.create_all(engine)
print("[OK] SQLite database created successfully!")
print("Database file: stock_predictions.db")
