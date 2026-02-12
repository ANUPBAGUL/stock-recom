-- Prices raw table (owned by ingestion service)
CREATE TABLE IF NOT EXISTS prices_raw (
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT valid_ohlc CHECK (high >= low AND close >= low AND close <= high)
);

CREATE INDEX idx_prices_raw_symbol_timestamp ON prices_raw(symbol, timestamp DESC);
CREATE INDEX idx_prices_raw_idempotency ON prices_raw(idempotency_key);

-- Filtered moves table (owned by noise filter service)
CREATE TABLE IF NOT EXISTS filtered_moves (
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
    is_outlier BOOLEAN DEFAULT FALSE,
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    volume_confirmed BOOLEAN DEFAULT FALSE,
    trend_confirmed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_filtered_moves_symbol_timestamp ON filtered_moves(symbol, timestamp DESC);

-- Signals table (owned by signal services)
CREATE TABLE IF NOT EXISTS signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    strength FLOAT NOT NULL CHECK (strength >= 0 AND strength <= 1),
    reason TEXT,
    metadata JSONB,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_signals_symbol_type_timestamp ON signals(symbol, signal_type, detected_at DESC);

-- Market regime table (owned by market regime service)
CREATE TABLE IF NOT EXISTS market_regime (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    regime VARCHAR(20) NOT NULL,
    trend_strength FLOAT NOT NULL CHECK (trend_strength >= 0 AND trend_strength <= 1),
    trend_direction FLOAT NOT NULL CHECK (trend_direction >= -1 AND trend_direction <= 1),
    volatility FLOAT NOT NULL,
    volatility_percentile FLOAT NOT NULL CHECK (volatility_percentile >= 0 AND volatility_percentile <= 100),
    support_level FLOAT NOT NULL,
    resistance_level FLOAT NOT NULL,
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    sma_short FLOAT NOT NULL,
    sma_long FLOAT NOT NULL,
    atr FLOAT NOT NULL,
    adx FLOAT NOT NULL,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_market_regime_symbol_timestamp ON market_regime(symbol, detected_at DESC);

-- Predictions table (owned by confidence engine)
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    action VARCHAR(10) NOT NULL,
    confidence FLOAT NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    breakout_signal FLOAT,
    momentum_signal FLOAT,
    volume_signal FLOAT,
    regime VARCHAR(20),
    regime_multiplier FLOAT,
    reason TEXT,
    signal_breakdown JSONB,
    predicted_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_predictions_symbol_timestamp ON predictions(symbol, predicted_at DESC);

-- Signal performance table (owned by performance tracking service)
CREATE TABLE IF NOT EXISTS signal_performance (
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_signal_performance_symbol_type ON signal_performance(symbol, signal_type);

-- Signal weights table (owned by learning engine)
CREATE TABLE IF NOT EXISTS signal_weights (
    id SERIAL PRIMARY KEY,
    version INTEGER NOT NULL,
    breakout_weight FLOAT NOT NULL CHECK (breakout_weight >= 0.1 AND breakout_weight <= 0.9),
    momentum_weight FLOAT NOT NULL CHECK (momentum_weight >= 0.1 AND momentum_weight <= 0.9),
    volume_weight FLOAT NOT NULL CHECK (volume_weight >= 0.1 AND volume_weight <= 0.9),
    performance_metrics JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT weights_sum CHECK (breakout_weight + momentum_weight + volume_weight = 1.0)
);

CREATE INDEX idx_signal_weights_version ON signal_weights(version DESC);

-- News raw table (owned by ingestion service)
CREATE TABLE IF NOT EXISTS news_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    url VARCHAR(500),
    published_at TIMESTAMP NOT NULL,
    source VARCHAR(100),
    sentiment FLOAT CHECK (sentiment >= -1 AND sentiment <= 1),
    idempotency_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_news_raw_symbol_timestamp ON news_raw(symbol, published_at DESC);

-- Failed jobs table (owned by ingestion service)
CREATE TABLE IF NOT EXISTS failed_jobs (
    id SERIAL PRIMARY KEY,
    job_type VARCHAR(50) NOT NULL,
    symbol VARCHAR(10),
    source VARCHAR(50),
    error_message TEXT,
    failed_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_failed_jobs_timestamp ON failed_jobs(failed_at DESC);
