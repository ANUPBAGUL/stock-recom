CREATE TABLE prices_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open FLOAT NOT NULL,
    high FLOAT NOT NULL,
    low FLOAT NOT NULL,
    close FLOAT NOT NULL,
    volume BIGINT NOT NULL,
    source VARCHAR(50) NOT NULL,
    idempotency_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMP
);

CREATE TABLE filtered_moves (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open FLOAT NOT NULL,
    high FLOAT NOT NULL,
    low FLOAT NOT NULL,
    close FLOAT NOT NULL,
    volume BIGINT NOT NULL,
    pct_change FLOAT NOT NULL,
    volume_ratio FLOAT NOT NULL,
    trend VARCHAR(20),
    trend_strength FLOAT,
    is_outlier BOOLEAN,
    confidence FLOAT NOT NULL,
    volume_confirmed BOOLEAN,
    trend_confirmed BOOLEAN,
    created_at TIMESTAMP
);

CREATE TABLE signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    strength FLOAT NOT NULL,
    reason VARCHAR(500),
    signal_metadata JSON,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE market_regime (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    regime VARCHAR(20) NOT NULL,
    trend_strength FLOAT NOT NULL,
    trend_direction FLOAT NOT NULL,
    volatility FLOAT NOT NULL,
    volatility_percentile FLOAT NOT NULL,
    support_level FLOAT NOT NULL,
    resistance_level FLOAT NOT NULL,
    confidence FLOAT NOT NULL,
    sma_short FLOAT NOT NULL,
    sma_long FLOAT NOT NULL,
    atr FLOAT NOT NULL,
    adx FLOAT NOT NULL,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    action VARCHAR(10) NOT NULL,
    confidence FLOAT NOT NULL,
    breakout_signal FLOAT,
    momentum_signal FLOAT,
    volume_signal FLOAT,
    regime VARCHAR(20),
    regime_multiplier FLOAT,
    reason VARCHAR(500),
    signal_breakdown JSON,
    predicted_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE signal_performance (
    id SERIAL PRIMARY KEY,
    signal_id INTEGER NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    predicted_direction VARCHAR(10) NOT NULL,
    predicted_price FLOAT NOT NULL,
    actual_price FLOAT,
    outcome VARCHAR(20),
    profit_loss FLOAT,
    win BOOLEAN,
    created_at TIMESTAMP
);

CREATE TABLE signal_weights (
    id SERIAL PRIMARY KEY,
    version INTEGER NOT NULL,
    breakout_weight FLOAT NOT NULL,
    momentum_weight FLOAT NOT NULL,
    volume_weight FLOAT NOT NULL,
    performance_metrics JSON,
    created_at TIMESTAMP
);

CREATE TABLE news_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    title VARCHAR(500) NOT NULL,
    description VARCHAR(2000),
    url VARCHAR(500),
    published_at TIMESTAMP NOT NULL,
    source VARCHAR(100),
    sentiment FLOAT,
    idempotency_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMP
);

CREATE TABLE news_sentiment (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    period_start TIMESTAMP NOT NULL,
    period_end TIMESTAMP NOT NULL,
    total_articles INTEGER NOT NULL,
    positive_count INTEGER NOT NULL,
    negative_count INTEGER NOT NULL,
    neutral_count INTEGER NOT NULL,
    avg_sentiment FLOAT NOT NULL,
    sentiment_trend VARCHAR(20) NOT NULL,
    avg_impact FLOAT NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE news_signal (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    strength FLOAT NOT NULL,
    news_count INTEGER NOT NULL,
    avg_sentiment FLOAT NOT NULL,
    positive_count INTEGER,
    negative_count INTEGER,
    neutral_count INTEGER,
    avg_impact FLOAT,
    sentiment_trend VARCHAR(20),
    reason VARCHAR(500),
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP
);

CREATE TABLE failed_jobs (
    id SERIAL PRIMARY KEY,
    job_type VARCHAR(50) NOT NULL,
    symbol VARCHAR(10),
    source VARCHAR(50),
    error_message VARCHAR(1000),
    failed_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP
);
