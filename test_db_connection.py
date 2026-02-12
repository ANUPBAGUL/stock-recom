#!/usr/bin/env python3
"""Test database connectivity."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import NewsSignal
from common.config import config

try:
    print(f"Connecting to: {config.DATABASE_URL}")
    engine = create_engine(config.DATABASE_URL)
    Session = sessionmaker(bind=engine)
    db = Session()
    
    # Test query
    count = db.query(NewsSignal).count()
    print(f"[OK] Connection successful! NewsSignal count: {count}")
    
    db.close()
except Exception as e:
    print(f"[ERROR] Connection failed: {e}")
    import traceback
    traceback.print_exc()
