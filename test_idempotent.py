#!/usr/bin/env python3
"""Test idempotent database creation."""

from sqlalchemy import create_engine
from models import Base
from common.config import config

engine = create_engine(config.DATABASE_URL)

print("Test 1: Create tables (first time)")
Base.metadata.create_all(engine)
print("  Tables created")

print("\nTest 2: Create tables again (idempotent)")
Base.metadata.create_all(engine)
print("  No errors - idempotent works!")

print("\nTest 3: Verify tables exist")
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"  Tables: {len(tables)}")
for table in sorted(tables):
    print(f"    - {table}")

print("\nConclusion: Safe to call create_all() multiple times")
