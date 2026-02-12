#!/usr/bin/env python3
"""Generate SQL DDL from SQLAlchemy models."""

from sqlalchemy import create_engine
from sqlalchemy.schema import CreateTable
from models import Base

# Create a dummy engine just for DDL generation
engine = create_engine("postgresql://", strategy='mock', executor=lambda sql, *_: None)

for table in Base.metadata.sorted_tables:
    create_sql = CreateTable(table).compile(engine)
    print(str(create_sql) + ";")
    print()
