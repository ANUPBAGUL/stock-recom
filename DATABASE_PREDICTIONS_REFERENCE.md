# Database Predictions - Complete Reference

## Database Overview

The stock prediction system uses **PostgreSQL** to store all predictions and related data.

### Connection Details
```
Type: PostgreSQL
Host: localhost
Port: 5432
Database: stock_predictions
User: user
Password: password
```

---

## Predictions Table Schema

### Table: `predictions`

```sql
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Column Descriptions

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `id` | INTEGER | Unique prediction ID | 1, 2, 3... |
| `symbol` | VARCHAR(10) | Stock symbol | RELIANCE, TCS, INFY |
| `action` | VARCHAR(10) | Prediction action | BUY, SELL, HOLD |
| `confidence` | FLOAT | Confidence level 0-1 | 0.78, 0.65, 0.45 |
| `breakout_signal` | FLOAT | Breakout strength 0-1 | 0.85, 0.72, 0.50 |
| `momentum_signal` | FLOAT | Momentum strength 0-1 | 0.72, 0.68, 0.55 |
| `volume_signal` | FLOAT | Volume strength 0-1 | 0.68, 0.60, 0.45 |
| `regime` | VARCHAR(20) | Market regime | UPTREND, DOWNTREND, SIDEWAYS |
| `regime_multiplier` | FLOAT | Confidence multiplier | 1.2, 0.8, 1.0 |
| `reason` | VARCHAR(500) | Explanation | "Strong breakout with volume..." |
| `signal_breakdown` | JSON | Detailed signal data | {...} |
| `predicted_at` | TIMESTAMP | Prediction timestamp | 2024-01-15 14:30:00 |
| `created_at` | TIMESTAMP | Record creation time | 2024-01-15 14:30:05 |

---

## Sample Data

### Example 1: Strong Buy Signal

```sql
INSERT INTO predictions (
    symbol, action, confidence, breakout_signal, momentum_signal, volume_signal,
    regime, regime_multiplier, reason, signal_breakdown, predicted_at, created_at
) VALUES (
    'RELIANCE', 'BUY', 0.78, 0.85, 0.72, 0.68,
    'UPTREND', 1.2, 'Strong breakout with volume confirmation and positive momentum',
    '{
        "breakout": {
            "strength": 0.85,
            "touches": 3,
            "breakout_level": 2850.50,
            "support_level": 2800.00,
            "resistance_level": 2900.00
        },
        "momentum": {
            "rsi": 68,
            "macd_signal": "bullish",
            "adx": 35,
            "trend_strength": "strong"
        },
        "volume": {
            "spike_ratio": 2.3,
            "volume_confirmed": true,
            "avg_volume": 1000000,
            "current_volume": 2300000
        }
    }',
    '2024-01-15 14:30:00',
    '2024-01-15 14:30:05'
);
```

### Example 2: Weak Hold Signal

```sql
INSERT INTO predictions (
    symbol, action, confidence, breakout_signal, momentum_signal, volume_signal,
    regime, regime_multiplier, reason, signal_breakdown, predicted_at, created_at
) VALUES (
    'TCS', 'HOLD', 0.52, 0.45, 0.55, 0.50,
    'SIDEWAYS', 0.8, 'Mixed signals in sideways market - waiting for clearer direction',
    '{
        "breakout": {
            "strength": 0.45,
            "touches": 1,
            "breakout_level": null,
            "support_level": 3500.00,
            "resistance_level": 3600.00
        },
        "momentum": {
            "rsi": 50,
            "macd_signal": "neutral",
            "adx": 20,
            "trend_strength": "weak"
        },
        "volume": {
            "spike_ratio": 1.1,
            "volume_confirmed": false,
            "avg_volume": 500000,
            "current_volume": 550000
        }
    }',
    '2024-01-15 14:35:00',
    '2024-01-15 14:35:05'
);
```

### Example 3: Strong Sell Signal

```sql
INSERT INTO predictions (
    symbol, action, confidence, breakout_signal, momentum_signal, volume_signal,
    regime, regime_multiplier, reason, signal_breakdown, predicted_at, created_at
) VALUES (
    'INFY', 'SELL', 0.72, 0.68, 0.75, 0.70,
    'DOWNTREND', 1.1, 'Breakdown with negative momentum and volume confirmation',
    '{
        "breakout": {
            "strength": 0.68,
            "touches": 2,
            "breakout_level": 1450.00,
            "support_level": 1400.00,
            "resistance_level": 1500.00
        },
        "momentum": {
            "rsi": 32,
            "macd_signal": "bearish",
            "adx": 38,
            "trend_strength": "strong"
        },
        "volume": {
            "spike_ratio": 2.1,
            "volume_confirmed": true,
            "avg_volume": 800000,
            "current_volume": 1680000
        }
    }',
    '2024-01-15 14:40:00',
    '2024-01-15 14:40:05'
);
```

---

## Related Tables

### Table: `signals`
Stores individual signal records

```sql
CREATE TABLE signals (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,  -- breakout, momentum, volume
    direction VARCHAR(10) NOT NULL,     -- buy, sell, hold
    strength FLOAT NOT NULL,            -- 0-1
    reason VARCHAR(500),
    signal_metadata JSON,
    detected_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table: `market_regime`
Stores market regime analysis

```sql
CREATE TABLE market_regime (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    regime VARCHAR(20) NOT NULL,       -- UPTREND, DOWNTREND, SIDEWAYS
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table: `signal_performance`
Tracks prediction outcomes

```sql
CREATE TABLE signal_performance (
    id SERIAL PRIMARY KEY,
    signal_id INTEGER NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    signal_type VARCHAR(50) NOT NULL,
    predicted_direction VARCHAR(10) NOT NULL,
    predicted_price FLOAT NOT NULL,
    actual_price FLOAT,
    outcome VARCHAR(20),               -- win, loss, pending
    profit_loss FLOAT,
    win BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Common Queries

### Get All Predictions (Most Recent First)
```sql
SELECT 
    id, symbol, action, confidence, regime, predicted_at
FROM predictions 
ORDER BY created_at DESC 
LIMIT 20;
```

### Get Predictions for Specific Symbol
```sql
SELECT 
    id, symbol, action, confidence, breakout_signal, momentum_signal, 
    volume_signal, regime, reason, predicted_at
FROM predictions 
WHERE symbol = 'RELIANCE'
ORDER BY created_at DESC 
LIMIT 10;
```

### Get High Confidence Predictions
```sql
SELECT 
    symbol, action, confidence, regime, predicted_at
FROM predictions 
WHERE confidence > 0.65
ORDER BY created_at DESC;
```

### Get Prediction Statistics by Symbol
```sql
SELECT 
    symbol,
    COUNT(*) as total_predictions,
    AVG(confidence) as avg_confidence,
    MAX(confidence) as max_confidence,
    MIN(confidence) as min_confidence,
    SUM(CASE WHEN action = 'BUY' THEN 1 ELSE 0 END) as buy_count,
    SUM(CASE WHEN action = 'SELL' THEN 1 ELSE 0 END) as sell_count,
    SUM(CASE WHEN action = 'HOLD' THEN 1 ELSE 0 END) as hold_count
FROM predictions
GROUP BY symbol
ORDER BY total_predictions DESC;
```

### Get Predictions by Action
```sql
SELECT 
    action,
    COUNT(*) as count,
    AVG(confidence) as avg_confidence,
    MIN(confidence) as min_confidence,
    MAX(confidence) as max_confidence
FROM predictions
GROUP BY action;
```

### Get Recent Predictions with Full Details
```sql
SELECT 
    symbol,
    action,
    confidence,
    breakout_signal,
    momentum_signal,
    volume_signal,
    regime,
    regime_multiplier,
    reason,
    signal_breakdown,
    predicted_at
FROM predictions
WHERE created_at > NOW() - INTERVAL '1 day'
ORDER BY created_at DESC;
```

### Get Predictions with Signal Breakdown
```sql
SELECT 
    symbol,
    action,
    confidence,
    signal_breakdown->>'breakout' as breakout_data,
    signal_breakdown->>'momentum' as momentum_data,
    signal_breakdown->>'volume' as volume_data,
    predicted_at
FROM predictions
WHERE created_at > NOW() - INTERVAL '1 hour'
ORDER BY created_at DESC;
```

### Get Average Signals by Regime
```sql
SELECT 
    regime,
    COUNT(*) as count,
    AVG(breakout_signal) as avg_breakout,
    AVG(momentum_signal) as avg_momentum,
    AVG(volume_signal) as avg_volume,
    AVG(confidence) as avg_confidence
FROM predictions
GROUP BY regime;
```

---

## Data Types Reference

### Action Values
- `BUY` - Strong buy signal
- `SELL` - Strong sell signal
- `HOLD` - Neutral/wait signal

### Regime Values
- `UPTREND` - Market trending up
- `DOWNTREND` - Market trending down
- `SIDEWAYS` - Market moving sideways

### Signal Strength (0.0 to 1.0)
- 0.0-0.33 - Weak signal
- 0.33-0.66 - Moderate signal
- 0.66-1.0 - Strong signal

### Confidence Levels
- 0.0-0.35 - Low confidence (SELL)
- 0.35-0.65 - Medium confidence (HOLD)
- 0.65-1.0 - High confidence (BUY)

---

## Accessing the Database

### Connect via psql
```bash
psql -U user -d stock_predictions -h localhost
```

### Connect via Python
```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine('postgresql://user:password@localhost:5432/stock_predictions')
Session = sessionmaker(bind=engine)
db = Session()

# Query
from models import Prediction
predictions = db.query(Prediction).all()
```

### Connect via DBeaver
1. Download DBeaver (free)
2. Create new connection
3. Database: PostgreSQL
4. Host: localhost
5. Port: 5432
6. Database: stock_predictions
7. User: user
8. Password: password

---

## Indexes for Performance

Recommended indexes for common queries:

```sql
CREATE INDEX idx_predictions_symbol ON predictions(symbol);
CREATE INDEX idx_predictions_created_at ON predictions(created_at DESC);
CREATE INDEX idx_predictions_confidence ON predictions(confidence);
CREATE INDEX idx_predictions_action ON predictions(action);
CREATE INDEX idx_predictions_regime ON predictions(regime);
```

---

## Backup and Maintenance

### Backup Database
```bash
pg_dump -U user -d stock_predictions > backup.sql
```

### Restore Database
```bash
psql -U user -d stock_predictions < backup.sql
```

### Check Database Size
```sql
SELECT pg_size_pretty(pg_database_size('stock_predictions'));
```

### Vacuum and Analyze
```sql
VACUUM ANALYZE predictions;
```

---

## Troubleshooting

### Connection Issues
```bash
# Test connection
psql -U user -d stock_predictions -h localhost -c "SELECT 1"

# Check PostgreSQL status
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql
```

### Query Performance
```sql
-- Explain query plan
EXPLAIN ANALYZE SELECT * FROM predictions WHERE symbol = 'RELIANCE';

-- Check table size
SELECT pg_size_pretty(pg_total_relation_size('predictions'));

-- Check row count
SELECT COUNT(*) FROM predictions;
```

### Data Issues
```sql
-- Check for NULL values
SELECT COUNT(*) FROM predictions WHERE confidence IS NULL;

-- Check data distribution
SELECT action, COUNT(*) FROM predictions GROUP BY action;

-- Find duplicates
SELECT symbol, predicted_at, COUNT(*) 
FROM predictions 
GROUP BY symbol, predicted_at 
HAVING COUNT(*) > 1;
```

---

## Related Files

- `models.py` - SQLAlchemy model definitions
- `prediction_pipeline.py` - Prediction generation logic
- `metrics_routes.py` - API endpoints
- `query_predictions.py` - Database query script
- `query_predictions_api.py` - API query script
