-- Stock Prediction System Database Schema
-- PostgreSQL 15+

-- ============================================================================
-- CORE DATA TABLES
-- ============================================================================

-- Raw price data from APIs
CREATE TABLE prices_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open DECIMAL(10, 2) NOT NULL,
    high DECIMAL(10, 2) NOT NULL,
    low DECIMAL(10, 2) NOT NULL,
    close DECIMAL(10, 2) NOT NULL,
    volume BIGINT NOT NULL,
    source VARCHAR(50) NOT NULL,
    idempotency_key VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_timestamp (symbol, timestamp),
    INDEX idx_idempotency_key (idempotency_key)
);

-- Cleaned price moves (after noise filtering)
CREATE TABLE filtered_moves (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    open DECIMAL(10, 2) NOT NULL,
    high DECIMAL(10, 2) NOT NULL,
    low DECIMAL(10, 2) NOT NULL,
    close DECIMAL(10, 2) NOT NULL,
    volume BIGINT NOT NULL,
    pct_change DECIMAL(5, 2) NOT NULL,
    volume_ratio DECIMAL(5, 2) NOT NULL,
    trend VARCHAR(20) NOT NULL,
    trend_strength DECIMAL(3, 2) NOT NULL,
    is_outlier BOOLEAN NOT NULL,
    confidence DECIMAL(3, 2) NOT NULL,
    volume_confirmed BOOLEAN NOT NULL,
    trend_confirmed BOOLEAN NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_timestamp (symbol, timestamp),
    INDEX idx_confidence (confidence)
);

-- Generated signals (all types: breakout, momentum, volume, news)
CREATE TABLE signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    direction VARCHAR(10) NOT NULL,
    strength DECIMAL(3, 2) NOT NULL,
    reason TEXT NOT NULL,
    metadata JSONB,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_type (symbol, signal_type),
    INDEX idx_detected_at (detected_at)
);

-- Market regime classification
CREATE TABLE market_regime (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    regime VARCHAR(20) NOT NULL,
    trend_strength DECIMAL(3, 2) NOT NULL,
    trend_direction DECIMAL(3, 2) NOT NULL,
    volatility DECIMAL(5, 2) NOT NULL,
    volatility_percentile DECIMAL(5, 2) NOT NULL,
    support_level DECIMAL(10, 2) NOT NULL,
    resistance_level DECIMAL(10, 2) NOT NULL,
    confidence DECIMAL(3, 2) NOT NULL,
    sma_short DECIMAL(10, 2) NOT NULL,
    sma_long DECIMAL(10, 2) NOT NULL,
    atr DECIMAL(5, 2) NOT NULL,
    adx DECIMAL(5, 2) NOT NULL,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, detected_at)
);

-- Final predictions (BUY/SELL/HOLD)
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    action VARCHAR(10) NOT NULL,
    confidence DECIMAL(3, 2) NOT NULL,
    breakout_signal DECIMAL(3, 2),
    momentum_signal DECIMAL(3, 2),
    volume_signal DECIMAL(3, 2),
    regime VARCHAR(20),
    regime_multiplier DECIMAL(3, 2),
    reason TEXT NOT NULL,
    signal_breakdown JSONB,
    predicted_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, predicted_at),
    INDEX idx_action (action)
);

-- Signal performance metrics
CREATE TABLE signal_performance (
    id SERIAL PRIMARY KEY,
    signal_type VARCHAR(50) NOT NULL,
    total_trades INT NOT NULL,
    winning_trades INT NOT NULL,
    losing_trades INT NOT NULL,
    win_rate DECIMAL(5, 4) NOT NULL,
    profit_factor DECIMAL(5, 2) NOT NULL,
    avg_win DECIMAL(5, 2) NOT NULL,
    avg_loss DECIMAL(5, 2) NOT NULL,
    sharpe_ratio DECIMAL(5, 2) NOT NULL,
    max_drawdown DECIMAL(5, 2) NOT NULL,
    calculated_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_signal_type_date (signal_type, calculated_at)
);

