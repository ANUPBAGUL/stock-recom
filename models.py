from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, BigInteger, JSON, func, Index
from datetime import datetime

Base = declarative_base()

class PriceRaw(Base):
    __tablename__ = "prices_raw"
    __table_args__ = (
        Index('idx_symbol_timestamp', 'symbol', 'timestamp'),
        Index('idx_symbol', 'symbol'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False)
    source = Column(String(50), nullable=False)
    idempotency_key = Column(String(255), unique=True)
    created_at = Column(DateTime, default=func.now())

class FilteredMove(Base):
    __tablename__ = "filtered_moves"
    __table_args__ = (
        Index('idx_symbol_filtered', 'symbol'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False)
    pct_change = Column(Float, nullable=False)
    volume_ratio = Column(Float, nullable=False)
    trend = Column(String(20))
    trend_strength = Column(Float)
    is_outlier = Column(Boolean, default=False)
    confidence = Column(Float, nullable=False)
    volume_confirmed = Column(Boolean, default=False)
    trend_confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())

class Signal(Base):
    __tablename__ = "signals"
    __table_args__ = (
        Index('idx_symbol_signal', 'symbol'),
        Index('idx_detected_at', 'detected_at'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    signal_type = Column(String(50), nullable=False)
    direction = Column(String(10), nullable=False)
    strength = Column(Float, nullable=False)
    reason = Column(String(500))
    signal_metadata = Column(JSON)
    detected_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())

class MarketRegime(Base):
    __tablename__ = "market_regime"
    __table_args__ = (
        Index('idx_symbol_regime', 'symbol'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    regime = Column(String(20), nullable=False)
    trend_strength = Column(Float, nullable=False)
    trend_direction = Column(Float, nullable=False)
    volatility = Column(Float, nullable=False)
    volatility_percentile = Column(Float, nullable=False)
    support_level = Column(Float, nullable=False)
    resistance_level = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    sma_short = Column(Float, nullable=False)
    sma_long = Column(Float, nullable=False)
    atr = Column(Float, nullable=False)
    adx = Column(Float, nullable=False)
    detected_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())

class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (
        Index('idx_symbol_pred', 'symbol'),
        Index('idx_predicted_at', 'predicted_at'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    action = Column(String(10), nullable=False)
    confidence = Column(Float, nullable=False)
    breakout_signal = Column(Float)
    momentum_signal = Column(Float)
    volume_signal = Column(Float)
    regime = Column(String(20))
    regime_multiplier = Column(Float)
    reason = Column(String(500))
    signal_breakdown = Column(JSON)
    predicted_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())

class SignalPerformance(Base):
    __tablename__ = "signal_performance"
    __table_args__ = (
        Index('idx_symbol_perf', 'symbol'),
    )
    
    id = Column(Integer, primary_key=True)
    signal_id = Column(Integer, nullable=False)
    symbol = Column(String(10), nullable=False)
    signal_type = Column(String(50), nullable=False)
    predicted_direction = Column(String(10), nullable=False)
    predicted_price = Column(Float, nullable=False)
    actual_price = Column(Float)
    outcome = Column(String(20))
    profit_loss = Column(Float)
    win = Column(Boolean)
    created_at = Column(DateTime, default=func.now())

class SignalWeights(Base):
    __tablename__ = "signal_weights"
    
    id = Column(Integer, primary_key=True)
    version = Column(Integer, nullable=False)
    breakout_weight = Column(Float, nullable=False)
    momentum_weight = Column(Float, nullable=False)
    volume_weight = Column(Float, nullable=False)
    performance_metrics = Column(JSON)
    created_at = Column(DateTime, default=func.now())

class NewsRaw(Base):
    __tablename__ = "news_raw"
    __table_args__ = (
        Index('idx_symbol_news', 'symbol'),
        Index('idx_published_at', 'published_at'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    company_name = Column(String(100))
    title = Column(String(500), nullable=False)
    description = Column(String(2000))
    url = Column(String(500))
    published_at = Column(DateTime, nullable=False)
    source = Column(String(100))
    sentiment = Column(Float)
    idempotency_key = Column(String(255), unique=True)
    created_at = Column(DateTime, default=func.now())

class NewsSentiment(Base):
    __tablename__ = "news_sentiment"
    __table_args__ = (
        Index('idx_symbol_sentiment', 'symbol'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    total_articles = Column(Integer, nullable=False)
    positive_count = Column(Integer, nullable=False)
    negative_count = Column(Integer, nullable=False)
    neutral_count = Column(Integer, nullable=False)
    avg_sentiment = Column(Float, nullable=False)
    sentiment_trend = Column(String(20), nullable=False)
    avg_impact = Column(Float, nullable=False)
    created_at = Column(DateTime, default=func.now())

class NewsSignal(Base):
    __tablename__ = "news_signal"
    __table_args__ = (
        Index('idx_symbol_news_signal', 'symbol'),
        Index('idx_detected_at_signal', 'detected_at'),
    )
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(10), nullable=False)
    direction = Column(String(10), nullable=False)
    strength = Column(Float, nullable=False)
    news_count = Column(Integer, nullable=False)
    avg_sentiment = Column(Float, nullable=False)
    positive_count = Column(Integer)
    negative_count = Column(Integer)
    neutral_count = Column(Integer)
    avg_impact = Column(Float)
    sentiment_trend = Column(String(20))
    reason = Column(String(500))
    detected_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())

class FailedJob(Base):
    __tablename__ = "failed_jobs"
    __table_args__ = (
        Index('idx_job_type', 'job_type'),
    )
    
    id = Column(Integer, primary_key=True)
    job_type = Column(String(50), nullable=False)
    symbol = Column(String(10))
    source = Column(String(50))
    error_message = Column(String(1000))
    failed_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=func.now())
