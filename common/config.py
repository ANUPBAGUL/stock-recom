import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/stock_predictions"
    )
    
    # API Keys
    ALPHA_VANTAGE_API_KEY: str = os.getenv("ALPHA_VANTAGE_API_KEY", "")
    YAHOO_FINANCE_ENABLED: bool = os.getenv("YAHOO_FINANCE_ENABLED", "true").lower() == "true"
    POLYGON_API_KEY: str = os.getenv("POLYGON_API_KEY", "")
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "")
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Market Hours
    MARKET_HOURS_IST_START: str = os.getenv("MARKET_HOURS_IST_START", "09:15")
    MARKET_HOURS_IST_END: str = os.getenv("MARKET_HOURS_IST_END", "15:30")
    
    # Infrastructure
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    PROMETHEUS_PORT: int = int(os.getenv("PROMETHEUS_PORT", "8000"))
    
    @classmethod
    def get_ingestion_config(cls) -> dict:
        return {
            "alpha_vantage": {
                "api_key": cls.ALPHA_VANTAGE_API_KEY,
                "rate_limit": {"calls": 5, "period": 60}
            },
            "yahoo_finance": {
                "enabled": cls.YAHOO_FINANCE_ENABLED,
                "rate_limit": {"calls": 2000, "period": 3600}
            },
            "polygon": {
                "api_key": cls.POLYGON_API_KEY,
                "rate_limit": {"calls": 5, "period": 60}
            }
        }
    
    @classmethod
    def get_noise_filter_config(cls) -> dict:
        return {
            "default_threshold": 0.5,
            "lookback_candles": 100,
            "parallel_workers": 4
        }
    
    @classmethod
    def get_signal_config(cls) -> dict:
        return {
            "breakout": {
                "lookback_candles": 100,
                "min_touches": 2
            },
            "momentum": {
                "rsi_period": 14,
                "macd_fast": 12,
                "macd_slow": 26,
                "adx_period": 14
            },
            "volume": {
                "lookback_candles": 20,
                "spike_threshold": 2.0
            }
        }
    
    @classmethod
    def get_market_regime_config(cls) -> dict:
        return {
            "sma_short": 20,
            "sma_long": 50,
            "atr_period": 14,
            "adx_period": 14
        }
    
    @classmethod
    def get_confidence_engine_config(cls) -> dict:
        return {
            "signal_weights": {
                "breakout": 0.40,
                "momentum": 0.35,
                "volume_anomaly": 0.25
            },
            "buy_threshold": 0.60,
            "sell_threshold": 0.60
        }

config = Config()