-- Signal weights (learnable parameters)
CREATE TABLE signal_weights (
    id SERIAL PRIMARY KEY,
    signal_type VARCHAR(50) NOT NULL,
    weight DECIMAL(3, 2) NOT NULL,
    version INT NOT NULL,
    change_reason VARCHAR(100),
    performance_trigger VARCHAR(50),
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_signal_version (signal_type, version),
    INDEX idx_timestamp (timestamp)
);

-- Raw news data
CREATE TABLE news_raw (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    url VARCHAR(500) NOT NULL,
    published_at TIMESTAMP NOT NULL,
    source VARCHAR(100) NOT NULL,
    sentiment DECIMAL(3, 2),
    idempotency_key VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, published_at),
    INDEX idx_idempotency_key (idempotency_key)
);

-- Failed ingestion jobs
CREATE TABLE failed_jobs (
    id SERIAL PRIMARY KEY,
    job_type VARCHAR(50) NOT NULL,
    symbol VARCHAR(10),
    source VARCHAR(50),
    error_message TEXT NOT NULL,
    failed_at TIMESTAMP NOT NULL,
    retry_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_job_type_date (job_type, failed_at)
);

-- ============================================================================
-- EXPLAINABILITY TABLES
-- ============================================================================

-- Immutable audit trail of all decisions
CREATE TABLE explainability_audit_trail (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(50) UNIQUE NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    decision VARCHAR(10) NOT NULL,
    confidence DECIMAL(3, 2) NOT NULL,
    signals_json JSONB NOT NULL,
    weights_json JSONB NOT NULL,
    risk_validation_json JSONB NOT NULL,
    market_context_json JSONB NOT NULL,
    outcome VARCHAR(10),
    outcome_timestamp TIMESTAMP,
    actual_return DECIMAL(5, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_timestamp (symbol, timestamp),
    INDEX idx_prediction_id (prediction_id)
);

-- Weight history for trend analysis
CREATE TABLE explainability_weight_history (
    id SERIAL PRIMARY KEY,
    signal_type VARCHAR(50) NOT NULL,
    weight DECIMAL(3, 2) NOT NULL,
    version INT NOT NULL,
    change_reason VARCHAR(100),
    performance_trigger VARCHAR(50),
    timestamp TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_signal_timestamp (signal_type, timestamp)
);

-- Signal explanations cache
CREATE TABLE explainability_signal_cache (
    id SERIAL PRIMARY KEY,
    prediction_id VARCHAR(50) UNIQUE NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    raw_strength DECIMAL(3, 2) NOT NULL,
    weight DECIMAL(3, 2) NOT NULL,
    weighted_contribution DECIMAL(3, 2) NOT NULL,
    reasoning TEXT NOT NULL,
    indicators_json JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_prediction_id (prediction_id)
);

-- ============================================================================
-- BACKTESTING TABLES
-- ============================================================================

-- Backtest run configurations and results
CREATE TABLE backtest_runs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    weights_json JSONB NOT NULL,
    total_return DECIMAL(5, 2) NOT NULL,
    annual_return DECIMAL(5, 2) NOT NULL,
    win_rate DECIMAL(5, 4) NOT NULL,
    profit_factor DECIMAL(5, 2) NOT NULL,
    sharpe_ratio DECIMAL(5, 2) NOT NULL,
    max_drawdown DECIMAL(5, 2) NOT NULL,
    total_trades INT NOT NULL,
    is_valid BOOLEAN NOT NULL,
    quality_score DECIMAL(3, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol_date (symbol, start_date)
);

-- Individual trades from backtest
CREATE TABLE backtest_trades (
    id SERIAL PRIMARY KEY,
    backtest_run_id INT NOT NULL,
    entry_date DATE NOT NULL,
    exit_date DATE NOT NULL,
    entry_price DECIMAL(10, 2) NOT NULL,
    exit_price DECIMAL(10, 2) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    decision VARCHAR(10) NOT NULL,
    return_pct DECIMAL(5, 2) NOT NULL,
    position_size DECIMAL(5, 2) NOT NULL,
    stop_loss DECIMAL(10, 2) NOT NULL,
    take_profit DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (backtest_run_id) REFERENCES backtest_runs(id),
    INDEX idx_backtest_run (backtest_run_id)
);

-- Equity curve data from backtest
CREATE TABLE backtest_equity_curve (
    id SERIAL PRIMARY KEY,
    backtest_run_id INT NOT NULL,
    date DATE NOT NULL,
    equity DECIMAL(12, 2) NOT NULL,
    drawdown DECIMAL(5, 2) NOT NULL,
    FOREIGN KEY (backtest_run_id) REFERENCES backtest_runs(id),
    INDEX idx_backtest_date (backtest_run_id, date)
);

-- ============================================================================
-- ANALYTICS TABLES
-- ============================================================================

-- AI analyzer reports
CREATE TABLE analyzer_reports (
    id SERIAL PRIMARY KEY,
    report_date DATE NOT NULL,
    summary TEXT NOT NULL,
    trends_json JSONB NOT NULL,
    anomalies_json JSONB NOT NULL,
    recommendations_json JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_report_date (report_date)
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Composite indexes for common queries
CREATE INDEX idx_prices_raw_symbol_timestamp ON prices_raw(symbol, timestamp DESC);
CREATE INDEX idx_filtered_moves_symbol_timestamp ON filtered_moves(symbol, timestamp DESC);
CREATE INDEX idx_signals_symbol_type_date ON signals(symbol, signal_type, detected_at DESC);
CREATE INDEX idx_predictions_symbol_date ON predictions(symbol, predicted_at DESC);
CREATE INDEX idx_market_regime_symbol_date ON market_regime(symbol, detected_at DESC);

-- ============================================================================
-- CONSTRAINTS
-- ============================================================================

-- Ensure valid confidence scores
ALTER TABLE filtered_moves ADD CONSTRAINT check_confidence_range CHECK (confidence >= 0 AND confidence <= 1);
ALTER TABLE signals ADD CONSTRAINT check_strength_range CHECK (strength >= 0 AND strength <= 1);
ALTER TABLE predictions ADD CONSTRAINT check_prediction_confidence CHECK (confidence >= 0 AND confidence <= 1);
ALTER TABLE signal_weights ADD CONSTRAINT check_weight_range CHECK (weight >= 0.1 AND weight <= 0.9);

-- Ensure valid actions
ALTER TABLE predictions ADD CONSTRAINT check_action CHECK (action IN ('BUY', 'SELL', 'HOLD'));
ALTER TABLE signals ADD CONSTRAINT check_direction CHECK (direction IN ('BUY', 'SELL'));

-- Ensure valid regimes
ALTER TABLE market_regime ADD CONSTRAINT check_regime CHECK (regime IN ('bullish', 'bearish', 'sideways'));

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Latest signals per symbol
CREATE VIEW latest_signals AS
SELECT DISTINCT ON (symbol, signal_type)
    symbol,
    signal_type,
    direction,
    strength,
    detected_at
FROM signals
ORDER BY symbol, signal_type, detected_at DESC;

-- Latest predictions per symbol
CREATE VIEW latest_predictions AS
SELECT DISTINCT ON (symbol)
    symbol,
    action,
    confidence,
    predicted_at
FROM predictions
ORDER BY symbol, predicted_at DESC;

-- Latest market regime per symbol
CREATE VIEW latest_market_regime AS
SELECT DISTINCT ON (symbol)
    symbol,
    regime,
    trend_strength,
    volatility,
    detected_at
FROM market_regime
ORDER BY symbol, detected_at DESC;

-- ============================================================================
-- GRANTS (for stock_user)
-- ============================================================================

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO stock_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO stock_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO stock_user;
