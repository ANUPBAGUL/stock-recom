"""Risk management validators."""

from datetime import datetime, timedelta


class StopLossValidator:
    """Calculates stop loss levels."""
    
    def __init__(self, config: dict):
        self.config = config
        self.atr_multiplier = config.get('atr_multiplier', 2.0)
        self.min_stop_loss_pct = config.get('min_stop_loss_pct', 0.5)
        self.max_stop_loss_pct = config.get('max_stop_loss_pct', 5.0)
        self.default_stop_loss_pct = config.get('default_stop_loss_pct', 2.0)
    
    def calculate(self, prediction: dict) -> float | None:
        """Calculate stop loss level."""
        current_price = prediction.get('current_price', 0)
        if current_price == 0:
            return None
        
        atr = prediction.get('atr')
        if atr:
            stop_loss_distance = atr * self.atr_multiplier
        else:
            stop_loss_distance = current_price * (self.default_stop_loss_pct / 100)
        
        if prediction.get('action') == 'BUY':
            stop_loss = current_price - stop_loss_distance
        else:
            stop_loss = current_price + stop_loss_distance
        
        stop_loss_pct = abs(stop_loss - current_price) / current_price * 100
        
        if stop_loss_pct < self.min_stop_loss_pct or stop_loss_pct > self.max_stop_loss_pct:
            return None
        
        return stop_loss


class RewardRiskValidator:
    """Validates reward-to-risk ratio."""
    
    def __init__(self, config: dict):
        self.config = config
        self.min_ratio = config.get('min_reward_to_risk', 1.5)
    
    def calculate(self, entry: float, stop_loss: float, take_profit: float) -> float:
        """Calculate reward-to-risk ratio."""
        risk = abs(entry - stop_loss)
        reward = abs(take_profit - entry)
        
        if risk == 0:
            return 0
        
        return reward / risk


class PositionSizer:
    """Calculates position size."""
    
    def __init__(self, config: dict):
        self.config = config
        self.risk_per_trade = config.get('risk_per_trade_pct', 1.0)
        self.max_position_pct = config.get('max_position_pct', 5.0)
    
    def calculate(
        self,
        prediction: dict,
        stop_loss: float | None = None,
        portfolio_value: float = 10000
    ) -> float:
        """Calculate position size using fixed % risk method."""
        current_price = prediction.get('current_price', 0)
        if current_price == 0:
            return 0
        
        if stop_loss is None:
            stop_loss_pct = self.config.get('default_stop_loss_pct', 2.0)
            stop_loss = current_price * (1 - stop_loss_pct / 100)
        
        risk_amount = portfolio_value * (self.risk_per_trade / 100)
        distance = abs(current_price - stop_loss)
        
        if distance == 0:
            return 0
        
        position_size = risk_amount / distance
        
        max_position_value = portfolio_value * (self.max_position_pct / 100)
        max_position_size = max_position_value / current_price
        
        return min(position_size, max_position_size)


class NoTradeZoneValidator:
    """Validates no-trade zones."""
    
    def __init__(self, config: dict):
        self.config = config
        self.market_open_hour = config.get('market_open_hour', 9)
        self.market_close_hour = config.get('market_close_hour', 16)
        self.opening_minutes = config.get('opening_minutes', 30)
        self.closing_minutes = config.get('closing_minutes', 30)
    
    def is_in_no_trade_zone(self, prediction: dict = None) -> bool:
        """Check if current time is in no-trade zone."""
        now = datetime.utcnow()
        
        if not self._is_market_open(now):
            return True
        
        market_open = now.replace(hour=self.market_open_hour, minute=0, second=0)
        opening_end = market_open + timedelta(minutes=self.opening_minutes)
        if now < opening_end:
            return True
        
        market_close = now.replace(hour=self.market_close_hour, minute=0, second=0)
        closing_start = market_close - timedelta(minutes=self.closing_minutes)
        if now > closing_start:
            return True
        
        return False
    
    def _is_market_open(self, dt: datetime) -> bool:
        """Check if market is open."""
        if dt.weekday() >= 5:
            return False
        
        hour = dt.hour
        return self.market_open_hour <= hour < self.market_close_hour
