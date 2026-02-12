#!/usr/bin/env python3
"""Check symbols in database."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import NewsRaw
from common.config import config

engine = create_engine(config.DATABASE_URL)
Session = sessionmaker(bind=engine)
db = Session()

# Get unique symbols
symbols = db.query(NewsRaw.symbol).distinct().all()
print("Symbols in database:")
for s in symbols:
    count = db.query(NewsRaw).filter(NewsRaw.symbol == s[0]).count()
    print(f"  {s[0]}: {count} articles")

db.close()
